#!/usr/bin/env python3
"""PLAN.md S3: our --preset published against the published DBM of PHerc0358, horizontal ribbons only.
  70_published_check.py OURS.dbm PUBLISHED.dbm Z0 Z1 OUT.json
The published run started at z 4500, so its ribbons sit at 4500 + 8k; ours starts at 9204 to land on the same ones."""
import dbm, json, pickle, sys
import numpy as np
ours, pub, z0, z1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
def read(path):
    d = dbm.open(path, "r"); r = {}
    for z in range(z0, z1):
        k = f"h:{z}".encode()
        if k in d: r[z] = pickle.loads(d[k])
    return r
a, b = read(ours), read(pub)
pts = lambda r: sum(len(t) for v in r.values() for t in v)
vox = lambda r: set().union(*[set(map(tuple, t.tolist())) for v in r.values() for t in v]) if r else set()
va, vb = vox(a), vox(b)
res = dict(keys_ours=len(a), keys_published=len(b), same_keys=sorted(a) == sorted(b), tracks_ours=sum(map(len, a.values())), tracks_published=sum(map(len, b.values())),
           points_ours=pts(a), points_published=pts(b), points_ratio=pts(a) / max(1, pts(b)), voxels_shared_of_published=len(va & vb) / max(1, len(vb)), voxels_shared_of_ours=len(va & vb) / max(1, len(va)))
print(json.dumps(res, indent=1)); json.dump(res, open(sys.argv[5], "w"), indent=1)
