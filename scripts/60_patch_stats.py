#!/usr/bin/env python3
"""Count, area, union area and distance to the surface prediction for the patches of one run (PLAN.md K1 quality guard).
  60_patch_stats.py ZARR_URL OUT.json UM DIR [DIR...]      DIR holds *.tifxyz
union area: every 20-voxel cell counts once, so patches lying on top of each other are not counted twice.
near_surface: share of valid vertices with a surface voxel (> 0) within 3 voxels along each axis (7x7x7 box)."""
import glob, json, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, tifffile, zarr
from scipy.ndimage import maximum_filter
url, out, um = sys.argv[1], sys.argv[2], float(sys.argv[3]); C = 192
arr = zarr.open_array(url, mode="r", storage_options={"anon": True} if url.startswith("s3") else {}) if "://" in url else zarr.open_array(url, mode="r")
def load(d):
    x, y, z = (tifffile.imread(os.path.join(d, c + ".tif")).astype(np.float64) for c in "xyz")
    p = np.stack([z, y, x], -1); v = (z > 0) & np.isfinite(p).all(-1)
    a, b, c, e = p[:-1, :-1], p[:-1, 1:], p[1:, :-1], p[1:, 1:]
    q = v[:-1, :-1] & v[:-1, 1:] & v[1:, :-1] & v[1:, 1:]
    area = 0.5 * (np.linalg.norm(np.cross(b - a, c - a), axis=-1) + np.linalg.norm(np.cross(b - e, c - e), axis=-1)) * q * (um * 1e-4) ** 2
    return p[v], p[:-1, :-1][q], area[q]
def near(pts):
    k = (pts // C).astype(int); order = np.unique(k, axis=0, return_inverse=True)
    hit = np.zeros(len(pts), bool)
    def one(i):
        c = order[0][i] * C; sel = np.nonzero(order[1].reshape(-1) == i)[0]
        lo = np.maximum(c - 3, 0); b = arr[tuple(slice(l, h) for l, h in zip(lo, c + C + 3))] > 0
        if not b.any(): return
        b = maximum_filter(b, 7); q = np.minimum(np.rint(pts[sel]).astype(int) - lo, np.array(b.shape) - 1); hit[sel] = b[q[:, 0], q[:, 1], q[:, 2]]
    with ThreadPoolExecutor(12) as ex: list(ex.map(one, range(len(order[0]))))
    return float(hit.mean())
res = {}
for d in sys.argv[4:]:
    items = [load(p) for p in sorted(glob.glob(d + "/*.tifxyz"))]
    areas = np.array([i[2].sum() for i in items])
    r = dict(patches=len(items), patches_ge_1cm2=int((areas >= 1).sum()), total_cm2=float(areas.sum()), median_cm2=float(np.median(areas)) if len(items) else 0, max_cm2=float(areas.max()) if len(items) else 0)
    if items:
        cells = np.concatenate([np.unique((i[1] // 20).astype(np.int64), axis=0) for i in items if len(i[1])])
        u, n = np.unique(cells, axis=0, return_counts=True)
        r["union_cm2"] = float(areas.sum() * len(u) / len(cells))
        pts = np.concatenate([i[0] for i in items]); r["vertices"] = len(pts)
        r["near_surface"] = near(pts[np.random.default_rng(0).choice(len(pts), min(len(pts), 200000), replace=False)])
    res[d] = r; print(d, json.dumps(r), flush=True)
json.dump(res, open(out, "w"), indent=1)
