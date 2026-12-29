"""Let the duck roam: look for 4 s, choose, move, and again, in a walled room it has never seen.
The duck gets its camera, its own pose and its own track. It has no map of the room and is not told what is in it."""
import math
import numpy as np
import act, world as W
from world import mujoco, q

HALF, CELL, MANY = 2.5, .25, 3                   # the room is 5 m square; its floor is counted in squares of 25 cm


class Room(W.World):
    """Three balls, three toys, another duck and two panels, scattered at random between four walls."""

    def __init__(self, seed, split="test"):
        rng = np.random.default_rng([seed, 77, len(split)]); self.kind, self.seed, self.split = "room", seed, split
        spec = mujoco.MjSpec.from_file(str(q.MODEL)); w = spec.worldbody
        for k in list(spec.keys): spec.delete(k)
        spec.visual.global_.offwidth, spec.visual.global_.offheight = 720, 720
        spec.visual.headlight.ambient[:] = rng.uniform(.3, .55); spec.visual.headlight.diffuse[:] = rng.uniform(.2, .45)
        w.add_light(pos=[rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(1.8, 2.6)], dir=[rng.uniform(-.3, .3), rng.uniform(-.3, .3), -1], diffuse=np.array([1, rng.uniform(.85, 1), rng.uniform(.7, 1)]) * rng.uniform(.5, .9), castshadow=True)
        img = W.pattern(W.FLOORS[split][rng.integers(3)], rng); rep = rng.uniform(.8, 2); t = spec.add_texture(name="ground", type=mujoco.mjtTexture.mjTEXTURE_2D, width=512, height=512, nchannel=3); t.data = img.tobytes()
        mat = spec.add_material(name="ground", texrepeat=[rep, rep], texuniform=True, reflectance=0); mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "ground"; next(g for g in spec.geoms if g.name == "floor").material = "ground"
        self.floor = [round(float(v) / 255, 3) for v in img.reshape(-1, 3).mean(0)]
        box, solid, hues, self.items, put = mujoco.mjtGeom.mjGEOM_BOX, dict(contype=3, conaffinity=3, friction=[1, .005, .0001]), W.HUES[split], [], [(0., 0.)]

        def spot(gap, edge):
            for _ in range(500):
                p = rng.uniform(-HALF + edge, HALF - edge, 2)
                if all(math.dist(p, o) > gap for o in put): break
            put.append(tuple(p)); return float(p[0]), float(p[1])

        def note(kind, shape, name, size, at, yaw, rgb): self.items.append(dict(kind=kind, shape=shape, name=name, size=[round(float(v), 4) for v in size], at=[round(float(v), 4) for v in at], yaw=round(float(yaw), 4), rgb=[round(float(v), 3) for v in rgb]))
        tall = rng.uniform(.35, .6)
        for i, (x, y, a) in enumerate(((HALF, 0, 0), (-HALF, 0, 0), (0, HALF, math.pi / 2), (0, -HALF, math.pi / 2))):
            rgb = W.colour(rng, [(0, 1)], (0, .6), (.4, 1)); size, at = [.03, HALF + .03, tall], [x + (.03 if x > 0 else -.03 if x < 0 else 0), y + (.03 if y > 0 else -.03 if y < 0 else 0), tall]
            w.add_geom(name=f"wall{i}", type=box, size=size, pos=at, euler=[0, 0, a], rgba=[*rgb, 1], **solid); note("wall", "box", f"wall{i}", size, at, a, rgb)
        for i in range(2):
            x, y = spot(.8, .5); size, a, rgb = [.03, rng.uniform(.2, .35), rng.uniform(.2, .4)], rng.uniform(0, math.pi), W.colour(rng, [(0, 1)], (0, .7), (.4, 1))
            w.add_geom(name=f"panel{i}", type=box, size=size, pos=[x, y, size[2]], euler=[0, 0, a], rgba=[*rgb, 1], **solid); note("wall", "box", f"panel{i}", size, [x, y, size[2]], a, rgb)
        x, y = spot(.7, .4); a = rng.uniform(0, 2 * math.pi); self.other(spec, x, y, a); note("duck", "duck", "thing", [.06], [x, y, .13], a, self.shell)
        for i in range(MANY):
            x, y = spot(.7, .5); rgb = W.colour(rng, hues); b = w.add_body(name=f"ball{i}", pos=[x, y, .035]); b.add_freejoint(); b.add_geom(name=f"ball{i}", type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[.035, 0, 0], mass=.015, rgba=[*rgb, 1], **{**solid, "friction": [.5, .005, .0001]}); note("ball", "sphere", f"ball{i}", [.035, 0, 0], [x, y, .035], 0, rgb)
        for i in range(MANY):
            x, y = spot(.7, .5); rgb = W.colour(rng, hues); n = int(rng.integers(4)); shape = ("box", "cylinder", "ellipsoid", "capsule")[n]; s = rng.uniform(.009, .016, 3); a = rng.uniform(0, 6)
            b = w.add_body(name=f"toy{i}", pos=[x, y, s.max() + .012], euler=[0, 0, a]); b.add_freejoint(); b.add_geom(name=f"toy{i}", type=(box, mujoco.mjtGeom.mjGEOM_CYLINDER, mujoco.mjtGeom.mjGEOM_ELLIPSOID, mujoco.mjtGeom.mjGEOM_CAPSULE)[n], size=s, mass=.008, rgba=[*rgb, 1], **solid); note("toy", shape, f"toy{i}", s, [x, y, .015], a, rgb)
        self.speed, self.thing = .35, None; self.start(spec, rng, seed); m = self.duck.model; turn = rng.uniform(-math.pi, math.pi); self.duck.data.qpos[3:7] = [math.cos(turn / 2), 0, 0, math.sin(turn / 2)]; mujoco.mj_forward(m, self.duck.data)
        ids = {i["name"]: m.geom(i["name"]).id for i in self.items}; self.balls, self.toys = ([ids[f"{k}{i}"] for i in range(MANY)] for k in ("ball", "toy")); self.hard = {v for k, v in ids.items() if k[:4] in ("wall", "pane", "thin")}; self.beak = m.site("mouth_tip").id
        self.bumps, self.free, self.cells, self.nearest, self.trail = 0, 99, {(0, 0)}, 9., []

    def step(self, *a, **k):
        super().step(*a, **k); d = self.duck.data
        hit = any((c.geom1 in self.hard) != (c.geom2 in self.hard) and self.duck.model.geom_bodyid[c.geom2 if c.geom1 in self.hard else c.geom1] not in self.loose() for c in d.contact[:d.ncon])
        if hit and self.free > 50: self.bumps += 1          # a new bump, if a second has passed since the last touch
        self.free = 0 if hit else self.free + 1
        x, y, h = self.pose(); self.cells.add((math.floor(x / CELL + .5), math.floor(y / CELL + .5)))
        tip = d.site_xpos[self.beak]
        if tip[2] < .045: self.nearest = min(self.nearest, *(math.dist(tip[:2], d.geom_xpos[t][:2]) for t in self.toys))
        if self.record and self.ticks % 4 == 0: self.trail.append([round(float(v), 3) for v in (*d.qpos[:7], *self.duck.joints())] + [round(float(v), 3) for g in self.balls + self.toys for v in d.geom_xpos[g]])

    def loose(self):
        if not hasattr(self, "_loose"): self._loose = {0, *(int(self.duck.model.geom_bodyid[g]) for g in self.balls + self.toys)}
        return self._loose

    def look(self, note=None):
        """4 s of walking with the camera on, as in training."""
        out, n, to = [], 0, self.pose()[2]
        for i in range(int(W.LOOK * q.HZ)):
            self.ahead(self.speed, to)
            if (i + 1) * W.FPS / q.HZ >= n + 1: out.append(self.see()); n += 1; note and n % 3 == 0 and note(self, out[-1])
        return np.stack(out)


def way(w):
    """Which way to turn: to the side where the duck has been less, by its own track."""
    x, y, h = w.pose(); seen = {s: sum(math.dist((cx * CELL, cy * CELL), (x + .6 * math.cos(h + s * 1.4), y + .6 * math.sin(h + s * 1.4))) < .55 for cx, cy in w.cells) for s in (-1, 1)}
    return 1 if seen[1] < seen[-1] else -1 if seen[-1] < seen[1] else 1 if (w.ticks // 7) % 2 else -1


def turn(w, by):
    last, done = w.pose()[2], 0.
    for _ in range(400):
        w.step((0, 0, math.copysign(1.8, by))); h = w.pose()[2]; done += (h - last + math.pi) % (2 * math.pi) - math.pi; last = h
        if abs(done) > abs(by): break
    for _ in range(20): w.step()


def roam(w, choose, seconds=90, log=None):
    """The loop. `choose(frames)` returns a move or "unsure"."""
    [w.step() for _ in range(50)]; waits, out = 0, []
    while w.ticks < seconds * q.HZ and not w.fell:
        t, spots = w.ticks / q.HZ, []; frames = w.look(lambda w, i: act.find(w, spots, i)); c = choose(frames); move = c["move"]; balls = [w.duck.data.geom_xpos[b].copy() for b in w.balls]; x, y, h = w.pose()
        row = dict(t=round(t, 2), at=[round(x, 3), round(y, 3)], decided=round(w.ticks / q.HZ, 2), move=move, worked=None)
        if move == "kick":
            w.kicks = 0; act.chase(w, spots, .09, act.HIGH["ball"], tries=2); [w.step() for _ in range(40)]; row["worked"] = bool(w.kicks and max(math.dist(w.duck.data.geom_xpos[b][:2], o[:2]) for b, o in zip(w.balls, balls)) >= .3)
        elif move == "ground_pick":
            w.nearest = 9.; side = act.approach(w, spots, .078, 0., act.HIGH["toy"], most=12.); w.look_at(None)
            if side is not None: [w.step() for _ in range(60)]; act.play(w, "alpha_ground_pick", 2.8, True); [w.step() for _ in range(50)]
            row["worked"] = w.nearest <= .03; turn(w, way(w) * math.radians(80))          # it lets go, so it turns to move on
        elif move == "turn": turn(w, way(w) * math.radians(80))
        elif move != "walk":                             # another duck, or not sure: wait, and the second time go round
            waits += 1; [w.step() for _ in range(75)]
            if waits >= 2: turn(w, way(w) * math.radians(80)); waits = 0
        if move not in ("stand", "unsure"): waits = 0
        w.look_at(None); row |= dict(end=round(w.ticks / q.HZ, 2)); out.append(row | {k: v for k, v in c.items() if k not in ("move",)}); log and log(row)
    return dict(steps=out, seconds=round(w.ticks / q.HZ, 1), cells=len(w.cells), bumps=w.bumps, fell=w.fell, kicks=sum(r["move"] == "kick" and bool(r["worked"]) for r in out), picks=sum(r["move"] == "ground_pick" and bool(r["worked"]) for r in out))
