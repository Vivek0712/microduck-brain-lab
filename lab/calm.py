"""TRIBE's usual level at every cortex point, over the development rooms.   python lab/calm.py"""
import numpy as np, score, eyes, world as W
b, d = eyes.Brain(score.DEVICE), score.load("dev")["many"][:, -1]
a = np.concatenate([b.think(np.repeat(d[i:i + 20, None], 8, 1), True)[1] for i in range(0, len(d), 20)]); np.savez(W.HOME / "models/calm.npz", mid=a.mean(0), spread=a.std(0) + 1e-6); print(a.shape, a.std(0).mean())
