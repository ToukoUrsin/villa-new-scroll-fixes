#!/usr/bin/env python3
"""Read every published *.extract.json on dl.ash2txt.org and list the slab settings of the published tracks."""
import json, re, sys, time, urllib.request
B = "https://dl.ash2txt.org/datasets/spiral_datasets/"
def get(u):
    time.sleep(0.2)
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
def links(u):
    try: return re.findall(r'href="([^"?/][^"]*)"', get(u))
    except Exception as e: return []
rows = []
for s in [l for l in links(B) if l.startswith("PHerc")]:
    subs = [l for l in links(B + s) if re.match(r"^\d{14}/$", l)] or [""]
    for v in subs:
        for f in links(B + s + v + "tracks/"):
            if f.endswith(".extract.json"):
                p = json.loads(get(B + s + v + "tracks/" + f))["parameters"]
                rows.append(dict(sample=s.strip("/"), volume=v.strip("/"), **p))
json.dump(rows, open(sys.argv[1], "w"), indent=1)
keys = ["downsample_factor", "z_chunk_depth_h", "z_chunk_stride_h", "yx_chunk_thickness_v", "yx_stride_v", "dust_threshold", "max_area_threshold", "path_mode"]
from collections import Counter
print(len(rows), "files;", Counter(tuple(r.get(k) for k in keys) for r in rows)); print(keys)
print([r["sample"] for r in rows])
