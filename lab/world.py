"""Rooms for a simulated MicroDuck that looks through its own head camera. Physics is Quack's rehearsal (app/rehearse.py), used as it is."""
import colorsys, math, os, pathlib, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

HOME = pathlib.Path(__file__).resolve().parent.parent
QUACK = pathlib.Path(os.environ.get("QUACK_REPO") or HOME / ".quack").expanduser()
sys.path.insert(0, str(QUACK)); sys.dont_write_bytecode = True
from app import rehearse as q  # noqa: E402
import mujoco  # noqa: E402

KINDS = ("ball", "toy", "wall", "duck", "clear")
MOVES = dict(ball="kick", toy="ground_pick", wall="turn", duck="stand", clear="walk")
SIZE, FPS, LOOK = 256, 16, 4.                    # pixels, frames a second, seconds in one look
TALL = 62.                                       # the real camera's 62 degrees run up and down, because it is mounted a quarter turn round
WIDE = 2 * math.degrees(math.atan(math.tan(math.radians(TALL / 2)) * 9 / 16))
POLICIES = HOME / "models/policies"


def rot(w):
    R = np.zeros(9); mujoco.mju_quat2Mat(R, np.asarray(w, float)); return R.reshape(3, 3)


def colour(rng, hues, s=(.45, 1), v=(.45, 1)):
    lo, hi = hues[rng.integers(len(hues))]
    return colorsys.hsv_to_rgb(rng.uniform(lo, hi) % 1, rng.uniform(*s), rng.uniform(*v))


# The test looks share no floor pattern and no object hue with the examples.
HUES = dict(train=[(.0, .12), (.28, .42), (.55, .68)], test=[(.16, .24), (.46, .52), (.74, .92)])
FLOORS = dict(train=("plain", "checks", "planks"), test=("tiles", "carpet", "marble"))


def pattern(kind, rng, n=512):
    a, b = (np.array(colorsys.hsv_to_rgb(rng.random(), rng.uniform(0, .35), rng.uniform(.25, .95))) for _ in range(2))
    b = a * .75 + b * .25; y, x = np.mgrid[:n, :n]
    if kind == "plain":
        m = rng.random((n, n)) * .15
    elif kind == "checks":
        m = ((x // 64 + y // 64) % 2).astype(float)
    elif kind == "planks":
        m = rng.random(8)[x // 64] * .7 + (x % 64 < 3) + .1 * np.sin(y / 9 + 3 * (x // 64))
    elif kind == "tiles":
        m = ((x % 128 < 5) | (y % 128 < 5)) + rng.random((4, 4))[y // 128, x // 128] * .3
    elif kind == "carpet":
        m = rng.random((n, n)) * .6 + .4 * (np.sin(x / 11) * np.sin(y / 13) > 0)
    else:
        m = np.abs(np.sin(x / 47 + 2.5 * np.sin(y / 61 + rng.random() * 6) + 1.3 * np.sin((x + y) / 37)))
    m = np.clip(m, 0, 1)[..., None]
    return (255 * (a * (1 - m) + b * m)).astype(np.uint8)


class Neck:
    """The official walk with a head command (neck pitch, head pitch, head yaw, head roll, in radians), which Quack's rehearsal leaves at zero. Eased in: a jump can tip the duck over."""

    def __init__(self, net):
        self.net, self.mouth, self.owns_mouth, self.now, self.want = net, net.mouth, net.owns_mouth, np.zeros(4), np.zeros(4)

    def __call__(self, obs):
        self.now = self.now + .06 * (self.want - self.now); obs = np.array(obs, copy=True); k = len(obs) - (14 if self.mouth else 13) + 3; obs[k:k + 4] = self.now
        return self.net(obs)


class World:
    """One room with at most one thing that matters in it. `kind` is what the simulator put there; the duck is never told."""

    def __init__(self, kind, seed, split="train", where=None):
        rng = np.random.default_rng([seed, KINDS.index(kind), len(split)]); self.kind, self.seed, self.split = kind, seed, split
        spec = mujoco.MjSpec.from_file(str(q.MODEL)); w = spec.worldbody
        for k in list(spec.keys): spec.delete(k)
        spec.visual.global_.offwidth, spec.visual.global_.offheight = 720, 720
        spec.visual.headlight.ambient[:] = rng.uniform(.3, .55); spec.visual.headlight.diffuse[:] = rng.uniform(.2, .45)
        warm = np.array([1, rng.uniform(.85, 1), rng.uniform(.7, 1)])
        w.add_light(pos=[rng.uniform(-1, 2), rng.uniform(-1.5, 1.5), rng.uniform(1.6, 2.6)], dir=[rng.uniform(-.3, .3), rng.uniform(-.3, .3), -1], diffuse=warm * rng.uniform(.5, .9), castshadow=True)
        img = pattern(FLOORS[split][rng.integers(3)], rng); rep = rng.uniform(.8, 2)
        t = spec.add_texture(name="ground", type=mujoco.mjtTexture.mjTEXTURE_2D, width=img.shape[1], height=img.shape[0], nchannel=3); t.data = img.tobytes()
        mat = spec.add_material(name="ground", texrepeat=[rep, rep], texuniform=True, reflectance=0); mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "ground"
        next(g for g in spec.geoms if g.name == "floor").material = "ground"
        hues, box, solid = HUES[split], mujoco.mjtGeom.mjGEOM_BOX, dict(contype=3, conaffinity=3, friction=[1, .005, .0001])
        # The far room, the same for every kind, so that the background gives nothing away.
        far = rng.uniform(2.4, 4.); wall = [*colour(rng, [(0, 1)], (0, .3), (.5, 1)), 1]
        w.add_geom(type=box, size=[.05, 5, 1.2], pos=[far, 0, 1.2], rgba=wall, contype=0, conaffinity=0)
        for side in (-1, 1): w.add_geom(type=box, size=[4, .05, 1.2], pos=[1, side * rng.uniform(1.5, 2.6), 1.2], rgba=wall, contype=0, conaffinity=0)
        for _ in range(rng.integers(0, 4)):
            size = rng.uniform([.08, .08, .1], [.35, .35, .5])
            w.add_geom(type=box, size=size, pos=[rng.uniform(1.9, far), rng.uniform(-1.3, 1.3), size[2]], rgba=[*colour(rng, [(0, 1)], (0, .8)), 1], contype=0, conaffinity=0)
        if rng.random() < .4:                    # a flat patch on the floor, coloured like the things that matter
            w.add_geom(type=mujoco.mjtGeom.mjGEOM_CYLINDER if rng.random() < .5 else box, size=[rng.uniform(.03, .15), rng.uniform(.03, .15) if rng.random() < .5 else .001, .0008],
                       pos=[rng.uniform(.6, 1.5), rng.uniform(-.35, .35), .0008], rgba=[*colour(rng, hues), 1], contype=0, conaffinity=0)
        self.speed = rng.uniform(.3, .4)               # what we ask for. The official walk ignores less than about 0.25 and goes at about 0.4 of it
        near = where if where is not None else rng.uniform(.5, .9)      # how far ahead the thing is when the duck decides
        x, side = near + self.speed * LOOK * .4, rng.uniform(-.13, .13) * near
        rgba, self.thing, self.put = [*colour(rng, hues), 1], None, [x, side]
        if kind == "ball":                       # Pollen's kick ball: 70 mm, 15 g
            b = w.add_body(name="thing", pos=[x, side, .035]); b.add_freejoint()
            b.add_geom(name="thing", type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[.035, 0, 0], mass=.015, rgba=rgba, **{**solid, "friction": [.5, .005, .0001]})
        elif kind == "toy":
            t = [box, mujoco.mjtGeom.mjGEOM_CYLINDER, mujoco.mjtGeom.mjGEOM_ELLIPSOID, mujoco.mjtGeom.mjGEOM_CAPSULE][rng.integers(4)]; s = rng.uniform(.009, .016, 3)
            b = w.add_body(name="thing", pos=[x, side, s.max() + .012], euler=[0, 0, rng.uniform(0, 6)]); b.add_freejoint()
            b.add_geom(name="thing", type=t, size=s, mass=.008, rgba=rgba, **solid)
        elif kind == "wall":
            half = [.03, rng.uniform(.35, .9), rng.uniform(.15, .5)]; x += rng.uniform(-.1, .2); self.put[0] = x
            w.add_geom(name="thing", type=box, size=half, pos=[x + .03, side, half[2]], euler=[0, 0, rng.uniform(-.25, .25)], rgba=[*colour(rng, [(0, 1)], (0, .7), (.3, 1)), 1], **solid)
        elif kind == "duck":
            self.other(spec, x, side, rng.uniform(0, 2 * math.pi))
        self.start(spec, rng, seed)
        if kind != "clear": self.thing = self.duck.model.geom("thing").id

    def start(self, spec, rng, seed):
        """Put the duck in the finished room."""
        d = self.duck = q.Duck(False); d.model = m = spec.compile(); m.opt.timestep = 1 / q.HZ / q.SUBSTEPS
        d.data = mujoco.MjData(m); d.servos = q.Servos(m); mujoco.mj_setConst(m, d.data)
        yaw = rng.uniform(-3, 3) * math.pi / 180
        d.data.qpos[:7] = [0, 0, .12, math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]; d.data.qpos[d.at[:, 0]] = d.home + rng.uniform(-.03, .03, 15) * (np.arange(15) != q.MOUTH)
        d.servos.random, d.servos.queue = np.random.default_rng([seed, 5]), [d.joints()] * 7
        mujoco.mj_forward(m, d.data)
        self.net, self.rng, self.tilt = Neck(q.Network(POLICIES / "velstand.onnx")), rng, rng.normal(0, math.radians(.7), 3)
        self.blur, self.noise, self.gain = rng.uniform(0, .12), rng.uniform(0, 6), rng.uniform(.8, 1.2)
        self.renderer = self.last = self.watch = None; self.lean = 0.; self.film, self.ticks, self.touched, self.fell = [], 0, False, False
        self.record, self.seen, self.sparkle = False, [], np.random.default_rng([seed, 9])       # record=True keeps the camera pictures for the playground

    def other(self, spec, x, y, yaw):
        """A second duck that stands still: the same shell, frozen at rest, with a plain cylinder to bump into."""
        d = q.Duck(False); m = d.model; turn = np.array([math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)])
        shell, beak = [(.93, .93, .9), (.98, .82, .2), (.35, .4, .45)][self.seed % 3], (.95, .55, .1); self.facing, self.shell = yaw, shell
        for g in range(m.ngeom):
            if m.geom_dataid[g] < 0 or not m.geom_bodyid[g]: continue
            mesh, at, w4 = m.geom_dataid[g], d.data.geom_xpos[g].copy(), np.zeros(4); mujoco.mju_mat2Quat(w4, d.data.geom_xmat[g])
            back, fixed, p = np.zeros(4), np.zeros(4), np.zeros(3)          # undo the mesh's own recentring, which the compiler applies again
            mujoco.mju_negQuat(back, m.mesh_quat[mesh]); mujoco.mju_mulQuat(fixed, w4, back); mujoco.mju_rotVecQuat(p, m.mesh_pos[mesh], fixed); at -= p
            both, moved = np.zeros(4), np.zeros(3); mujoco.mju_mulQuat(both, turn, fixed); mujoco.mju_rotVecQuat(moved, at, turn)
            part = m.body(m.geom_bodyid[g]).name
            spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_MESH, meshname=m.mesh(mesh).name, pos=moved + [x, y, 0], quat=both, rgba=[*(beak if "jaw" in part or "foot" in part or "ankle" in part else shell), 1], contype=0, conaffinity=0)
        spec.worldbody.add_geom(name="thing", type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[.06, .13, 0], pos=[x, y, .13], rgba=[0, 0, 0, 0], contype=3, conaffinity=3, group=3)

    # ---- what the duck has: its camera, its joints, its gyroscope, its policies
    def eye(self):
        """Camera place and axes, from the head pose. On a real duck this comes from joint angles and the motion sensor."""
        s = self.duck.model.site("head_camera").id; return self.duck.data.site_xpos[s], self.duck.data.site_xmat[s].reshape(3, 3)

    def see(self):
        """One frame: the middle square of the tall picture. The head tips the camera about 12 degrees down, so this is the floor ahead up to eye level."""
        if self.renderer is None:
            self.renderer = mujoco.Renderer(self.duck.model, 456, SIZE); self.opt = mujoco.MjvOption(); self.opt.geomgroup[:] = [1, 1, 1, 0, 0, 0]
        p, R = self.eye(); r, scn = self.renderer, self.renderer.scene
        cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_FREE
        r.update_scene(self.duck.data, cam, self.opt)
        for c in scn.camera:
            f, u = R @ rot_vec(self.tilt) @ [1, 0, 0], R @ rot_vec(self.tilt) @ [0, 0, 1]; near = .012
            c.pos, c.forward, c.up = p + R[:, 0] * .012, f, u; c.frustum_near, c.frustum_far = near, 20
            top = near * math.tan(math.radians(TALL / 2)); c.frustum_top, c.frustum_bottom, c.frustum_center, c.frustum_width = top, -top, 0, top * SIZE / 456
        img = r.render()[100:100 + SIZE].astype(np.float32)
        if self.last is not None: img = img * (1 - self.blur) + self.last * self.blur
        self.last = img
        out = np.clip(img * self.gain + self.sparkle.normal(0, self.noise, img.shape), 0, 255).astype(np.uint8)
        if self.record: self.seen.append((self.ticks / q.HZ, out))
        return out

    def look_at(self, far, z=0.):
        """Keep the camera on a spot `far` metres ahead and `z` high. far=None looks level again."""
        x, y, h = self.pose(); self.watch = None if far is None else (x + math.cos(h) * far, y + math.sin(h) * far, z)
        if far is None: self.net.want = np.zeros(4)

    def aim(self):
        """Turn the head until the camera really points at the spot. The walk tips the head up by several degrees, so a fixed angle is not enough. The policy was trained with up to 1.1 rad."""
        p, R = self.eye(); c = R.T @ (np.array(self.watch) - p); w, ahead = self.net.want, max(c[0], .02)          # the spot as the camera sees it: forward, left, up
        down, left = math.atan2(-c[2], ahead), math.atan2(c[1], ahead)
        w[1] = np.clip(w[1] + .12 * down, 0, 1.1); w[2] = np.clip(w[2] + .1 * left, -.7, .7)

    def ray(self, u, v, z=0.):
        """Where a pixel of `see()` meets the floor, or the level `z` above it, in metres ahead and to the left of the duck. The camera's small tilt error is not known to the duck."""
        p, R = self.eye(); k = math.tan(math.radians(TALL / 2)) / 228
        g = R @ np.array([1., -(u - SIZE / 2) * k, -(v - SIZE / 2) * k])
        if g[2] > -.02: return None
        hit = p - g * ((p[2] - z) / g[2]); w = self.duck.data.qpos; yaw = math.atan2(2 * (w[3] * w[6] + w[4] * w[5]), 1 - 2 * (w[5] ** 2 + w[6] ** 2)); dx, dy = hit[:2] - w[:2]
        return math.cos(yaw) * dx + math.sin(yaw) * dy, -math.sin(yaw) * dx + math.cos(yaw) * dy

    def pose(self):
        """x, y and heading, for the duck's own dead reckoning."""
        w = self.duck.data.qpos; return float(w[0]), float(w[1]), math.atan2(2 * (w[3] * w[6] + w[4] * w[5]), 1 - 2 * (w[5] ** 2 + w[6] ** 2))

    def step(self, twist=(0, 0, 0), net=None, scale=None):
        d, still = self.duck, math.hypot(*twist) < .05 and net is None
        if self.watch and net is None: self.aim()
        d.step(net or self.net, list(twist), scale or (1. if still else .9), .8 if still else 1.)
        self.ticks += 1; m = d.model
        self.fell |= bool(rot(d.data.qpos[3:7])[2, 2] < .5 or d.data.qpos[2] < .05)
        if self.thing is not None:
            for c in d.data.contact[:d.data.ncon]:
                if self.thing in (c.geom1, c.geom2) and m.geom(c.geom1 + c.geom2 - self.thing).name != "floor": self.touched = True
        if self.record and self.ticks % 6 == 0 and (not self.seen or self.seen[-1][0] < self.ticks / q.HZ - .08): self.see()
        if self.ticks % 2: self.film.append([round(float(v), 4) for v in (*d.data.qpos[:7], *d.joints())] + ([round(float(v), 4) for v in d.data.geom_xpos[self.thing]] if self.thing is not None else []))

    def ahead(self, speed, heading=0.):
        """Walk and hold a heading by the motion sensor."""
        off = (heading - self.pose()[2] + math.pi) % (2 * math.pi) - math.pi; self.lean = float(np.clip(self.lean + .06 * off, -1, 1))       # the walk leans about 7 degrees to the left, so correct what stays
        self.step((speed, 0, float(np.clip(3 * off + self.lean, -1.5, 1.5))))

    def shape(self):
        """The thing, for drawing it on the page. The duck never gets this."""
        if self.thing is None: return None
        m, d, g = self.duck.model, self.duck.data, self.thing; R = d.geom_xmat[g].reshape(3, 3)
        name = {2: "sphere", 3: "capsule", 4: "ellipsoid", 5: "cylinder", 6: "box"}[int(m.geom_type[g])]
        return dict(kind=self.kind, shape=name, size=m.geom_size[g].round(4).tolist(), at=d.geom_xpos[g].round(4).tolist(), yaw=getattr(self, "facing", math.atan2(R[1, 0], R[0, 0])), rgb=[float(v) for v in getattr(self, "shell", m.geom_rgba[g][:3])])

    def first_look(self, note=None):
        """Stand a second, then walk on slowly for 4 s with the camera running. Returns the 64 frames."""
        for _ in range(50): self.step()
        out, n = [], 0
        for i in range(int(LOOK * q.HZ)):
            self.ahead(self.speed)
            if (i + 1) * FPS / q.HZ >= n + 1: out.append(self.see()); n += 1; note and n % 3 == 0 and note(self, out[-1])
        return np.stack(out)

    def close(self):
        if self.renderer: self.renderer.close(); self.renderer = None


def rot_vec(v):
    a = np.linalg.norm(v)
    if a < 1e-9: return np.eye(3)
    w = np.zeros(4); mujoco.mju_axisAngle2Quat(w, v / a, a); return rot(w)
