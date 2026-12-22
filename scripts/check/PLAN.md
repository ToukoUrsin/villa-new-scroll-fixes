# Independent check of new-scroll-fixes: plan and fail rules (22.12.2026, written before any of my runs)
Under test: ready/villa-new-scroll-fixes.bundle (commit 312d2289) on villa adbc99aab. Compute: E2B, 8 vCPU / 8 GB, so the CPU backend (`uv sync --extra cpu`), which the builder did not run.

## Samples, fixed now
- PHerc0139 (20250728140407, m7 L0): the only 9 um scroll with a long stack of neighbouring published wraps, so patches can be checked against sheets that were not made from the same prediction.
- Two more by check/scripts/pick.py (seed 2212, the 22 other scrolls with an m7 L0 prediction that the builder did not touch): PHerc0814 (20250804134230) and PHerc0268 (20251110183117).
- To fit CPU: 600 slices, and a window of 10 x 10 chunks (1920 x 1920 voxels), everything outside it empty, in a local zarr copy. Same copy for both settings.
  0139: the chunk-aligned band and window with the most published mesh points. The others: middle of the volume, window centred on the occupied area.
- Seeds: about the builder's seeds per volume = 400; also 1,000 as printed. Equal-time control: default with 4 x the seeds (1,600), because the builder's preset runs took 1.7 to 4.1 x as long.

## Measures (my own code)
- M1 coverage: share of the surface-prediction voxels (every 16th slice, more than 100 voxels inside the scan edge) within 3 voxels of any patch. Overlaps cannot count twice.
- M2 the same at equal time.
- M3 PHerc0139 only: patch vertices within 4 voxels of a published wrap get that wrap's turn number, continuous over the seam. A patch 'jumps' when at least 10 % of its matched vertices (at least 50) lie on another turn than its main one. Compare the two settings by patch and by area.
- M4 commands: on a fresh machine without AWS keys, main must fail and the patch must open the s3:// address.
- M5 tests: 8 of 10 new cases fail on main, all pass with the patch.

## Fail rules
- F1: the patched tool or README steps fail on a fresh machine -> FAIL.
- F2: M1 ratio (preset / default, 400 seeds) below 2 on any scroll -> the gain is not general, FAIL. From 2 to 3 or above 6 -> "4 to 5 times" becomes the wider measured range.
- F3: default at 4 x the seeds reaches at least 80 % of the preset's coverage -> the gain is only compute; the text must say so and usefulness drops.
- F4: share of jumping area with the preset above 25 %, or more than 1.5 x the default's -> must stand next to the gain in form, README and PR.
- F5: an open or merged PR, issue or repository that already offers the preset or the anonymous read in this script -> drop or credit.
