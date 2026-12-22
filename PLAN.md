# new-scroll-fixes: plan and kill numbers (written 22.12.2026, before any new run or patch)
villa main under test: adbc99aab32a9b3c960b4da54c25d2ccc8247433 (21.12.2026, still the newest commit when this was written).

## Acceptance (from the order)
A1. On a clean Ubuntu 24.04 container with no AWS keys, the spiral tutorial's track, crossing and patch commands run as printed
    (placeholders filled in for PHerc1545), with the s3:// address the tutorial itself names.
A2. The published preset gives at least 25 patches from 128 seeds, the default spacing 0 (same seed rule, same size limits as our run of 13.12).
A3. One 19.7 cm2 segment finishes in at most 40 s with Pearson at least 0.9999 against the compiled output.
A4. New tests fail on main and pass with the patch; the existing tests of the touched files still pass.

## Samples, fixed now
S1 PHerc1545, m7 surface prediction 20260413222639 th0.2, level 0, z 8800-10000 (the band of 13.12).
   Protocol P (primary): 128 seeds by the old pick_seeds.py (min arclength 150 for both settings), grow_track_graph.py --min-size 1 --max-size 30.
   Protocol T (tutorial): --random-count 1000 --workers 16 exactly as printed, no size options. Count patches and total area.
S2 Two scrolls never used for this before: PHerc1203 and PHerc1218 (the other two without public tracks), the 1200-slice band centred on the
   middle of the volume. Protocols P and T. Reported whatever comes out.
S3 Is the preset really the published one? PHerc0358, 400 slices z 9200-9600: our preset against the published DBM, horizontal keys h:* in that band.
   Pass: the same set of h keys and total track points within 5 %.
S4 Ink: PHerc0846B segment of 13.12 (19.69 cm2, 708 patches, public repo brkzak/Pherc0846B_submission) with reader-v3 on one L40S, batch 16, 8 workers.
   main default, patched default, patched --compile; each once with an empty compile cache and then twice more with the cache warm. Wall time of the whole
   command, as a user sees it. Report the warm compiled times too: if a warm compile is as fast as eager, say so.
S5 Ink at the tutorial's own setting (batch size 1, 4 workers) on the same segment, main against patch.
S6 Where does compiling pay? Same model, steady state seconds per batch, eager and compiled; the threshold for auto must come from this measurement.
S7 Docs: every GitHub link on the spiral tutorial page, HTTP status before and after; every script and flag printed on the page against --help or the parser.

## Kill numbers
K1 preset: if the preset gives fewer than 25 patches on S1 (P), or the default gives at least 80 % of the preset's count or area, the preset claim is dropped.
   If S2 shows no gain on both scrolls, the claim is limited to PHerc1545 and the text says so.
   Quality guard: share of patch vertices within 3 voxels of a surface voxel; if the preset's share is more than 5 points below the default's, report the gain as not proven.
K2 compile: if the patched default takes over 40 s, or Pearson is below 0.9999, the change is dropped. If compiled runs with a warm cache beat eager on this segment
   by more than 10 %, auto is only defended for first runs, and the text says so.
K3 s3: if main opens the public address without keys, the change is dropped.
K4 all: if an open or merged PR already covers a point on the day of packing, that point is dropped and the PR is credited.
