from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent.parent  # k2/
CONFIG = ROOT / "config"
DATA = ROOT / "data"
DATASETS = DATA / "datasets"
RUNS = DATA / "runs"
REVIEW = DATA / "review"
CACHE = DATA / "cache"
RESULTS = ROOT / "results"  # committed: reports and run metadata (EXPERIMENTS.md links here)


def load_config(name: str) -> dict:
    return yaml.safe_load((CONFIG / f"{name}.yaml").read_text())
