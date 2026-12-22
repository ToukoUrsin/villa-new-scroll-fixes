# Test log, 22.12.2026
villa main adbc99aab. One AWS g6e.4xlarge (L40S, 16 vCPU). Two Ubuntu 24.04 containers with no AWS keys, set up with `scripts/10_clean_env.sh`. PLAN.md was written first. Raw output: `results/`.

## Against the targets
| Target (PLAN.md) | Result | |
|---|---|---|
| A1 tutorial commands run as printed on PHerc1545, no AWS keys | main stops at the first command (NoCredentialsError). Patched: extract 116 s, crossings 9 s, patches 647 s, all exit 0 (`final.log`) | met |
| A2 at least 25 patches of 1 cm² from 128 seeds, 0 with the default | 22 with the preset, 1 with the default | **missed** |
| A3 a 19.7 cm² segment in at most 40 s, Pearson at least 0.9999 | 20.0 s and 0.999995 with main's own `--no-compile`. Our patch does not change this: #2630 already does | met by an existing option, change dropped |
| A4 new tests fail on main and pass with the patch | 10 new cases: 8 fail on main; the other 2 check that private buckets still use keys, which main also does. Patched: 71 passed in the three track test files | met |

K1 in PLAN.md said to drop the preset claim below 25 patches. So we do not claim 25. We kept the option because it copies the published settings, and report the counts as measured.

**The old comparison was uneven.** Our note of 13.12 said "0 of 128 against 31". The 31 patches came from 256 seeds (all 31 seed numbers match that setting), the 0 from 128. The numbers here use 128 seeds and the same rule for both.

## Tracks and patches (S1, S2)
| Scroll, z | layout | tracks | patches from 128 seeds (tool's own area, at least 1 cm²) | of these at least 1 cm² at the true voxel size | more than 100 voxels inside the scan edge | tutorial command: area counted once, inside the edge |
|---|---|---|---|---|---|---|
| PHerc1545 8800-10000 | default | 220,144 | 1 | 1 | 0 | 17.4 cm² |
| | published | 1,015,710 | 22 | 20 | 8 | 87.6 |
| PHerc1203 8880-10080 | default | 249,670 | 0 | 0 | 0 | 26.6 |
| | published | 1,329,983 | 23 | 22 | 19 | 100.5 |
| PHerc1218 11024-12224 | default | 215,032 | 0 | 0 | 0 | 19.0 |
| | published | 991,513 | 12 | 8 | 12 | 89.2 |

- main (over https) and the patch without the preset give the same tracks and patch counts on PHerc1545.
- Quality guard of K1, share of patch vertices within 3 voxels of the surface prediction: 0.994 to 0.996 with the preset, 0.998 to 0.999 with the default. The guard allowed 5 points. It is a weak check, because the tracks come from the same prediction.
- Added after seeing the first figure, not in the plan: the count inside the scan edge (`scripts/61_inside.py`), because some PHerc1545 patches lie on the thin line around the scroll.
- Also added: our own layer-jump check against the CT. A clean piece of at least 1 cm² remains in 16 of 22 (PHerc1545), 15 of 23 (PHerc1203) and 4 of 12 (PHerc1218) patches. Its code is not in this repository; its output is in `results/layer_check_*.log`.
- The bands start on a multiple of 16, up to 8 slices from the exact middle of the volume.

## Is the preset the published layout? (S3)
- 28 of 28 `*.extract.json` files: downsample 2, depth 2, stride 8, thickness 4, stride 16.
- PHerc0358, z 9204-9604 (moved by 4 slices to land on the published slabs): same 50 slabs, 1.204 times the points. **Outside our 5 % limit.**
- After the fact: with the skeletonizer threshold from before PR #2384 the ratio is 1.0001, and 98.0 % of the voxels are shared both ways (`scripts/71_old_dust.py`).

## Ink timing on main (S4, S5, S6), whole command, reader-v3, 708 patches
| batch, workers | empty compile cache | warm cache | `--no-compile` |
|---|---|---|---|
| 16, 8 | 176.6 s | 39.1, 38.9 s | 20.2, 20.0, 20.0 s |
| 1, 4 (defaults) | 38.0 s | 21.8 s | 22.9 s |

At the default batch size a warm cache is as fast as no compiling. Model alone, per batch of 16: 0.095 s eager, 0.063 s compiled, 21 s for the first compile. The planned runs with a patched default were not made, because the change was dropped.

## Tutorial page (S7)
- Links: main 26, one of them 404. Patched 27, none (`links_main.txt`, `links_patch.txt`).
- Winding tools: not in the folder main's tutorial names. In the corrected folder both start and know all 10 printed options (`scripts/92_winding_help.sh`).
- The dependency script needs the argument `minimal-build`. The tutorial did not say so; now it does.

## Independent repeat, 22.12.2026
Separate code and other scrolls (`scripts/check/`, `results/check/`). Plan and fail rules were written first (`scripts/check/PLAN.md`). 4 cores, 12 GB, no graphics card, no AWS keys, Debian 13, `uv sync --extra cpu`. 600 slices and a window of 1,920 x 1,920 voxels from a local copy. PHerc0139 was chosen for its published wraps; PHerc0814 and PHerc0268 by a random draw.

| Scroll | layout, patches asked for | kept | seconds to grow | share of predicted surface within 3 voxels of a patch | area of jumping patches |
|---|---|---|---|---|---|
| PHerc0139 | default, 400 | 413 | 100 | 13.0 % | 17 % |
| | default, 1,000 | 1,026 | 261 | 21.6 % | 21 % |
| | default, 1,600 | 1,639 | 409 | 25.9 % | 20 % |
| | published, 400 | 400 | 357 | 36.9 % | 33 % |
| | published, 1,000 | 1,000 | 893 | 49.0 % | 32 % |
| PHerc0814 | default, 400 | 412 | 194 | 3.1 % | |
| | default, 1,000 and 1,600 | 1,002, out of seeds | 479, 453 | 4.6 % | |
| | published, 400 | 400 | 211 | 14.4 % | |
| | published, 1,000 | 1,000 | 523 | 20.7 % | |
| PHerc0268 | default, all three | 1, out of seeds | 14 | 0.0 % | |
| | published, both | 107, out of seeds | 236 | 0.2 % | |

- A patch jumps when at least 10 % of its points near a published wrap (within 4 voxels, at least 50 points) lie on another turn than the rest. Wraps with known faults (w041, w042, w045 to w047) were left out. The preset hit the rule set for this (above 25 %, and more than 1.5 times the default), so the texts now say it next to the gain.
- Added after seeing this: coverage by patches that stay on one turn. 400 patches: 5.1 and 12.8 %. 1,000: 8.6 and 21.0 %. For about the same time (default 1,600, preset 400): 10.3 and 12.8 %.
- Tests on that machine: 82 passed and 1 skipped in four track test files with the patch; the same 8 cases fail on main. main stops with NoCredentialsError on PHerc0268.
- Straight from `s3://` on the CPU backend, 32 slices of PHerc0268 were not finished after 50 minutes. The tutorial and README now say to copy the array first. These two sentences were added to the patch after the tests; no code changed.
- "1,000 seeds" in earlier versions of these texts was wrong. The command stops at 1,000 kept patches. On PHerc1545, PHerc1203 and PHerc1218 it tried 2,283 to 3,767 seeds.
- The geometry of the 1,000-patch runs on PHerc1545, PHerc1203 and PHerc1218 was not kept, only the counts, so those areas cannot be recounted without a new run.
