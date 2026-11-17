"""
Manual review: watch each model's overlay video and rate it. `k2 review`.

Ratings are the author's opinion, kept apart from the objective metrics, appended to
data/review/ratings.jsonl (one row per save, latest row per run/model/video wins).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

import streamlit as st

from k2_bench.paths import REVIEW, RUNS

RATINGS = REVIEW / "ratings.jsonl"
QUESTIONS = {
    "egg_state": "Egg state labels match what I see",
    "egg_timing": "Egg state changes happen at the right time",
    "action": "Action labels match what the cook is doing",
    "stability": "Labels are stable (no flicker)",
}


def _latest_ratings() -> dict:
    out = {}
    if RATINGS.exists():
        for line in RATINGS.read_text().splitlines():
            r = json.loads(line)
            out[(r["run_id"], r["model_id"], r["video_id"])] = r
    return out


st.set_page_config(page_title="K2 review", layout="wide")
st.title("K2 model review")
runs = sorted((p.name for p in RUNS.glob("*") if (p / "videos").exists()), reverse=True)
if not runs:
    st.info("No rendered runs yet. Run `k2 run` and `k2 render` first.")
    st.stop()

run_id = st.sidebar.selectbox("Run", runs)
run_dir = RUNS / run_id
meta = json.loads((run_dir / "meta.json").read_text())
video_id = st.sidebar.selectbox("Video", meta["videos"])
report = run_dir / "eval" / "report.md"
if not meta["env"]["reportable"]:
    st.sidebar.warning("Development run (not on the 5090): latency is not reportable.")

grid = run_dir / "videos" / "grid" / f"{video_id}.mp4"
tabs = st.tabs(["All models", *meta["models"], "Metrics"])
with tabs[0]:
    if grid.exists():
        st.video(str(grid))
    else:
        st.caption("No grid video for this video.")

ratings = _latest_ratings()
for tab, model_id in zip(tabs[1:-1], meta["models"]):
    with tab:
        path = run_dir / "videos" / model_id / f"{video_id}.mp4"
        if not path.exists():
            st.caption("Not rendered.")
            continue
        st.video(str(path))
        prev = ratings.get((run_id, model_id, video_id), {})
        with st.form(f"rate_{model_id}"):
            scores = {k: st.slider(q, 1, 5, prev.get("scores", {}).get(k, 3))
                      for k, q in QUESTIONS.items()}
            notes = st.text_area("Notes (what it gets wrong, when)", prev.get("notes", ""))
            if st.form_submit_button("Save rating"):
                REVIEW.mkdir(parents=True, exist_ok=True)
                with open(RATINGS, "a") as f:
                    f.write(json.dumps({
                        "run_id": run_id, "model_id": model_id, "video_id": video_id,
                        "scores": scores, "notes": notes,
                        "saved": datetime.now(timezone.utc).isoformat()}) + "\n")
                st.success("Saved")
with tabs[-1]:
    st.markdown(report.read_text() if report.exists() else "Run `k2 eval --run " + run_id + "`.")
