"""Frames in, a move out. The eyes and the chooser can be swapped; the settings come from the development rooms (docs/results/settings-1.json)."""
import base64, json, time
import numpy as np, torch
import eyes, record, score, world as W

SAY = dict(ball="a ball", toy="a small toy", wall="a wall", duck="another duck", clear="clear floor")
LABEL = dict(tribe="TRIBE v2", vjepa="V-JEPA 2", random="TRIBE with random weights")


def last_look(frames): return frames[np.linspace(0, 64, 17)[1:].round().astype(int) - 1]


class Cortex:
    """TRIBE's prediction for 20,484 points of an average person's cortex, against its own usual level over 300 development rooms."""

    def __init__(self, see=None, brains=None):
        self.see = see or eyes.Eyes(); brains = {} if brains is None else brains; self.brain = brains.setdefault("tribe", None) or eyes.Brain(score.DEVICE); brains["tribe"] = self.brain
        d = np.load(W.HOME / "models/calm.npz"); self.mid, self.spread = d["mid"], d["spread"]

    def raw(self, looks): return self.brain.think(np.repeat(np.asarray(looks)[:, None], 8, 1), True)[1]

    def __call__(self, frames, look=None):
        """Four pictures of the cortex, one for each second of looking."""
        looks = [self.see.look(frames[np.clip(np.linspace(e - 64, e, 17)[1:].round().astype(int) - 1, 0, 63)][None])[0] for e in (16, 32, 48)]
        z = (self.raw(looks + [self.see.look(last_look(frames)[None])[0] if look is None else look]) - self.mid) / self.spread
        return [base64.b64encode(np.clip(v * 42 + 128, 0, 255).astype(np.uint8).tobytes()).decode() for v in z]


class Chooser:
    def __init__(self):
        d = np.load(W.HOME / "models/chooser.npz", allow_pickle=True); self.d = {k: d[k] for k in d.files}; self.set = json.loads((W.HOME / "docs/results/settings-1.json").read_text())
        self.see, self.brains, self.mem, self.nets, self.cortex = eyes.Eyes(), {}, {}, {}, None
        saved = torch.load(W.HOME / "models/sparrows.pt", map_location="cpu", weights_only=True)
        for eye in score.EYES:
            self.nets[eye] = []
            for i in range(5):
                part = {k.split(".", 2)[2]: v for k, v in saved.items() if k.startswith(f"{eye}.{i}.")}; n = score.Sparrow(len(part["mid"])); n.load_state_dict(part); self.nets[eye].append(n.eval().to(score.DEVICE))

    def __call__(self, frames, eye="tribe", reader="nearest"):
        t = time.time(); c = self.set[eye][reader]; eight = c["way"] == "eight"
        half = lambda s: np.clip(np.linspace(s - 64, s, 17)[1:].round().astype(int) - 1, 0, 63)
        look = np.stack([self.see.look(frames[half(s)][None])[0] for s in (record.STEPS if eight else record.STEPS[-1:])]); x = dict(many=look[None])
        n = score.numbers(x, eye, c["way"], self.brains)
        if (eye, c["way"]) not in self.mem: self.mem[eye, c["way"]] = score.numbers(self.d, eye, c["way"], self.brains)
        mem = self.mem[eye, c["way"]]; s = self.set[eye]["nearest"]; near = score.nearest(mem, self.d["kind"], n, 5, s["scale"])[1][0]
        p = (score.nearest(mem, self.d["kind"], n, c["k"], c["scale"])[0] if reader == "nearest" else np.mean([score.scores(m, n) for m in self.nets[eye]], 0))[0]
        # A limit above 1 means no level was good enough on the development rooms, so the chooser always answers.
        took = time.time() - t; top = int(p.argmax()); sure = c["limit"] > 1 or p[top] >= c["limit"]; kind = W.KINDS[top]; how = f"{round(p[top] * c['k'])} of the {c['k']} closest examples show" if reader == "nearest" else "The Sparrow reads this as"
        out = dict(move=W.MOVES[kind] if sure else "unsure", bars=[(W.MOVES[k], round(float(p[i]), 3)) for i, k in enumerate(W.KINDS)], took=round(took, 2), eye=LABEL[eye],
                   why=f"{how} {SAY[kind]}." + ("" if sure else " That is not sure enough, so the duck stands still."), near=[dict(kind=W.KINDS[self.d["kind"][i]], img=base64.b64encode(self.d["thumb"][i]).decode()) for i in near])
        self.cortex = self.cortex or Cortex(self.see, self.brains)
        out["cortex"] = self.cortex(frames, look[-1]); return out
