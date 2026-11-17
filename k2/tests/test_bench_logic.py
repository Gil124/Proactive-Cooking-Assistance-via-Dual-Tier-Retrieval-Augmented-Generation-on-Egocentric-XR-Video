import numpy as np

from k2_bench.fusion_align import Smoother
from k2_bench.gate import GateSignals, decide, depth_scores
from k2_bench.labels import action_classes, map_step_to_action
from k2_bench.models.vlm import split_fields


def test_smoother_needs_k_agreeing_calls():
    s = Smoother(3)
    assert [s.update(x) for x in ["liquid", "liquid", "liquid"]][-1] == "liquid"
    assert s.update("solid") == "liquid"
    assert s.update("solid") == "liquid"
    assert s.update("solid") == "solid"


def test_smoother_flicker_does_not_switch():
    s = Smoother(3)
    for x in ["liquid"] * 3 + ["solid", "liquid", "solid", "liquid"]:
        s.update(x)
    assert s.current == "liquid"


def test_smoother_none_is_unknown():
    s = Smoother(1)
    assert s.update("none") == "unknown"


def test_depth_score_peaks_at_similarity_dip():
    c = np.array([0.95, 0.95, 0.95, 0.60, 0.95, 0.95, 0.95])
    d = depth_scores(c, window=4)
    assert int(np.argmax(d)) == 3
    assert d[3] > 0.3


def test_gate_forwards_change_and_first_frame():
    sig = GateSignals(t=[0, 0.125, 0.25, 0.375], ssim=[1.0, 0.99, 0.5, 0.99],
                      cls_sim=[0.99] * 4, depth=[0.0] * 4)
    cfg = {"ssim": {"tau": 0.9}, "depth": {"tau": 0.7}, "max_gap_s": None}
    assert decide(sig, cfg) == [True, False, True, False]


def test_gate_max_gap_forces_a_frame():
    t = [i * 0.5 for i in range(6)]
    sig = GateSignals(t=t, ssim=[1.0] * 6, cls_sim=[0.99] * 6, depth=[0.0] * 6)
    cfg = {"ssim": {"tau": 0.9}, "depth": {"tau": 0.7}, "max_gap_s": 1.0}
    assert decide(sig, cfg) == [True, False, True, False, True, False]


def test_step_map_covers_k1_classes_only():
    assert map_step_to_action("Pour-Pour the egg mixture into the pan") == "eggs_into_pan"
    assert map_step_to_action("Chop-Chop 1/4 tomato") == "other"
    from k2_bench.labels import label_map
    assert set(label_map()["captaincook4d_steps"].values()) <= set(action_classes())


def test_vlm_answer_split_into_fields_verbatim():
    ans = "**Food:** soft yellow curds, still wet\nAction: stirring with a spatula"
    assert split_fields(ans, ["food", "action"]) == {
        "food": "soft yellow curds, still wet", "action": "stirring with a spatula"}


def test_vlm_unstructured_answer_is_kept_not_dropped():
    out = split_fields("Eggs cooking in a pan.", ["food", "action"])
    assert out == {"food": "Eggs cooking in a pan.", "action": ""}


def test_vlm_unlabelled_lines_follow_field_order():
    out = split_fields("None visible.\nHands are resting near the counter edge.",
                       ["food", "action"])
    assert out == {"food": "None visible.", "action": "Hands are resting near the counter edge."}


def test_k2_memory_segments_and_flicker():
    from k2_bench.memory import _segments

    a, b = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    times = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    vecs = np.stack([a, a, a, b, a, a, b, b, b])   # one-frame flicker at t=3
    labels = ["raw"] * 3 + ["set"] + ["raw"] * 2 + ["set"] * 3
    segs = _segments(times, vecs, labels, new_below=0.7, min_s=1.5, end_t=9)
    assert [(s["text"], s["t_start"], s["t_end"]) for s in segs] == [("raw", 0, 6), ("set", 6, 9)]


def test_call_schedule_respects_gate_and_rate():
    from k2_bench.bench import call_schedule

    ts = [i * 0.25 for i in range(12)]          # 4 fps, 3 s
    fwd = [True] * 12
    fwd[4] = False
    assert call_schedule(ts, fwd, None) == {i for i in range(12) if i != 4}
    assert call_schedule(ts, fwd, 1.0) == {0, 5, 9}  # 1 call/s; frame 4 dropped by the gate


def test_parallel_predictions_come_back_in_frame_order():
    import random
    import time

    from k2_bench.bench import _observe_parallel
    from k2_bench.models.base import Observation

    class Slow:
        def observe(self, frame):
            time.sleep(random.random() / 200)
            return Observation(text={"food": str(frame)})

    frames = [(i * 0.25, i) for i in range(40)]
    to_call = {i for i in range(40) if i % 3 == 0}
    out = list(_observe_parallel(Slow(), iter(frames), to_call, workers=4))
    assert len(out) == 40
    for i, res in enumerate(out):
        assert (res is not None) == (i in to_call)
        if res is not None:
            assert res[0].text["food"] == str(i)


def test_k2_memory_unnamed_embedding_segments_stay_apart():
    from k2_bench.memory import _segments

    a, b = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    vecs = np.stack([a] * 5 + [b] * 5)
    segs = _segments(list(range(10)), vecs, [""] * 10, None, min_s=1.0, end_t=10, margin=0.5)
    assert [(s["t_start"], s["t_end"]) for s in segs] == [(0, 5), (5, 10)]


def test_settle_gate_forwards_when_view_settles_on_something_new():
    from k2_bench.gate import GateSignals, settle_reasons

    rng = np.random.default_rng(0)
    a = rng.integers(0, 255, (90, 160, 3), dtype=np.uint8)
    b = rng.integers(0, 255, (90, 160, 3), dtype=np.uint8)
    # steady on a, head moves (2 frames), steady on b
    frames = [(i * 0.25, f) for i, f in enumerate([a, a, a, b, b, b, b, b])]
    ssim = [1.0, 1.0, 1.0, 0.1, 0.2, 1.0, 1.0, 1.0]
    sig = GateSignals(t=[t for t, _ in frames], ssim=ssim, cls_sim=[1.0] * 8, depth=[0.0] * 8)
    cfg = {"ssim": {"width": 160}, "max_gap_s": None,
           "settle": {"moving_below": 0.45, "steady_above": 0.6, "steady_frames": 2,
                      "novelty_below": 0.5, "steady_heartbeat_s": float("inf")}}
    r = settle_reasons(sig, frames, cfg)
    assert r[0] == "first"
    assert r.index("settle") == 6           # second steady frame on b
    assert [x for x in r if x] == ["first", "settle"]


def test_gate_uses_given_config_and_old_mode_name():
    # A resumed run passes its stored gate; runs before E03 stored the PIC gate as ssim_or_depth.
    from k2_bench.gate import gate_reasons

    sig = GateSignals(t=[0, 0.25, 0.5, 0.75], ssim=[1.0, 0.95, 0.5, 0.95],
                      cls_sim=[0.99] * 4, depth=[0.0] * 4)
    cfg = {"ssim": {"tau": 0.9}, "depth": {"tau": 0.7}, "mode": "ssim_or_depth", "max_gap_s": None}
    assert gate_reasons(sig, lambda: [], cfg) == ["first", None, "ssim", None]


def test_union_has_one_heartbeat_and_events_win():
    # E03b: one shared heartbeat after the union; an event from any branch is kept as an event.
    from k2_bench.gate import union_reasons

    t = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    depth = ["first", None, None, None, None, None, None, None]
    settle = ["first", None, "settle", None, None, None, None, None]
    assert union_reasons(t, [depth, settle], 3.0) == [
        "first", None, "settle", None, None, "heartbeat", None, None]


def test_boundary_hits_count_both_sides():
    from k2_bench.metrics import _hits

    b = np.array([10.0, 30.0, 31.0, 80.0])  # K2 boundaries
    g = np.array([11.0, 50.0])              # gold step starts
    assert _hits(b, g, 2.0) == (1, 1)       # one gold start caught; one boundary is right
    assert _hits(b, g, 25.0) == (2, 3)


def test_understanding_helpers():
    from k2_bench.understanding import clean, parse_json_list, parse_mmss, score_one, similar

    assert clean("Chop-Chop 1/4 medium onion") == "Chop 1/4 medium onion"
    assert clean("mixing-Keep mixing with a spatula") == "Keep mixing with a spatula"
    assert parse_mmss("about 03:05") == 185
    assert similar("Crack one egg in a bowl", "Crack one egg in the bowl")
    assert not similar("Chop 1/4 tomato", "Whisk the egg mixture")
    assert parse_json_list('```json\n[{"qid": "x", "choice": "Yes."}]\n```')[0]["qid"] == "x"
    q = {"type": "presence", "gold": "yes"}
    assert score_one(q, {"choice": "Yes."}, None) == 1.0
    assert score_one(q, {"choice": "unknown"}, None) == 0.0
    assert score_one({"type": "when", "t": 100.0}, {"time": "01:50"}, None) == 10.0
    assert score_one({"type": "now"}, {}, {"score": 1}) == 0.5


def test_split_fields_multiline_and_inline_labels():
    f = ["items", "action"]
    a = split_fields("item: butter; soft; item: tomato; whole; Action: reaching to laptop.", f)
    assert a["action"] == "reaching to laptop." and a["items"].startswith("item: butter")
    b = split_fields("butter: softened;\ntomato: whole;\n\nreaching for ingredients", f)
    assert b["items"] == "butter: softened; tomato: whole;" and b["action"] == "reaching for ingredients"
    c = split_fields("Items: pan: hot;\neggs: in bowl\nAction: whisking", f)
    assert c["items"] == "pan: hot; eggs: in bowl" and c["action"] == "whisking"


def test_calls_text_keeps_each_observation(tmp_path):
    import json

    from k2_bench.understanding import calls_text

    rows = [{"t": 0.0, "called": True, "obs": {"text": {"food": "eggs in bowl", "action": "cracking", "raw": "x"}}},
            {"t": 4.0, "called": True, "obs": {"text": {"food": "eggs in bowl", "action": "whisking"}}},
            {"t": 6.0, "called": False},
            {"t": 8.0, "called": True, "obs": {"text": {"food": "eggs in pan", "action": "whisking"}}}]
    (tmp_path / "v.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    lines = calls_text(tmp_path, "v").splitlines()
    assert lines == ["[00:00–00:04] ACTION: cracking", "[00:00–00:08] FOOD: eggs in bowl",
                     "[00:04–00:08] ACTION: whisking", "[00:08–00:08] FOOD: eggs in pan"]


def test_event_priority_schedule_skips_heartbeat_until_idle():
    from k2_bench.bench import call_schedule

    ts = [float(i) for i in range(30)]
    reasons = [None] * 30
    for i in (0, 5, 9, 15):
        reasons[i] = "depth"
    for i in (13, 18, 27):
        reasons[i] = "heartbeat"
    fwd = [r is not None for r in reasons]
    # cap (4 s): the first forward after the cooldown, whatever its reason
    assert call_schedule(ts, fwd, 0.25) == {0, 5, 9, 13, 18, 27}
    # events: the heartbeat at 13 waits (4 s < 8 s idle) so the event at 15 is called;
    # 18 is 3 s after 15 (skipped); 27 is 12 s after 15 (called: nothing else happened)
    assert call_schedule(ts, fwd, 0.25, reasons, max_idle_s=8.0) == {0, 5, 9, 15, 27}


def test_memory_segments_follow_change_flag():
    from k2_bench.memory import _segments_by_flag

    segs = _segments_by_flag([0, 4, 8, 12], ["eggs in bowl", "eggs in bowl", "eggs in pan", "eggs in pan, set"],
                             [True, True, True, False], 16)
    assert [(s["t_start"], s["text"]) for s in segs] == [(0, "eggs in bowl"), (8, "eggs in pan")]
    assert segs[-1]["t_end"] == 16 and segs[-1]["n"] == 2


def test_segments_at_external_cuts():
    from k2_bench.memory import segments_at

    segs = segments_at([0, 4, 8, 12, 16], ["a", "a2", "b", "b2", "c"], [7.0, 10.0, 15.0], 20)
    # cut 10 has no note before 15? note at 12 -> segment from 10; cut 15 -> note at 16
    assert [(s["t_start"], s["text"]) for s in segs] == [(0, "a"), (7.0, "b"), (10.0, "b2"), (15.0, "c")]
    assert segs[-1]["t_end"] == 20


def test_vision_boundaries_find_a_jump():
    import numpy as np

    from k2_bench.boundaries import boundaries

    t = np.arange(0, 120, 0.25)
    a, b = np.eye(8)[0], np.eye(8)[1]
    rng = np.random.default_rng(0)
    e = np.array([(a if x < 60 else b) + 0.05 * rng.standard_normal(8) for x in t])
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    got = boundaries(t, e)
    assert len(got) >= 1 and np.min(np.abs(got - 60)) <= 0.5


def test_snap_starts_moves_back_to_vision_cut():
    from k2_bench.memory import snap_starts

    segs = [{"t_start": 0.0, "t_end": 12.0, "text": "a"}, {"t_start": 12.0, "t_end": 30.0, "text": "b"},
            {"t_start": 30.0, "t_end": 40.0, "text": "c"}]
    out = snap_starts(segs, [9.5, 20.0], back_s=4.0)
    assert [s["t_start"] for s in out] == [0.0, 9.5, 30.0] and out[0]["t_end"] == 9.5


def test_look_text_adds_looked_again_lines(tmp_path):
    import json

    from k2_bench.understanding import look_text

    mem = {"tracks": {"food": [{"t_start": 0, "t_end": 60, "text": "eggs in bowl"}],
                      "action": [{"t_start": 0, "t_end": 60, "text": "whisking"}]}}
    (tmp_path / "v.look.json").write_text(json.dumps([[30.0, "pouring eggs into the pan"]]))
    lines = look_text(tmp_path, "v", mem).splitlines()
    assert lines[-1] == "[00:30–00:30] ACTION (looked again): pouring eggs into the pan"
    assert look_text(tmp_path, "missing", mem).count("looked again") == 0
