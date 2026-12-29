"""python lab/test_lab.py     Quick checks that need no GPU."""
import inspect, json, pathlib, re, sys
import numpy as np
import act, play, score, world as W
HOME = pathlib.Path(__file__).resolve().parent.parent


def test_the_duck_never_reads_hidden_places():
    for f in (act.find, act.place, act.go): assert "geom_xpos" not in inspect.getsource(f) and "w.thing" not in inspect.getsource(f) and "w.kind" not in inspect.getsource(f)


def test_same_seed_same_room():
    a, b = (W.World("ball", 5, "test").first_look() for _ in range(2)); assert (a == b).all() and a.shape == (64, 256, 256, 3)


def test_test_looks_are_new():
    assert not set(W.FLOORS["train"]) & set(W.FLOORS["test"])
    for a, b in W.HUES["train"]:
        for c, d in W.HUES["test"]: assert b <= c or d <= a


def test_seeds_do_not_overlap():
    import record; r = [range(a, a + n) for _, a, n in record.PARTS.values()] + [range(60_000, 60_040)]; s = [x for q in r for x in q]; assert len(s) == len(set(s))


def test_ray_finds_the_floor():
    w = W.World("ball", 7); [w.step() for _ in range(50)]; x, y, h = w.pose(); at = w.ray(128, 200); assert .3 < at[0] < 1.2 and abs(at[1]) < .15


def test_right_moves_work_and_a_bump_is_not_a_kick():
    for k in ("wall", "duck", "clear"): assert play.episode(k, 80_001)["outcome"]["done"], k
    assert not play.episode("ball", 80_001, choose=lambda f: dict(move="walk"))["outcome"]["done"]


def test_page_numbers_match_the_results():
    d = json.loads((HOME / "site/data/results.json").read_text()); assert d["test"] == json.loads((HOME / "docs/results/test-1.json").read_text()) and d["live"] == json.loads((HOME / "docs/results/live-1.json").read_text())
    t = (HOME / "README.md").read_text(); s = d["test"]
    for v in (s["tribe"]["sparrow"]["right"], s["vjepa"]["sparrow"]["right"], s["random"]["sparrow"]["right"], s["tribe"]["nearest"]["right"]): assert f"{v * 100:.1f}%" in t, v
    m = d["roam"]; assert m == json.loads((HOME / "docs/results/roam-1.json").read_text()) and all(f"{m[w]['squares'] / 16:.1f} m²" in t for w in ("tribe", "random", "walk"))
    assert str(d["live"]["tribe, sparrow"]["worked"]) in t and str(d["live"]["vjepa, sparrow"]["worked"]) in t


def test_nearest_votes():
    p, o = score.nearest(np.eye(5, dtype=np.float32), np.arange(5), np.eye(5, dtype=np.float32), 1, False); assert (p.argmax(1) == np.arange(5)).all()


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n, flush=True)
