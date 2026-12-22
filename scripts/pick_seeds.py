#!/usr/bin/env python3
"""Stage 1a: pick spread-out seed tracks for grow_track_graph.py inside one z band.

Long tracks whose z-extent lies in [z0, z1) are binned by (angle, radius) around the band's track centroid and the
longest track per bin is taken, so seeds cover many windings and directions instead of clustering.
  pick_seeds.py TRACKS.vctracks Z0 Z1 N [--seed S] > seeds.txt
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("tracks", type=Path); ap.add_argument("z0", type=int); ap.add_argument("z1", type=int)
ap.add_argument("n", type=int); ap.add_argument("--seed", type=int, default=0); ap.add_argument("--min-arclength", type=float, default=150)
ap.add_argument("--exclude", default=None, help="run dir(s), comma-separated: skip tracks whose midpoint lies on an existing patch (40-vx cells)")
a = ap.parse_args()
meta = json.loads((a.tracks / "metadata.json").read_text()); T = meta["track_count"]; P = meta["point_count"]
zb = np.memmap(a.tracks / "z_bounds.i32", dtype="<i4", mode="r", shape=(T, 2))
al = np.memmap(a.tracks / "arclengths.f64", dtype="<f8", mode="r", shape=(T,))
off = np.memmap(a.tracks / "offsets.i64", dtype="<i8", mode="r", shape=(T + 1,))
xyz = np.memmap(a.tracks / "coordinates.i32", dtype="<i4", mode="r", shape=(P, 3))
cand = np.nonzero((zb[:, 0] >= a.z0) & (zb[:, 1] < a.z1) & (al[:] >= a.min_arclength))[0]
if cand.size == 0: sys.exit("no candidate tracks in band")
# centroid of each candidate: midpoint vertex (cheap)
mid = xyz[(off[cand] + off[cand + 1]) // 2].astype(np.float64)   # ZYX
if a.exclude:
    import glob, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")); import tifxyz
    cells = set()
    for root in a.exclude.split(","):
        for d in glob.glob(os.path.join(root, "patches", "*")) + glob.glob(os.path.join(root, "patches_dup", "*")):
            try: xyz, v, _ = tifxyz.read(d)
            except Exception: continue
            cells |= set(map(tuple, np.unique(np.floor(xyz[v][:, ::-1] / 40).astype(np.int64), axis=0).tolist()))  # ZYX cells
    keep = np.array([tuple(c) not in cells for c in np.floor(mid / 40).astype(np.int64).tolist()])
    print(json.dumps({"excluded_tracks": int((~keep).sum()), "cells": len(cells)}), file=sys.stderr)
    cand, mid = cand[keep], mid[keep]
cy, cx = np.median(mid[:, 1]), np.median(mid[:, 2])
ang = np.arctan2(mid[:, 1] - cy, mid[:, 2] - cx); rad = np.hypot(mid[:, 1] - cy, mid[:, 2] - cx)
na = max(4, int(np.sqrt(a.n * 2))); nr = max(2, a.n // na + 1)
ab = ((ang + np.pi) / (2 * np.pi) * na).astype(int) % na
rb = np.minimum((rad / (rad.max() + 1e-6) * nr).astype(int), nr - 1)
zbn = ((mid[:, 0] - a.z0) / max(1, a.z1 - a.z0) * 2).astype(int).clip(0, 1)
key = (ab * nr + rb) * 2 + zbn
best = {}
for i in np.argsort(-al[cand]):
    k = int(key[i]); best.setdefault(k, int(cand[i]))
rows = list(best.values())
rng = np.random.default_rng(a.seed); rng.shuffle(rows)
print(json.dumps({"band": [a.z0, a.z1], "candidates": int(cand.size), "bins": len(best), "centre_yx": [cy, cx]}), file=sys.stderr)
print("\n".join(map(str, rows[: a.n])))
