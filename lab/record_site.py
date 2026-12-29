"""Record what the public page plays, because the models are too big to run there.   python lab/record_site.py rooms|scenes
The first rooms of their own series, good or bad: nothing is picked by hand."""
import base64, io, json, sys
import numpy as np
import choose, play, roam, world as W

OUT, short = W.HOME / "site/data", lambda o: json.dumps(o, separators=(",", ":"))


def small(img, n=176, q=62):
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(img).resize((n, n), 1).save(b, "WEBP", quality=q); return base64.b64encode(b.getvalue()).decode()


def rooms(n=3, first=95_000):
    c = choose.Chooser(); one = c.see
    for i in range(n):
        w = roam.Room(first + i); w.record = True; r = roam.roam(w, lambda f: c(f, "tribe", "sparrow"), 90); keep, last = [], -1.
        for t, img in w.seen:
            if t - last >= .24: keep.append([round(t, 2), small(img)]); last = t
        steps = [{k: s[k] for k in ("t", "decided", "end", "at", "move", "worked", "bars")} | dict(cortex=s["cortex"][-1]) for s in r["steps"]]
        d = dict(seed=first + i, half=roam.HALF, cell=roam.CELL, many=roam.MANY, floor=w.floor, items=w.items, rate=W.q.HZ / 4, film=w.trail, camera=keep, steps=steps, total={k: r[k] for k in ("seconds", "cells", "bumps", "fell", "kicks", "picks")}); w.close()
        s = short(d); (OUT / f"room-{i + 1}.json").write_text(s); print(i, d["total"], [(x["move"], x["worked"]) for x in steps], len(s) // 1024, "KB", flush=True)


def scenes(n=6, first=95_100):
    c = choose.Chooser(); (OUT / "runs").mkdir(exist_ok=True); play.jpeg = lambda img, size=0: small(img, 224, 66)
    for kind in W.KINDS:
        for i in range(n):
            r = play.episode(kind, first + i, "test", lambda f: c(f, "tribe", "sparrow"), True); r["film"] = [[round(v, 3) for v in f] for f in r["film"]]; r["camera"] = r["camera"][::2]; s = short(r); (OUT / f"runs/{kind}-{i + 1}.json").write_text(s); print(kind, i, r["choice"]["move"], r["right"], r["outcome"]["done"], len(s) // 1024, "KB", flush=True)


if __name__ == "__main__": dict(rooms=rooms, scenes=scenes)[sys.argv[1]]()
