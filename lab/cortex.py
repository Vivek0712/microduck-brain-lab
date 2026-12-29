"""The 20,484 points of the average cortex (fsaverage5, FreeSurfer, through nilearn), packed for the page."""
import numpy as np, world as W
from nilearn import datasets, surface
f = datasets.fetch_surf_fsaverage("fsaverage5"); shapes, faces = [], []
for kind in ("pial", "infl"):
    parts = []
    for i, side in enumerate(("left", "right")):
        s = surface.load_surf_mesh(f[f"{kind}_{side}"]); a, t = np.array(s[0]), np.array(s[1])
        if kind == "infl": a[:, 0] += (-1, 1)[i] * 4 - (a[:, 0].max() if i == 0 else a[:, 0].min())      # side by side, not overlapping
        else: faces.append(t + 10242 * i)
        parts.append(a)
    v = np.concatenate(parts); v -= (v.max(0) + v.min(0)) / 2; shapes.append(v / np.abs(v).max())
sulc = np.concatenate([surface.load_surf_data(f[f"sulc_{s}"]) for s in ("left", "right")]); t = np.concatenate(faces)
out = W.HOME / "site/vendor/cortex.bin"; deep = np.clip(sulc / 1.1 * 127 + 128, 0, 255).astype(np.uint8)
out.write_bytes(b"".join((v * 32767).astype("<i2").tobytes() for v in shapes) + t.astype("<u2").tobytes() + deep.tobytes()); print([v.shape for v in shapes], t.shape, out.stat().st_size, np.percentile(sulc, [5, 50, 95]))
