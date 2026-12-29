"""Rule 2 (docs/RULE-2.md): does looking down on the way help the kick and the pick-up? Old and new, same rooms.   python lab/moves.py test ball     Writes docs/results/moves-ball.json"""
import json, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import act, world as W

FIRST, N = 61_000, 60


def one(job):
    kind, seed, look = job; w = W.World(kind, seed, "test"); spots = []; w.first_look(lambda w, i: act.find(w, spots, i)); r = act.act(w, W.MOVES[kind], spots, look=look); w.close(); return dict(done=r["done"], fell=r["fell"], seconds=round(w.ticks / W.q.HZ, 1))


def main(kind, first, n, where):
    jobs = [(kind, first + i, look) for i in range(n) for look in (False, True)]
    with ProcessPoolExecutor(5) as pool: r = list(pool.map(one, jobs))
    a, b = np.array([x["done"] for x in r[::2]]), np.array([x["done"] for x in r[1::2]]); pick = np.random.default_rng(0).integers(0, n, (10_000, n)); d = (b[pick].mean(1) - a[pick].mean(1)) * 100
    out = dict(rooms=n, first=first, before=int(a.sum()), after=int(b.sum()), points=round(float(b.mean() - a.mean()) * 100, 1), low=round(float(np.percentile(d, 2.5)), 1), high=round(float(np.percentile(d, 97.5)), 1), fell=[sum(x["fell"] for x in r[::2]), sum(x["fell"] for x in r[1::2])], seconds=[float(np.median([x["seconds"] for x in r[i::2]])) for i in (0, 1)])
    print(kind, out, flush=True); where and where.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    test, kind = sys.argv[1] == "test", sys.argv[2]; where = W.HOME / f"docs/results/moves-{kind}.json" if test else None
    if test and where.exists(): raise SystemExit("These rooms have been run already.")
    main(kind, FIRST if test else 60_000, N if test else 40, where)
