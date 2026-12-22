#!/usr/bin/env python3
"""The figure of the README: the tutorial's patch command on default and published tracks.
  80_figure.py OUTDIR FIGURE.png      OUTDIR holds 1545_patch_{default,published}/patches_T and inside.json"""
import glob, json, os, sys
import numpy as np, tifffile, zarr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
O, out = sys.argv[1], sys.argv[2]
Z = 9400; L = 2; F = 2 ** L; HALF = 60
ct = zarr.open_array(f"s3://vesuvius-challenge-open-data/PHerc1545/volumes/20250821151648-9.362um-1.2m-113keV-masked.zarr/{L}", mode="r", storage_options={"anon": True})[Z // F]
INK, INK2, GRID, C = "#191919", "#666666", "#dddddd", {"default": "#257de0", "published": "#f47230"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
inside = json.load(open(f"{O}/inside.json"))
yy, xx = np.nonzero(ct > 0); x0, x1, y0, y1 = xx.min() - 8, xx.max() + 8, yy.min() - 8, yy.max() + 8
W, H = 15.5, 5.9; w = 0.355; h = w * W * (y1 - y0) / (x1 - x0) / H
fig = plt.figure(figsize=(W, H), facecolor="white")
for i, (name, title) in enumerate((("default", "Patches grown from default tracks"), ("published", "Patches grown from --preset published tracks"))):
    ax = fig.add_axes([0.012 + i * (w + 0.012), 0.115, w, h]); ax.imshow(ct, cmap="gray", vmin=0, vmax=np.percentile(ct[ct > 0], 99.5) * 1.25, interpolation="bilinear")
    n = 0
    for d in sorted(glob.glob(f"{O}/1545_patch_{name}/patches_T/*.tifxyz")):
        x, y, z = (tifffile.imread(os.path.join(d, c + ".tif")) for c in "xyz"); v = (z > 0) & (np.abs(z - Z) <= HALF); n += bool(v.any())
        ax.scatter(x[v] / F, y[v] / F, s=2.2, c=C[name], linewidths=0)
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.axis("off"); ax.set_title(title, loc="left", fontsize=12, color=INK)
    print(name, "patches crossing the drawn heights:", n)
ax = fig.add_axes([0.805, 0.215, 0.175, h - 0.1]); S = ["1545", "1203", "1218"]; b = 0.3
for j, s in enumerate(S):
    for k, name in enumerate(("default", "published")):
        a = inside[f"{s} {name} T"]["inside_area_once_cm2"]; y = j + (k - 0.5) * (b + 0.04)
        ax.barh(y, a, height=b, color=C[name], label={"default": "default", "published": "published"}[name] if j == 0 else None); ax.text(a + 2, y, f"{a:.0f}", va="center", color=INK)
ax.set_yticks(range(3), ["PHerc" + s for s in S]); ax.invert_yaxis(); ax.set_xlim(0, 125); ax.set_xticks([0, 50, 100]); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0); ax.set_title("Surface covered, cm²", loc="left", fontsize=12, color=INK)
ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.09), frameon=False, ncol=2, fontsize=10.5, handlelength=1, handleheight=1)
fig.text(0.012, 0.935, "Same prediction, same tutorial command, 1,000 patches kept: denser tracks let them grow", fontsize=15, weight="bold", color=INK)
fig.text(0.012, 0.03, f"Left: PHerc1545, CT slice z {Z}, with the parts of the patches within {HALF} voxels of it. Right: 1,200-slice bands; overlaps counted once; patches within 0.9 mm of the edge of the masked scan left out.\nUnchecked patches: some cross between layers. CT: Vesuvius Challenge open data, CC BY-NC 4.0.", fontsize=9.5, color=INK2, va="center")
fig.savefig(out, dpi=130)
