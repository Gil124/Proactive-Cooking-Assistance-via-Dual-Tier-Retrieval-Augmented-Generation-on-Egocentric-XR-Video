"""
K2 benchmark CLI.

Usage:
  k2 fetch    -- download a dataset (CaptainCook4D egg recordings)
  k2 convert  -- rewrite a dataset's annotations as segments.csv
  k2 run      -- replay videos through gate + models; K2 observations per frame
  k2 post     -- K2 memory (what happened, when) + Fusion alignment with K1
  k2 merge    -- combine runs (Mac, MLX, OpenRouter, 5090) into one comparison
  k2 render   -- overlay observations and alignment on the videos (MP4 for manual review)
  k2 eval     -- score a run against the gold segments, write report.md
  k2 review   -- open the manual review app (watch videos, rate each model)
  k2 models   -- list the model registry
"""

from __future__ import annotations

import subprocess
import sys

import click
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from k2_bench.paths import ROOT

# API keys: k2/.env first, then the K1 one (OPENROUTER_API_KEY is shared).
load_dotenv(ROOT / ".env")
load_dotenv(ROOT.parent / "k1" / ".env")

console = Console()


@click.group()
def cli():
    """K2 replay benchmark."""


@cli.command()
@click.option("--dataset", default="captaincook4d", show_default=True)
@click.option("--limit", type=int, default=None, help="Only the first N recordings.")
def fetch(dataset: str, limit: int | None):
    """Download a dataset."""
    if dataset != "captaincook4d":
        raise click.ClickException(f"{dataset}: no fetcher yet (see config/datasets.yaml status)")
    from k2_bench.datasets import captaincook4d

    recordings = captaincook4d.fetch(limit=limit)
    console.print(f"[green]{len(recordings)} recordings ready[/green]")


@cli.command()
@click.option("--dataset", default="captaincook4d", show_default=True)
def convert(dataset: str):
    """Rewrite a dataset's annotations as segments.csv."""
    from k2_bench.datasets import captaincook4d

    console.print(f"Wrote {captaincook4d.convert()}")
    console.print(f"Wrote {captaincook4d.convert_errors()}")


@cli.command()
def models():
    """List the model registry (config/models.yaml)."""
    from k2_bench.models import registry

    t = Table("id", "slot", "pattern", "minimum", "device", "status")
    for m in registry().values():
        t.add_row(m["id"], m["slot"], str(m["pattern"]), "yes" if m.get("minimum") else "",
                  m.get("device", "any"), m.get("status", "ready"))
    console.print(t)


@cli.command()
@click.option("--model", "model_ids", multiple=True, required=True,
              help="Model id from config/models.yaml; repeat for several, or 'minimum'.")
@click.option("--videos", default=None,
              help="Comma-separated video ids, or 'dev' / 'test' (config/splits.yaml). "
                   "Default: dev.")
@click.option("--fps", type=float, default=8.0, show_default=True, help="Sampling rate.")
@click.option("--max-seconds", type=float, default=None, help="Only the first N seconds.")
@click.option("--no-gate", is_flag=True, help="Label every sampled frame (Q1 ungated).")
@click.option("--vlm-rate", type=float, default=None,
              help="Override max calls per second of video for rate-limited models (VLMs).")
@click.option("--run", "run_id", default=None, help="Run id (default: new).")
@click.option("--resume", is_flag=True, help="Skip videos this model already finished.")
@click.option("--observe", default="default", show_default=True,
              help="VLM prompt variant (config/k2_observe.yaml variants; E08).")
@click.option("--schedule", type=click.Choice(["cap", "events"]), default="cap", show_default=True,
              help="cap: first forwarded frame after the cooldown; events: gate events first, "
                   "heartbeat only after --max-idle seconds without a call (E13).")
@click.option("--max-idle", type=float, default=8.0, show_default=True)
def run(model_ids, videos, fps, max_seconds, no_gate, vlm_rate, run_id, resume, observe,
        schedule, max_idle):
    """Replay videos through the gate and each model."""
    from k2_bench.bench import run_models

    run_id = run_models(model_ids, videos, fps=fps, max_seconds=max_seconds,
                        gate=not no_gate, run_id=run_id, vlm_rate=vlm_rate, observe=observe,
                        resume=resume, schedule=schedule, max_idle_s=max_idle)
    console.print(f"[green]run {run_id}[/green]")


@cli.command()
@click.option("--run", "run_id", required=True)
@click.option("--force", is_flag=True, help="Recompute even if up to date.")
def post(run_id: str, force: bool):
    """K2 memory (what happened, when), then Fusion alignment with K1."""
    from k2_bench.post import post_run

    post_run(run_id, force=force)


@cli.command("gate-eval")
@click.option("--split", default="dev", show_default=True)
@click.option("--fps", type=float, default=4.0, show_default=True)
@click.option("--sweep", is_flag=True, help="Also sweep settle-gate parameters (dev only).")
def gate_eval(split: str, fps: float, sweep: bool):
    """Compare gate variants (PIC, depth only, settle) from cached signals."""
    from k2_bench.gate_eval import evaluate_gates

    if sweep and split != "dev":
        raise click.ClickException("tune on dev only (Notes/12 bias controls)")
    path = evaluate_gates(split, fps, sweep=sweep)
    console.print(open(path).read())


@cli.command()
@click.option("--runs", required=True, help="Comma-separated run ids with the same settings.")
@click.option("--into", required=True, help="Name of the combined run.")
def merge(runs: str, into: str):
    """Combine runs (Mac, MLX, OpenRouter, 5090) into one comparison."""
    from k2_bench.merge import merge_runs

    console.print(f"[green]run {merge_runs(runs.split(','), into)}[/green]")


@cli.command()
@click.option("--run", "run_id", required=True)
@click.option("--grid/--no-grid", default=True, help="Also write one side-by-side video.")
def render(run_id: str, grid: bool):
    """Overlay a run's predictions on its videos."""
    from k2_bench.post import post_run
    from k2_bench.render import render_run

    post_run(run_id)
    for path in render_run(run_id, grid=grid):
        console.print(f"Wrote {path}")


@cli.command("eval")
@click.option("--run", "run_id", required=True)
def eval_(run_id: str):
    """Score a run against the gold segments."""
    from k2_bench.metrics import evaluate_run
    from k2_bench.post import post_run

    post_run(run_id)
    console.print(f"Wrote {evaluate_run(run_id)}")


@cli.command()
def review():
    """Open the manual review app."""
    app = ROOT / "src" / "k2_bench" / "review_app.py"
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app)], check=False)


@cli.command()
@click.option("--run", "run_id", required=True)
@click.option("--split", default="dev", show_default=True)
@click.option("--model", "models", multiple=True, help="Only these models (default: all).")
@click.option("--workers", type=int, default=4, show_default=True)
@click.option("--passes", type=int, default=1, show_default=True,
              help="Independent reader passes, averaged (the reader is not repeatable).")
def understand(run_id: str, split: str, models: tuple[str, ...], workers: int, passes: int):
    """Does K2 understand what is happening? Memory questions + error events (Notes/15)."""
    from k2_bench.understanding import evaluate

    s = evaluate(run_id, split, list(models) or None, workers, passes)
    console.print(f"Wrote results/runs/{run_id}/understanding.md and understanding/index.html "
                  f"({len(s['models'])} models)")
