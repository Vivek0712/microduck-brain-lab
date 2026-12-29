"""Record looks and turn them into numbers.   python lab/record.py [train|dev|test] [workers]     Writes data/<part>.npz"""
import io, os, sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import world as W

PARTS = dict(train=("train", 10_000, 300), dev=("train", 40_000, 60), test=("test", 50_000, 100))
STEPS = [round(k * W.FPS / 2) for k in range(1, 9)]            # eight looks, half a second apart


def look(job):
    kind, seed, split = job; w = W.World(kind, seed, split); f = w.first_look(); w.close()
    # A plain rule: what does Pollen's detector see, and how big would it be on the floor?
    from detect import Detector
    global D
    D = globals().get("D") or Detector(); hits = [b for b in (D(x) for x in f[3::6]) if b]
    size = [b[3] * (W.SIZE / max(8., b[2] - 95)) for b in hits]
    return f, w.fell, len(hits) / len(f[3::6]), float(np.median(size)) if size else 0.


def main(part, workers):
    import torch, eyes
    from PIL import Image
    split, first, n = PARTS[part]; jobs = [(k, first + i, split) for k in W.KINDS for i in range(n)]
    E = eyes.Eyes(); half = lambda t: np.clip(np.linspace(t - W.LOOK * W.FPS, t, 17)[1:].round().astype(int) - 1, 0, 63)
    many, full, thumbs, extra = [], [], [], []; t0 = time.time()
    with ProcessPoolExecutor(workers, mp_context=mp.get_context("spawn")) as pool:
        for i, (f, fell, seen, size) in enumerate(pool.map(look, jobs, chunksize=2)):
            many.append(E.look(np.stack([f[half(t)] for t in STEPS])))
            if part != "train" or i % n < 40: full.append(E.look(f[None])[0])
            else: full.append(np.zeros(1024, np.float32))
            b = io.BytesIO(); Image.fromarray(f[-8]).save(b, "JPEG", quality=80); thumbs.append(b.getvalue()); extra.append((fell, seen, size))
            if i % 50 == 0: print(part, i, len(jobs), round(time.time() - t0), "s", flush=True)
    os.makedirs(W.HOME / "data", exist_ok=True)
    np.savez(W.HOME / f"data/{part}.npz", kind=np.array([W.KINDS.index(j[0]) for j in jobs]), seed=np.array([j[1] for j in jobs]), many=np.stack(many), full=np.stack(full), thumb=np.array(thumbs, object), extra=np.array(extra, float))
    print("DONE", part, round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6)
