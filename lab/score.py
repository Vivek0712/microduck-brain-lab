"""The comparison in docs/RULE-1.md.   python lab/score.py pick   (settings, from development rooms)   python lab/score.py test   (once)"""
import json, sys
import numpy as np, torch
import eyes, world as W

DATA, KINDS, MEMORY = W.HOME / "data", 5, 40
EYES = ("tribe", "vjepa", "random")
DEVICE = eyes.DEVICE


def load(part):
    d = np.load(DATA / f"{part}.npz", allow_pickle=True); return {k: d[k] for k in d.files}


def numbers(d, eye, way, brains={}):
    """way: 'held' (one look), 'eight' (eight looks), 'full' (one look of 64 frames)."""
    seq = d["many"] if way == "eight" else np.repeat((d["full"] if way == "full" else d["many"][:, -1])[:, None], 8, 1)
    if eye == "vjepa": return seq.mean(1).astype(np.float32)
    if eye not in brains: brains[eye] = eyes.Brain(DEVICE, random=eye == "random")
    return np.concatenate([brains[eye].think(seq[i:i + 64]) for i in range(0, len(seq), 64)]).astype(np.float32)


def nearest(mem, kind, x, k, scale):
    """Share of the vote for each kind, and the order of the examples. Closer examples count more only to break ties."""
    if scale: m, s = mem.mean(0), mem.std(0) + 1e-6; mem, x = (mem - m) / s, (x - m) / s
    a, b = (v / np.linalg.norm(v, axis=1, keepdims=True) for v in (mem, x)); sim = b @ a.T; order = np.argsort(-sim, 1)[:, :k]
    votes = np.zeros((len(x), KINDS))
    for j in range(k): votes[np.arange(len(x)), kind[order[:, j]]] += 1 + 1e-3 * sim[np.arange(len(x)), order[:, j]]
    return votes / votes.sum(1, keepdims=True), order


class Sparrow(torch.nn.Module):
    """Numbers in, a score for each of the five moves out. About 0.4 million weights."""

    def __init__(self, size, wide=256):
        super().__init__(); n = torch.nn
        self.register_buffer("mid", torch.zeros(size)); self.register_buffer("spread", torch.ones(size))
        self.read = n.Sequential(n.Linear(size, wide), n.GELU(), n.Dropout(.3), n.Linear(wide, wide), n.GELU(), n.Dropout(.3)); self.moves = n.Parameter(torch.randn(KINDS, wide) * .05)

    def forward(self, x): return self.read((x - self.mid) / self.spread) @ self.moves.T


def train(x, y, dx, dy, seed, steps=1500):
    torch.manual_seed(seed); x, y, dx, dy = (torch.as_tensor(v, device=DEVICE) for v in (x, y, dx, dy)); net = Sparrow(x.shape[1]).to(DEVICE); net.mid[:], net.spread[:] = x.mean(0), x.std(0) + 1e-6
    opt = torch.optim.AdamW(net.parameters(), 3e-4, weight_decay=.05); best = (9., None, 0); loss = torch.nn.functional.cross_entropy
    for i in range(steps):
        net.train(); j = torch.randint(len(x), (128,), device=DEVICE); l = loss(net(x[j]), y[j], label_smoothing=.05); opt.zero_grad(); l.backward(); opt.step()
        if i % 25 == 24:
            net.eval()
            with torch.no_grad(): v = float(loss(net(dx), dy))
            if v < best[0]: best = (v, {k: t.detach().cpu().clone() for k, t in net.state_dict().items()}, i + 1)
    net.load_state_dict(best[1]); return net.eval(), best[2]


def scores(net, x):
    with torch.no_grad(): return torch.softmax(net(torch.as_tensor(x, device=DEVICE)), 1).cpu().numpy()


def limit(p, y):
    """The lowest confidence with 95% right among the rooms it answers."""
    c, ok = p.max(1), p.argmax(1) == y
    for t in np.unique(c):
        if ok[c >= t].mean() >= .95: return float(t)
    return 1.01


def rule(extra, a, b): return np.where(extra[:, 1] < a, W.KINDS.index("clear"), np.where(extra[:, 2] >= b, W.KINDS.index("ball"), W.KINDS.index("toy")))


def pick():
    tr, dv = load("train"), load("dev"); y, dy = tr["kind"], dv["kind"]; mem = np.concatenate([np.flatnonzero(y == k)[:MEMORY] for k in range(KINDS)]); out = {}
    for eye in EYES:
        rows = []
        for way in ("held", "eight"):
            a, b = numbers(tr, eye, way), numbers(dv, eye, way)
            for scale in (False, True):
                for k in (1, 3, 5, 10, 20):
                    p, _ = nearest(a[mem], y[mem], b, k, scale); rows.append((float((p.argmax(1) == dy).mean()), way, scale, k, limit(p, dy)))
            nets = [train(a, y, b, dy, s) for s in range(5)]; q = np.mean([scores(n, b) for n, _ in nets], 0)
            out.setdefault(eye, {}).setdefault("sparrow", []).append(dict(way=way, dev=float(np.mean([(scores(n, b).argmax(1) == dy).mean() for n, _ in nets])), steps=[s for _, s in nets], limit=limit(q, dy)))
        best = max(rows, key=lambda r: (r[0], -r[3])); out[eye]["nearest"] = dict(dev=best[0], way=best[1], scale=best[2], k=best[3], limit=best[4]); out[eye]["sparrow"] = max(out[eye]["sparrow"], key=lambda r: r["dev"]); print(eye, out[eye], flush=True)
    grid = [((rule(dv["extra"], a, b) == dy).mean(), a, b) for a in (.1, .2, .3, .5) for b in np.linspace(5, 80, 26)]; out["rule"] = dict(zip(("dev", "seen", "size"), map(float, max(grid)))); print(out["rule"])
    (W.HOME / "docs/results").mkdir(exist_ok=True); (W.HOME / "docs/results/settings-1.json").write_text(json.dumps(out, indent=1))


def between(a, b, seed=0):
    d = np.asarray(a, float) - np.asarray(b, float); r = np.random.default_rng(seed); m = np.array([d[r.integers(len(d), size=len(d))].mean() for _ in range(10000)]) * 100
    return dict(points=round(d.mean() * 100, 1), low=round(float(np.percentile(m, 2.5)), 1), high=round(float(np.percentile(m, 97.5)), 1))


def test():
    where = W.HOME / "docs/results/test-1.json"
    if where.exists(): raise SystemExit("The test rooms have been scored already.")
    s = json.loads((W.HOME / "docs/results/settings-1.json").read_text()); tr, dv, te = load("train"), load("dev"), load("test"); y, dy, ty = tr["kind"], dv["kind"], te["kind"]
    mem = np.concatenate([np.flatnonzero(y == k)[:MEMORY] for k in range(KINDS)]); right, out = {}, dict(rooms=len(ty), fell=int(te["extra"][:, 0].sum()))
    rng = np.random.default_rng(1); draws = {n: [np.concatenate([rng.choice(np.flatnonzero(y == k), n, False) for k in range(KINDS)]) for _ in range(20)] for n in (1, 5, 10)}; saved = {}
    for eye in EYES:
        c = s[eye]["nearest"]; a, b = numbers(tr, eye, c["way"]), numbers(te, eye, c["way"]); p, _ = nearest(a[mem], y[mem], b, c["k"], c["scale"]); right[eye, "nearest"] = p.argmax(1) == ty; sure = p.max(1) >= c["limit"]
        o = out[eye] = dict(nearest=dict(right=float(right[eye, "nearest"].mean()), kinds=[float(right[eye, "nearest"][ty == k].mean()) for k in range(KINDS)], confusion=[[int(((p.argmax(1) == j) & (ty == k)).sum()) for j in range(KINDS)] for k in range(KINDS)], answers=float(sure.mean()), right_when_sure=float(right[eye, "nearest"][sure].mean()) if sure.any() else None))
        o["few"] = {n: float(np.mean([(nearest(a[d], y[d], b, 1, c["scale"])[0].argmax(1) == ty).mean() for d in ds])) for n, ds in draws.items()}
        fa, fb = numbers(tr, eye, "full"), numbers(te, eye, "full"); o["full"] = float((nearest(fa[mem], y[mem], fb, c["k"], c["scale"])[0].argmax(1) == ty).mean())
        g = s[eye]["sparrow"]; a, v, b = (numbers(d, eye, g["way"]) for d in (tr, dv, te)); nets = [train(a, y, v, dy, i)[0] for i in range(5)]; ps = [scores(n, b) for n in nets]; r = np.array([q.argmax(1) == ty for q in ps]); right[eye, "sparrow"] = r.mean(0); q = np.mean(ps, 0); sure = q.max(1) >= g["limit"]
        o["sparrow"] = dict(right=float(r.mean()), starts=r.mean(1).tolist(), kinds=[float(r[:, ty == k].mean()) for k in range(KINDS)], answers=float(sure.mean()), right_when_sure=float((q.argmax(1) == ty)[sure].mean()) if sure.any() else None, weights=sum(t.numel() for t in nets[0].parameters()))
        for i, n in enumerate(nets): saved |= {f"{eye}.{i}.{k}": t.cpu() for k, t in n.state_dict().items()}
        print(eye, json.dumps(o), flush=True)
    out["rule"] = float((rule(te["extra"], s["rule"]["seen"], s["rule"]["size"]) == ty).mean()); out["always_walk"] = float((ty == W.KINDS.index("clear")).mean())
    out["difference"] = {f"{c}: tribe - {o}": between(right["tribe", c], right[o, c]) for c in ("nearest", "sparrow") for o in ("vjepa", "random")}
    out["brain_helps"] = any(all(out["difference"][f"{c}: tribe - {o}"]["points"] >= 3 and out["difference"][f"{c}: tribe - {o}"]["low"] > 0 for o in ("vjepa", "random")) for c in ("nearest", "sparrow"))
    torch.save(saved, W.HOME / "models/sparrows.pt"); where.write_text(json.dumps(out, indent=1)); print(json.dumps(out["difference"]), out["rule"], out["always_walk"], "BRAIN HELPS:", out["brain_helps"])


if __name__ == "__main__":
    dict(pick=pick, test=test)[sys.argv[1]]()
