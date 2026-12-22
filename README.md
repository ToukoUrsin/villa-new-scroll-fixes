# New-scroll fixes for villa: tracks that patches can grow from

Three small fixes to [ScrollPrize/villa](https://github.com/ScrollPrize/villa), as one patch. With them, the track and patch commands of the [spiral tutorial](https://scrollprize.org/tutorial_spiral) run as printed on a machine with an NVIDIA card and no AWS keys. With the published track spacing, the same patch command covers 2.3 to 5 times as much surface on five of the six scrolls we tried. On the sixth it hardly helps. More of the new patches also jump to a neighbouring layer (see Limits).

![Patches on a CT slice of PHerc1545 with default and with published track spacing, and the surface covered on three scrolls](docs/figure.png)

## What was wrong, and what the patch does

| On villa main (adbc99aab, 21.12.2026) | With the patch |
|---|---|
| `extract_surface_tracks.py` stops with `NoCredentialsError` on the public `s3://` address the tutorial names, unless you have AWS keys | The open-data bucket is read without keys. Other buckets work as before |
| The script cuts tracks more sparsely than the published ones, and the spacing can only be changed by editing the file. The tutorial does not say so | `--preset published` gives the spacing of the published tracks. `--z-depth`, `--z-stride`, `--yx-thickness` and `--yx-stride` set the values one by one. A half-finished track file refuses to resume with another spacing |
| The tutorial sends you to a folder that no longer holds the winding tools, links to a page that returns 404, and names a training script that is gone | Correct folder and links; all 27 web links on the page work |

The defaults do not change.

## The gain
Surface covered by the tutorial's own command (`grow_track_graph.py ... --random-count 1000 --workers 16`) on 1,200 slices, in cm². The command stops at 1,000 patches it keeps; it tried 2,283 to 3,767 seeds for that. Overlaps count once, and patches within 0.9 mm of the edge of the masked scan are left out.

| Scroll | default | `--preset published` |
|---|---|---|
| PHerc1545 | 17 | 88 |
| PHerc1203 | 27 | 100 |
| PHerc1218 | 19 | 89 |

Patches of at least 1 cm² from 128 long seed tracks: 1, 0 and 0 with the default, 22, 23 and 12 with the preset.

The price: extraction took about as long on one L40S (most of it is download), growing 1,000 patches took 5 to 6.5 minutes instead of 1.3 to 3.5, and there are about five times as many tracks to store.

**Repeated on three other scrolls** with separate code, on a 4-core machine without a graphics card: 600 slices, a window of 1,920 x 1,920 voxels. The number is the share of the predicted surface that lies within 3 voxels of a patch.

| Scroll | patches asked for | default | `--preset published` |
|---|---|---|---|
| PHerc0139 | 400 | 13.0 % | 36.9 % |
| | 1,000 | 21.6 % | 49.0 % |
| PHerc0814 | 400 | 3.1 % | 14.4 % |
| | 1,000 | 4.6 % | 20.7 % |
| PHerc0268 | 1,000 | 1 patch | 107 patches, 0.2 % |

Patches from the preset can take up to four times as long to grow, so we also gave the default more time. On PHerc0139, 1,600 default patches (409 s) reach 25.9 %, and 400 preset patches (357 s) reach 36.9 %: 1.4 times as much for about the same time. On PHerc0814 the default ran out of seeds at 1,002 patches and 4.6 %. In the middle of PHerc0268 neither setting is of use.

## Use it
```bash
git clone https://github.com/ScrollPrize/villa.git && cd villa
git checkout adbc99aab32a9b3c960b4da54c25d2ccc8247433
git apply /path/to/this/repo/patches/new-scroll-fixes.patch
sudo bash volume-cartographer/scripts/install_build_deps.sh minimal-build   # Ubuntu 24.04
cd spiral-fitting && uv sync        # with 12 GB of memory or less, first: export UV_CONCURRENT_BUILDS=1 CMAKE_BUILD_PARALLEL_LEVEL=2

.venv/bin/python extract_surface_tracks.py \
    --predictions s3://vesuvius-challenge-open-data/PHerc1545/representations/predictions/surfaces/20250821151648-surface-20260413222639-surface-m7-L0-th0.2.zarr/0 \
    --out ds/tracks/PHerc1545.dbm --z-min 8800 --z-max 10000 --preset published
.venv/bin/python build_track_crossings.py ds/tracks/PHerc1545.dbm
.venv/bin/python grow_track_graph.py ds/tracks/PHerc1545.dbm.vctracks ds/tracks/PHerc1545.dbm.crossings.npz ds/graph_patches \
    --random-count 1000 --workers 16
```
About 13 minutes on an L40S machine with 16 cores that was also doing other work, after the install.

**Without an NVIDIA card:** install with `uv sync --extra cpu` and copy the prediction to disk first. The CPU backend fetches the same chunks again for every slab: straight from `s3://`, 32 slices of PHerc0268 were not done after 50 minutes. From a local copy, the windows above took 1 to 8 minutes (with the import from #3068 added, so that `--slab-workers 4` runs).

## Limits
- **We missed our own target.** We wanted 25 patches from 128 seeds on PHerc1545 and got 22.
- **Not every patch is papyrus.** PHerc1545 has a thin line around it in the scan. 14 of the 22 large patches there lie within 0.9 mm of the edge of the scan, on or near that line. That is why the table above leaves the edge out.
- **More patches jump to another layer.** On PHerc0139 we compared the patches with 32 published wraps. Among patches with at least 50 points on one of them, by area, 33 % of the preset's patches had at least a tenth of their points on another layer, against 17 % with the default (400 patches; 32 % and 21 % with 1,000). Counting only patches that stay on one layer, the preset still covers 2.5 times as much for the same number of patches, but only 1.2 times as much for the same time. A stricter check of our own against the CT left a clean piece of at least 1 cm² in 16 of 22, 15 of 23 and 4 of 12 patches. Look at patches before you use them; the tutorial also says they are not human-checked.
- We did not run a spiral fit on the new tracks, so we do not claim a better fit.
- We checked that the winding tools start from the corrected folder and know every option the tutorial prints. We did not run winding inference.

## Is it really the published spacing?
All 28 `*.extract.json` files next to the published tracks hold the same settings, and the preset copies them. On 400 slices of PHerc0358 the preset gives the same slabs as the published file, with 20 % more track points. The extra comes from villa PR #2384, a later fix that keeps small pieces. With that one threshold set back, the point counts agree within 0.02 % and 98 % of the voxels are the same.

## Left out on purpose
- **Slow ink runs.** `ink_detection.inference.infer` compiles the model by default. [#2630](https://github.com/ScrollPrize/villa/pull/2630) by phippsrtyler already fixes this; a bot closed it on 20.12 at the 28-day limit, unmerged. Our timing supports it: one 19.7 cm² segment with reader-v3 on an L40S, batch 16, took 177 s on a first run, 39 s when the compile cache was warm and 20 s with `--no-compile` (Pearson 0.999995 between the maps). Until it is merged, pass `--no-compile` for single segments.
- **`--slab-workers` above 1** fails on main because of a missing import. [#3068](https://github.com/ScrollPrize/villa/pull/3068) by mydd7 fixes it.
- **Options in another repository.** [ShribyrLabs/vesuvius-reports](https://github.com/ShribyrLabs/vesuvius-reports) has had its own copy of the extractor with the same spacing options and an `--anon` switch since September. What is new here is that they are in villa, with the published values as a preset and a check on resuming.
- `--downsample-factor`, which the preset builds on, is NBrown140's [#2624](https://github.com/ScrollPrize/villa/pull/2624).

## Files
`patches/` the patch. `PLAN.md` targets and kill numbers, written before the first run. `TESTLOG.md` every result, also the missed ones. `results/` raw logs and numbers. `scripts/` what we ran; `scripts/check/` and `results/check/` the repeat on three other scrolls.

Built with AI agents (Claude). MIT licence. CT and predictions: Vesuvius Challenge open data (CC BY-NC 4.0), not copied here except for the slice in the figure.
