"""
Image encoders as K2 observers: per called frame, one forward pass → normalised embedding.
They have no words of their own, so K2 stores the vector.

`embed_text` exists for Fusion: aligning an embedding with K1's descriptions uses the same
model's text side (the "match" step of propose–match, now on the Fusion side).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from PIL import Image

from k2_bench.models.base import Observation, Observer


class _Encoder(Observer):
    def observe(self, frame_rgb: np.ndarray) -> Observation:
        with torch.no_grad():
            e = torch.nn.functional.normalize(self._embed_image(frame_rgb), dim=-1)
        return Observation(emb=e.float().cpu().numpy().ravel())

    def embed_text(self, texts: list[str]) -> np.ndarray:
        with torch.no_grad():
            e = torch.nn.functional.normalize(self._embed_text(texts), dim=-1)
        return e.float().cpu().numpy()


class OpenClipEncoder(_Encoder):
    logit_scale = 100.0  # CLIP's trained scale; used by Fusion's softmax

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        import open_clip

        ck = spec["checkpoint"]
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            ck["arch"], pretrained=ck["pretrained"], device=device)
        self.model.eval()
        self.tokenizer = open_clip.get_tokenizer(ck["arch"])

    def _embed_text(self, texts):
        return self.model.encode_text(self.tokenizer(texts).to(self.device))

    def _embed_image(self, frame_rgb):
        x = self.preprocess(Image.fromarray(frame_rgb)).unsqueeze(0).to(self.device)
        return self.model.encode_image(x)


def _features(out):
    """transformers 5 returns a model output from get_*_features; 4.x returned the tensor."""
    return out if isinstance(out, torch.Tensor) else out.pooler_output


class HFSiglipEncoder(_Encoder):
    logit_scale = 10.0  # SigLIP similarities are spread wider; fixed, not tuned

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        from transformers import AutoModel, AutoProcessor

        hf_id = spec["checkpoint"]["hf_id"]
        self.dtype = torch.float16 if device != "cpu" else torch.float32
        self.model = AutoModel.from_pretrained(hf_id, torch_dtype=self.dtype).to(device).eval()
        self.processor = AutoProcessor.from_pretrained(hf_id)

    def _embed_text(self, texts):
        x = self.processor(text=texts, padding="max_length", max_length=64, truncation=True,
                           return_tensors="pt").to(self.device)
        return _features(self.model.get_text_features(**x))

    def _embed_image(self, frame_rgb):
        x = self.processor(images=Image.fromarray(frame_rgb), return_tensors="pt").to(self.device)
        x["pixel_values"] = x["pixel_values"].to(self.dtype)
        return _features(self.model.get_image_features(**x))


class HFDinoEncoder(_Encoder):
    """Self-supervised (no text side): Fusion can only align it with a trained probe."""

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        from transformers import AutoImageProcessor, AutoModel

        hf_id = spec["checkpoint"]["hf_id"]
        self.processor = AutoImageProcessor.from_pretrained(hf_id)
        self.model = AutoModel.from_pretrained(hf_id).to(device).eval()

    def _embed_image(self, frame_rgb):
        x = self.processor(images=frame_rgb, return_tensors="pt").to(self.device)
        return self.model(**x).last_hidden_state[:, 0]

    def embed_text(self, texts):
        raise NotImplementedError("DINOv2 has no text encoder")


class CRadioEncoder(_Encoder):
    """C-RADIOv4 (NVIDIA): one backbone distilled from SigLIP 2, DINOv3 and SAM 3 (E15e).
    Remote code from the model repo (trust_remote_code); the summary vector is the embedding."""

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        from transformers import AutoModel, CLIPImageProcessor

        hf_id = spec["checkpoint"]["hf_id"]
        self.processor = CLIPImageProcessor.from_pretrained(hf_id)
        self.model = AutoModel.from_pretrained(hf_id, trust_remote_code=True).to(device).eval()

    def _embed_image(self, frame_rgb):
        x = self.processor(images=Image.fromarray(frame_rgb), return_tensors="pt",
                           do_resize=True).pixel_values.to(self.device)
        h, w = self.model.get_nearest_supported_resolution(*x.shape[-2:])  # e.g. 910 -> 912
        x = torch.nn.functional.interpolate(x, (h, w), mode="bilinear", align_corners=False)
        summary, _ = self.model(x)
        return summary

    def embed_text(self, texts):
        raise NotImplementedError("C-RADIOv4 summary has no text side here")


class EupeEncoder(_Encoder):
    """EUPE (Meta): small distilled universal encoders, 6M-89M, for the edge (E15e, E19).
    Needs the official repo (torch.hub, source=local) and the checkpoint from the HF repo."""

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        from huggingface_hub import HfApi, hf_hub_download
        from torchvision.transforms import v2

        from k2_bench.paths import ROOT

        ck = spec["checkpoint"]
        repo = ROOT / "data" / "vendor" / "eupe"
        if not repo.exists():
            import subprocess

            subprocess.run(["git", "clone", "--depth", "1",
                            "https://github.com/facebookresearch/eupe", str(repo)], check=True)
        pth = [f for f in HfApi().list_repo_files(ck["hf_id"]) if f.endswith((".pt", ".pth"))][0]
        weights = hf_hub_download(ck["hf_id"], pth)
        self.model = torch.hub.load(str(repo), ck["entry"], source="local",
                                    weights=weights).to(device).eval()
        self.tf = v2.Compose([v2.ToImage(), v2.Resize((256, 256), antialias=True),
                              v2.ToDtype(torch.float32, scale=True),
                              v2.Normalize(mean=(0.485, 0.456, 0.406),
                                           std=(0.229, 0.224, 0.225))])

    def _embed_image(self, frame_rgb):
        x = self.tf(Image.fromarray(frame_rgb))[None].to(self.device)
        return self.model.forward_features(x)["x_norm_clstoken"]

    def embed_text(self, texts):
        raise NotImplementedError("EUPE has no text encoder")


VJEPA_CKPT = {"vjepa2_1_vit_large_384": "vjepa2_1_vitl_dist_vitG_384.pt"}


class VJepaClipEncoder:
    """V-JEPA 2.1 (Meta FAIR): a video encoder; embeds a short clip (the last few sampled
    frames), mean of output tokens (E15e). Not an Observer: it needs the frames before t."""

    def __init__(self, entry: str, device: str):
        self.device = device
        # The hub code (2026-11) points its checkpoint URL at localhost; fetch the official file
        # first, torch.hub then finds it in its cache.
        hub = Path(torch.hub.get_dir()) / "checkpoints"
        ck = hub / VJEPA_CKPT[entry]
        if not ck.exists():
            hub.mkdir(parents=True, exist_ok=True)
            torch.hub.download_url_to_file(f"https://dl.fbaipublicfiles.com/vjepa2/{ck.name}", str(ck))
        self.model = torch.hub.load("facebookresearch/vjepa2", entry)
        self.model = (self.model[0] if isinstance(self.model, tuple) else self.model).to(device).eval()

    def embed_clip(self, frames_rgb: list[np.ndarray]) -> np.ndarray:
        x = torch.stack([torch.from_numpy(np.asarray(
            Image.fromarray(f).resize((384, 384)))).permute(2, 0, 1) for f in frames_rgb])
        x = x.float().div(255)
        mean = torch.tensor([0.485, 0.456, 0.406])[:, None, None]
        std = torch.tensor([0.229, 0.224, 0.225])[:, None, None]
        x = ((x - mean) / std).permute(1, 0, 2, 3)[None].to(self.device)  # B C T H W
        with torch.no_grad():
            out = self.model(x)
        out = out[0] if isinstance(out, (tuple, list)) else out
        e = torch.nn.functional.normalize(out.mean(1), dim=-1)
        return e.float().cpu().numpy().ravel()
