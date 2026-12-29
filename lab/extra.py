"""After the test, on development rooms only: does TRIBE catch up if its Sparrow trains five times longer?   python lab/extra.py"""
import json, numpy as np, score, world as W
tr, dv = score.load("train"), score.load("dev"); out = {}
for eye in score.EYES:
    a, b = score.numbers(tr, eye, "held"), score.numbers(dv, eye, "held"); r = {}
    for steps in (1500, 7500):
        n, at = score.train(a, tr["kind"], b, dv["kind"], 0, steps); r[steps] = dict(right=float((score.scores(n, b).argmax(1) == dv["kind"]).mean()), stopped=at)
    m = a - a.mean(0); s = np.linalg.svd(m[:1000], compute_uv=False) ** 2; r["directions_for_90_percent"] = int(np.searchsorted(np.cumsum(s) / s.sum(), .9) + 1); out[eye] = r; print(eye, r, flush=True)
(W.HOME / "docs/results/extra-1.json").write_text(json.dumps(out, indent=1))
