"""Rule 3 (docs/RULE-3.md): roaming in 24 new rooms.   python lab/roam_test.py tribe|vjepa|random|walk     then     python lab/roam_test.py sum"""
import json, sys
import numpy as np
import roam, world as W

FIRST, N, WHO = 62_000, 24, ("tribe", "vjepa", "random", "walk"); OUT = W.HOME / "docs/results"


def run(who):
    where = OUT / f"roam-{who}.json"
    if where.exists(): raise SystemExit("These rooms have been run already.")
    if who in ("tribe", "vjepa"):
        import choose
        c = choose.Chooser(); c.cortex = lambda *a: []; pick = lambda f: dict(move=c(f, who, "sparrow")["move"])
    rows = []
    for seed in range(FIRST, FIRST + N):
        if who == "random": rng = np.random.default_rng(seed); pick = lambda f: dict(move=list(W.MOVES.values())[rng.integers(5)])
        if who == "walk": pick = lambda f: dict(move="walk")
        w = roam.Room(seed); r = roam.roam(w, pick); w.close(); r["steps"] = [(s["move"], s["worked"]) for s in r["steps"]]; rows.append(dict(seed=seed) | r); print(who, seed, {k: v for k, v in r.items() if k != "steps"}, flush=True)
    where.write_text(json.dumps(rows))


def add_up():
    r = {w: json.loads((OUT / f"roam-{w}.json").read_text()) for w in WHO}; get = lambda w, f: np.array([f(x) for x in r[w]], float); things = lambda x: x["kicks"] + x["picks"]; pick = np.random.default_rng(0).integers(0, N, (10_000, N)); out = dict(rooms=N)
    for w in WHO: out[w] = dict(squares=round(get(w, lambda x: x["cells"]).mean(), 1), bumps=round(get(w, lambda x: x["bumps"]).mean(), 1), kicks=int(get(w, lambda x: x["kicks"]).sum()), picks=int(get(w, lambda x: x["picks"]).sum()), falls=int(get(w, lambda x: x["fell"]).sum()), moves={m: sum(s[0] == m for x in r[w] for s in x["steps"]) for m in (*W.MOVES.values(), "unsure")})
    def gap(a, b, f): d = get(a, f) - get(b, f); m = d[pick].mean(1); return dict(mean=round(d.mean(), 2), low=round(float(np.percentile(m, 2.5)), 2), high=round(float(np.percentile(m, 97.5)), 2))
    for o in ("walk", "random", "vjepa"): out[f"tribe - {o}"] = dict(squares=gap("tribe", o, lambda x: x["cells"]), things=gap("tribe", o, things), bumps=gap("tribe", o, lambda x: x["bumps"]))
    out["roams"] = out["tribe - walk"]["squares"]["low"] > 0 and out["tribe"]["falls"] <= 1; out["choices_matter"] = out["tribe - random"]["things"]["low"] > 0
    (OUT / "roam-1.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__": add_up() if sys.argv[1] == "sum" else run(sys.argv[1])
