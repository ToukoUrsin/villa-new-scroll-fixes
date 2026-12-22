#!/usr/bin/env python3
"""After the fact, not in PLAN.md: the first figure showed patches on the thin line around PHerc1545, which may be wrapping and not papyrus.
How many patches, and how much area counted once, lie more than 100 voxels (0.9 mm) inside the edge of the masked scan?
  61_inside.py OUTDIR OUT.json      a patch is 'inside' when the median distance of its vertices to the mask edge is above 100 voxels"""
import glob, json, os, sys
import numpy as np, tifffile, zarr
from scipy.ndimage import distance_transform_edt
O = sys.argv[1]; L = 4; F = 2 ** L; LIM = 100
V = {"1545": ("20250821151648-9.362um-1.2m-113keV", 9.362, 8800), "1203": ("20250820131727-9.362um-1.2m-113keV", 9.362, 8880), "1218": ("20250521120456-8.640um-1.2m-116keV", 8.64, 11024)}
res = {}
for s, (v, um, z0) in V.items():
    ct = zarr.open_array(f"s3://vesuvius-challenge-open-data/PHerc{s}/volumes/{v}-masked.zarr/{L}", mode="r", storage_options={"anon": True})
    a = z0 // F; m = ct[a:a + 1200 // F + 2] > 0; d = np.stack([distance_transform_edt(np.pad(x, 1))[1:-1, 1:-1] for x in m]) * F
    for lay in ("default", "published"):
        for p in ("P", "T"):
            dist, area, cells, own = [], [], [], []
            for i, q in enumerate(sorted(glob.glob(f"{O}/{s}_patch_{lay}/patches_{p}/*.tifxyz"))):
                x, y, z = (tifffile.imread(os.path.join(q, c + ".tif")).astype(np.float64) for c in "xyz"); ok = z > 0
                if not ok.any(): continue
                k = [np.clip((c[ok] / F).astype(int) - o, 0, n - 1) for c, o, n in zip((z, y, x), (a, 0, 0), d.shape)]
                dist.append(np.median(d[k[0], k[1], k[2]])); g = np.stack([z, y, x], -1); w = ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, :-1] & ok[1:, 1:]
                A, B, C, D = g[:-1, :-1], g[:-1, 1:], g[1:, :-1], g[1:, 1:]
                area.append(float((0.5 * (np.linalg.norm(np.cross(B - A, C - A), axis=-1) + np.linalg.norm(np.cross(B - D, C - D), axis=-1)) * w).sum() * (um * 1e-4) ** 2)); cells.append(np.unique((A[w] // 20).astype(int), axis=0))
            dist = np.array(dist); inn = dist > LIM; r = dict(patches=len(dist), inside=int(inn.sum()))
            if inn.any():
                c = np.concatenate([cells[i] for i in np.nonzero(inn)[0]]); r["inside_area_once_cm2"] = float(sum(area[i] for i in np.nonzero(inn)[0]) * len(np.unique(c, axis=0)) / len(c))
            else: r["inside_area_once_cm2"] = 0.0
            res[f"{s} {lay} {p}"] = r; print(s, lay, p, r, flush=True)
json.dump(res, open(sys.argv[2], "w"), indent=1)
