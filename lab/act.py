"""Do the chosen move with the official policies. The duck uses its camera, Pollen's detector and dead reckoning, never the simulator's own positions."""
import math
import numpy as np
import world as W
from detect import Detector

NEED = dict(kick="ball", ground_pick="toy")
_detector = None


def find(w, spots, img=None):
    """Add one sighting: where the detector's box meets the floor, kept in the duck's own map."""
    global _detector
    _detector = _detector or Detector(); b = _detector(w.see() if img is None else img); at = b and w.ray(b[1], b[2])
    if at and .2 < at[0] < 1.6:
        x, y, h = w.pose(); at = (at[0] + (.02 if b[3] * at[0] > 12 else .005), at[1]); spots.append((x + math.cos(h) * at[0] - math.sin(h) * at[1], y + math.sin(h) * at[0] + math.cos(h) * at[1], at[0], b[3]))


def place(spots):
    """Where most sightings agree, from the six nearest of that group: near ones are the most exact."""
    if len(spots) < 3: return None
    s = np.array(spots); s = s[np.argsort(s[:, 2])]; reach = .05 + .12 * s[:, 2]
    friends = (np.hypot(s[:, None, 0] - s[None, :, 0], s[:, None, 1] - s[None, :, 1]) < np.maximum(reach[:, None], reach[None])); votes = (friends / s[None, :, 2]).sum(1)
    if friends.sum(1).max() < 3: return None
    return np.median(s[friends[votes.argmax()]][:6, :2], 0)


def go(w, spots, ahead, side, most=14.):
    """Walk until the thing is `ahead` m in front and `side` m to the left. side=None picks the nearer foot."""
    paused = False
    for i in range(int(most * 50)):
        if i % 6 == 0: find(w, spots)
        at = place(spots)
        if at is None:
            if i > 400: return None
            w.step((0, 0, 1.8 if (i // 40) % 4 in (0, 3) else -1.8) if i > 60 else (0, 0, 0)); continue          # look left and right for it
        x, y, h = w.pose(); dx, dy = at[0] - x, at[1] - y; far = math.hypot(dx, dy)
        left = -math.sin(h) * dx + math.cos(h) * dy
        if side is None and far < .45: side = .045 if left > 0 else -.045
        if not paused and far < .56:                 # stop once and look while standing still: these are the best sightings
            paused, still = True, []
            for j in range(75):
                w.step()
                if j > 24 and j % 6 == 0: find(w, still)
            if len(still) >= 3 and np.hypot(*(np.median(np.array(still)[:, :2], 0) - at)) < .15: spots[:] = still
            continue
        want = math.atan2(dy, dx) - math.asin(np.clip((side or 0) / max(far, .1), -.8, .8))
        if math.cos(h) * dx + math.sin(h) * dy <= ahead + .016:
            w.spot = (at, side); return side or 0
        w.ahead(.3, want)
        if w.fell: return None
    return None


HIGH = dict(ball=.035, toy=.013)                  # the middle of the thing above the floor


def glance(w, spots, z, far=.2):
    """One sighting with the head turned to the thing. Uses the middle of the box at the thing's own height, which stays right when looking steeply down.
    The picture is made smaller first, because the detector was made for small things. A sighting cut off by the edge gives no place, since its middle is wrong, but it does say that the thing is there: returns "edge"."""
    global _detector
    _detector = _detector or Detector(); img = w.see(); b = _detector(img, shrink=1 if far > .6 else 2 if far > .35 else 5 if z > .03 else 2.5)
    if not b: return None
    if b[1] - b[3] / 2 < 3 or b[1] + b[3] / 2 > W.SIZE - 3 or b[2] > W.SIZE - 3 or b[2] - b[4] < 3: return "edge"
    at = w.ray(b[1], b[2] - b[4] / 2, z)
    if at and .03 < at[0] < 1.6:
        x, y, h = w.pose(); spots.append((x + math.cos(h) * at[0] - math.sin(h) * at[1], y + math.sin(h) * at[0] + math.cos(h) * at[1], at[0], b[3]))
        u, v, r = int(b[1]), int(b[2] - b[4] / 2), max(2, int(b[3] / 6)); w.tint = tint(np.median(img[max(v - r, 0):v + r, max(u - r, 0):u + r].reshape(-1, 3), 0))


def approach(w, spots, ahead, side, z, most=20.):
    """Walk up with the eyes on the thing. Stop a step short, look down, measure and line up. Then take the last step and look once more."""
    end, at, w.checks = w.ticks + int(most * 50), None, 0

    def rel():
        x, y, h = w.pose(); dx, dy = at[0] - x, at[1] - y; return math.cos(h) * dx + math.sin(h) * dy, -math.sin(h) * dx + math.cos(h) * dy

    def bearing():                                   # how far to turn so that the thing ends up `side` to the left
        fwd, left = rel(); return math.atan2(left, fwd) - math.asin(np.clip((side or 0) / max(math.hypot(fwd, left), .05), -.8, .8))

    def look():
        nonlocal at
        still = []; w.watch = (*at, z)
        for j in range(64):
            w.step()
            if j > 24 and j % 6 == 0: glance(w, still, z)
        w.checks += 1
        if len(still) >= 3: spots[:] = still; at = np.median(np.array(still)[:, :2], 0); w.watch = (*at, z)

    for stop in (ahead + .09, ahead):
        while True:
            if w.ticks >= end or w.fell: w.look_at(None); return None
            if w.ticks % 6 == 0: glance(w, spots, z, math.hypot(*rel()) if at is not None else 1)
            at = place(spots)
            if at is None:
                w.look_at(.9, z); i = int(most * 50) - (end - w.ticks); w.step((0, 0, 1.8 if (i // 40) % 4 in (0, 3) else -1.8) if i > 60 else (0, 0, 0)); continue
            fwd, left = rel(); w.watch = (*at, z)
            if fwd <= stop + .016: break
            w.ahead(.3, w.pose()[2] + bearing())
        if side is None: side = .045 if rel()[1] > 0 else -.045
        if stop > ahead:
            look()
            for _ in range(3): # line up on the spot, then measure again
                if abs(bearing()) < .1: break
                way = math.copysign(1.6, bearing())
                for _ in range(80):
                    if bearing() * way <= .05: break
                    w.step((0, 0, way))
                look()
    w.spot = (at, side); return side          # the head stays down: the caller levels it


def tint(rgb):
    rgb = np.asarray(rgb, np.float32) + 4; return rgb / rgb.sum(-1, keepdims=True)          # colour without brightness, so shade matters less


def follow(w, z):
    """Find the thing by the colour it had when it was last seen whole. Half a ball at the feet confuses the detector, but not this. Returns a place, "edge" or None."""
    from scipy import ndimage
    if getattr(w, "tint", None) is None: return None
    blobs, n = ndimage.label(np.abs(tint(ndimage.uniform_filter(w.see().astype(np.float32), (9, 9, 0))) - w.tint).sum(-1) < .13); best = None
    for i, (rows, cols) in enumerate(ndimage.find_objects(blobs), 1):
        area = int((blobs[rows, cols] == i).sum()); cut = rows.start < 3 or cols.start < 3 or rows.stop > W.SIZE - 3 or cols.stop > W.SIZE - 3
        if cut: good = area > 1200          # big and cut off: at the feet
        else:
            at = w.ray((cols.start + cols.stop) / 2, (rows.start + rows.stop) / 2, z); p = w.eye()[0]; x, y, h = w.pose()
            size = at and 379 * 2 * z / math.dist(p, (x + math.cos(h) * at[0] - math.sin(h) * at[1], y + math.sin(h) * at[0] + math.cos(h) * at[1], z))          # how wide it should look from there
            good = at and .5 < (cols.stop - cols.start) / size < 1.7 and area > .5 * (cols.stop - cols.start) * (rows.stop - rows.start)
        if good and (best is None or area > best[0]): best = (area, "edge" if cut else at)
    return best and best[1]


def peek(w, far, z, wait=64):
    """Stand and look at a spot `far` metres ahead, or keep looking where the thing should be (far=0). Returns the sightings, "edge" if the thing is partly out of the picture, or None."""
    now, edge = [], 0; far and w.look_at(far, z)
    for j in range(wait + 30):
        w.step()
        if j > wait and j % 6 == 0:
            at = follow(w, z)
            if at == "edge": edge += 1
            elif at: x, y, h = w.pose(); now.append((x + math.cos(h) * at[0] - math.sin(h) * at[1], y + math.sin(h) * at[0] + math.cos(h) * at[1], math.hypot(*at), 0))
    return now if len(now) >= 3 else "edge" if edge >= 3 else None


def chase(w, spots, ahead, z, tries=3):
    """Kick, step back and look. Still there: line up again. Always the left foot: after a walk the right one stops a little behind, and its kick often misses. Returns the side and where the ball was when the last kick began."""
    side, before = .045, None
    for n in range(tries):
        now = approach(w, spots, ahead, side, z); w.look_at(None)
        if now is None: break
        side = now
        for _ in range(60): w.step()                 # head level, sway gone: how the kick was trained to start
        before = w.duck.data.geom_xpos[w.thing].copy() if w.thing is not None else None; w.kicks = n + 1; w.from_pose = w.pose()
        play(w, "ball_kick_left" if side > 0 else "ball_kick_right", .5)
        if n == tries - 1: break
        for _ in range(25): w.step()
        w.watch = (*w.spot[0], z)
        for _ in range(60): w.step((-.35, 0, 0))     # from a step back the whole ball is in the picture
        near = peek(w, 0, z, 30); near = near and near != "edge" and [g for g in near if math.dist(g[:2], w.spot[0]) < .25]
        if not near or len(near) < 3: break          # gone from where it was: kicked
        spots[:] = near
    w.look_at(None); return side, before


def play(w, name, seconds, phase=False):
    net = W.q.Network(W.POLICIES / f"{name}.onnx"); low = []
    s, n = w.duck.model.site("mouth_tip").id, int(seconds * 50)
    for i in range(n):
        a = math.tau * i / n; w.step((math.cos(a), math.sin(a), 0) if phase else (0, 0, 0), net, 1.); low.append([*w.duck.data.site_xpos[s], *(w.duck.data.geom_xpos[w.thing] if w.thing is not None else [9, 9, 9])])
    return np.array(low)


def act(w, move, spots=None, look=True):
    """Run the move. Returns what happened, judged by the simulator after the fact."""
    start, spots, beak, side = w.pose(), [] if spots is None else spots, None, None
    thing = lambda: w.duck.data.geom_xpos[w.thing].copy() if w.thing is not None else None
    before = thing()
    if move in NEED:
        want = (.09 if move == "kick" else .078, None if move == "kick" else 0.)
        if look and move == "kick":
            side, hit = chase(w, spots, .09, HIGH["ball"])
            if hit is not None: before = hit; t, (x, y, h) = hit, w.from_pose; w.gap = (math.cos(h) * (t[0] - x) + math.sin(h) * (t[1] - y), -math.sin(h) * (t[0] - x) + math.cos(h) * (t[1] - y))
            for _ in range(75): w.step()
        else: side = approach(w, spots, *want, HIGH[NEED[move]]) if look else go(w, spots, *want)
        w.look_at(None)          # look=False is the first version: eyes level, the last steps from memory
        if side is not None and not (look and move == "kick"):
            for _ in range(60): w.step()                # let the sway of the walk die down
            t, (x, y, h) = thing(), w.pose(); w.gap = None if t is None else (math.cos(h) * (t[0] - x) + math.sin(h) * (t[1] - y), -math.sin(h) * (t[0] - x) + math.cos(h) * (t[1] - y))
            before = t                               # a bump on the way does not count as a kick
            if move == "kick": play(w, "ball_kick_left" if side > 0 else "ball_kick_right", .5)
            else: beak = play(w, "alpha_ground_pick", 2.8, True)
            for _ in range(75): w.step()
    elif move == "turn":
        turned = 0; last = start[2]
        for _ in range(400):
            w.step((0, 0, 1.8)); h = w.pose()[2]; turned += (h - last + math.pi) % (2 * math.pi) - math.pi; last = h
            if turned > math.radians(80): break
        for _ in range(25): w.step()
    elif move == "walk":
        for _ in range(250): w.ahead(w.speed, start[2])
    else:
        for _ in range(200): w.step()
    end, after = w.pose(), thing(); went = math.hypot(end[0] - start[0], end[1] - start[1])
    spun = abs(math.degrees((end[2] - start[2] + math.pi) % (2 * math.pi) - math.pi))
    out = dict(move=move, fell=w.fell, touched=w.touched, went=round(went, 3), spun=round(spun), found=bool(spots), side=side or 0)
    reach = getattr(w, "gap", None); reach = reach is not None and abs(reach[0]) < .16 and abs(reach[1]) < .12          # a ball already rolling away from a bump is not a kick
    if w.kind == "ball": out["rolled"] = round(float(np.hypot(*(after - before)[:2])), 3)
    if w.kind == "toy" and beak is not None:
        near = beak[beak[:, 2] < .045]; out["beak"] = round(float(np.hypot(*(near[:, :2] - near[:, 3:5]).T).min()), 3) if len(near) else 9.          # beak and toy at the same moment: the beak often nudges it
    good = dict(ball=move == "kick" and reach and out.get("rolled", 0) >= .3, toy=move == "ground_pick" and out.get("beak", 9) <= .03,
                wall=move == "turn" and spun >= 60 and not w.touched, duck=move == "stand" and went < .1 and not w.touched, clear=move == "walk" and went >= .4)
    out["done"] = bool(good[w.kind] and not w.fell)
    return out
