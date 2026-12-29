"""One whole episode: look for 4 s, choose, move. Used by the playground and by the tests."""
import base64, io
import numpy as np
import act, world as W

_chooser = None


def jpeg(img, size=256):
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(img).resize((size, size)).save(b, "JPEG", quality=80); return base64.b64encode(b.getvalue()).decode()


def by_hand(kind):
    m = W.MOVES[kind]; return dict(move=m, bars=[(m, 1.)], near=[], why="This move was picked by hand. The brain is not connected yet, so this run only tests the moves.")


def episode(kind, seed, split="test", choose=None, record=False):
    w = W.World(kind, seed, split); w.record, spots = record, []
    thing = w.shape() if record else None
    frames = w.first_look(lambda w, i: act.find(w, spots, i))
    choice = choose(frames) if choose else by_hand(kind); move = choice["move"]
    outcome = act.act(w, "stand" if move == "unsure" else move, spots); w.close()
    out = dict(kind=kind, seed=int(seed), choice=choice, right=move == W.MOVES[kind], outcome=outcome)
    if record: out |= dict(thing=thing, film=w.film, rest=[round(float(v), 4) for v in w.duck.home], camera=[(round(t, 2), jpeg(i)) for t, i in w.seen])
    return out


def for_page(kind):
    global _chooser
    if _chooser is None and (W.HOME / "models/chooser.npz").exists():
        from choose import Chooser
        _chooser = Chooser()
    rng = np.random.default_rng(); kind = kind if kind in W.KINDS else W.KINDS[rng.integers(5)]
    return episode(kind, rng.integers(10 ** 6, 10 ** 7), "test", _chooser, True)
