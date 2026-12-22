#!/usr/bin/env python3
"""Pearson and largest difference between ink maps, inside the mask.  42_ink_compare.py REF.tif MASK.tif OUT.json MAP.tif..."""
import json, os, sys, numpy as np, tifffile
r = tifffile.imread(sys.argv[1]).astype(np.float64); m = tifffile.imread(sys.argv[2]) > 0; o = {}
for f in sys.argv[4:]:
    a = tifffile.imread(f).astype(np.float64); d = np.abs(a - r)[m]
    o[os.path.basename(f)] = dict(pearson=float(np.corrcoef(a[m], r[m])[0, 1]), max_abs=float(d.max()), identical=float((d == 0).mean()), pixels=int(m.sum()))
print(json.dumps(o, indent=1)); json.dump(o, open(sys.argv[3], "w"), indent=1)
