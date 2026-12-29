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
            w.aim = (at, side); return side or 0
        w.ahead(.3, want)
        if w.fell: return None
    return None


def play(w, name, seconds, phase=False):
    net = W.q.Network(W.POLICIES / f"{name}.onnx"); low = []
    s, n = w.duck.model.site("mouth_tip").id, int(seconds * 50)
    for i in range(n):
        a = math.tau * i / n; w.step((math.cos(a), math.sin(a), 0) if phase else (0, 0, 0), net, 1.); low.append(w.duck.data.site_xpos[s].copy())
    return np.array(low)


def act(w, move, spots=None):
    """Run the move. Returns what happened, judged by the simulator after the fact."""
    start, spots, beak, side = w.pose(), [] if spots is None else spots, None, None
    thing = lambda: w.duck.data.geom_xpos[w.thing].copy() if w.thing is not None else None
    before = thing()
    if move in NEED:
        side = go(w, spots, .09 if move == "kick" else .078, None if move == "kick" else 0.)
        if side is not None:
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
    if w.kind == "ball": out["rolled"] = round(float(np.hypot(*(after - before)[:2])), 3)
    if w.kind == "toy" and beak is not None:
        near = beak[beak[:, 2] < .045]; out["beak"] = round(float(np.hypot(*(near[:, :2] - after[:2]).T).min()), 3) if len(near) else 9.
    good = dict(ball=move == "kick" and out.get("rolled", 0) >= .3, toy=move == "ground_pick" and out.get("beak", 9) <= .03,
                wall=move == "turn" and spun >= 60 and not w.touched, duck=move == "stand" and went < .1 and not w.touched, clear=move == "walk" and went >= .4)
    out["done"] = bool(good[w.kind] and not w.fell)
    return out
