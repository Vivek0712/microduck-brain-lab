"""Live runs of docs/RULE-1.md: look, choose, move, in 200 new test rooms.   python lab/live.py [workers]     Writes docs/results/live-1.json"""
import json, sys
import numpy as np
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import act, world as W

FIRST, N = 60_000, 40


def look(job):
    w = W.World(*job, "test"); f = w.first_look(); w.close(); return f


def move(job):
    kind, seed, m = job; w = W.World(kind, seed, "test"); spots = []; w.first_look(lambda w, i: act.find(w, spots, i)); r = act.act(w, m, spots); w.close(); return r


def main(workers):
    import record, score
    where = W.HOME / "docs/results/live-1.json"
    if where.exists(): raise SystemExit("The live rooms have been run already.")
    rooms = [(k, FIRST + i) for k in W.KINDS for i in range(N)]; y = np.array([W.KINDS.index(k) for k, _ in rooms]); s = json.loads((W.HOME / "docs/results/settings-1.json").read_text())
    with ProcessPoolExecutor(workers, mp_context=mp.get_context("spawn")) as pool:
        import eyes, torch
        E = eyes.Eyes(); half = lambda t: np.clip(np.linspace(t - 64, t, 17)[1:].round().astype(int) - 1, 0, 63); many = np.stack([E.look(np.stack([f[half(t)] for t in record.STEPS])) for f in pool.map(look, rooms)])
        tr = score.load("train"); mem = np.concatenate([np.flatnonzero(tr["kind"] == k)[:score.MEMORY] for k in range(5)]); saved = torch.load(W.HOME / "models/sparrows.pt", weights_only=True); picks = {}
        for eye in score.EYES:
            c = s[eye]["nearest"]; a, b = score.numbers(tr, eye, c["way"]), score.numbers(dict(many=many), eye, c["way"]); picks[f"{eye}, nearest"] = score.nearest(a[mem], tr["kind"][mem], b, c["k"], c["scale"])[0].argmax(1)
            b = score.numbers(dict(many=many), eye, s[eye]["sparrow"]["way"]); ps = []
            for i in range(5):
                part = {k.split(".", 2)[2]: v for k, v in saved.items() if k.startswith(f"{eye}.{i}.")}; n = score.Sparrow(len(part["mid"])); n.load_state_dict(part); ps.append(score.scores(n.eval().to(score.DEVICE), b))
            picks[f"{eye}, sparrow"] = np.mean(ps, 0).argmax(1)
        picks["told the right move"] = y; picks["always walks"] = np.full(len(y), W.KINDS.index("clear")); told = list(W.MOVES.values())
        jobs = sorted({(*rooms[i], told[p[i]]) for p in picks.values() for i in range(len(y))}); done = dict(zip(jobs, pool.map(move, jobs, chunksize=2)))
    out = dict(rooms=len(y), runs=len(jobs))
    for n, p in picks.items():
        r = [done[(*rooms[i], told[p[i]])] for i in range(len(y))]
        out[n] = dict(chose_right=int((p == y).sum()), worked=sum(x["done"] for x in r), fell=sum(x["fell"] for x in r), touched=sum(x["touched"] and rooms[i][0] in ("wall", "duck") for i, x in enumerate(r)), kinds={k: [int((p[y == j] == j).sum()), sum(r[i]["done"] for i in np.flatnonzero(y == j))] for j, k in enumerate(W.KINDS)}); print(n, out[n], flush=True)
    where.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
