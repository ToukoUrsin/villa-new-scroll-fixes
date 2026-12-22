#!/bin/bash
# Inside the clean container, after 31: S3, patch statistics.
PY=/w/villa/spiral-fitting/.venv/bin/python; O=/w/out
K() { echo "$1/representations/predictions/surfaces/$2-surface-20260413222639-surface-m7-L0-th0.2.zarr/0"; }
S3=s3://vesuvius-challenge-open-data
mkdir -p $O/0358_pub /data/pub0358; cd /data/pub0358
F=PHerc0358_20250821151737_surface_m7_L0_th0.2.dbm
[ -s $F ] || curl -sS --retry 5 -O https://dl.ash2txt.org/datasets/spiral_datasets/PHerc0358/20250821151737/tracks/$F; ls -la
cd /w/patch/spiral-fitting
$PY extract_surface_tracks.py --predictions $S3/$(K PHerc0358 20250821151737) --out $O/0358_pub/t.dbm --z-min 9204 --z-max 9604 --preset published --no-packed-store > $O/0358_pub/extract.log 2>&1; echo extract0358 exit=$?
$PY /w/s/70_published_check.py $O/0358_pub/t.dbm /data/pub0358/$F 9204 9604 $O/0358_check.json
$PY /w/s/60_patch_stats.py $S3/$(K PHerc1545 20250821151648) $O/stats_1545.json 9.362 $O/1545_main_https/patches_{P,T} $O/1545_patch_default/patches_{P,T} $O/1545_patch_published/patches_{P,T}
$PY /w/s/60_patch_stats.py $S3/$(K PHerc1203 20250820131727) $O/stats_1203.json 9.362 $O/1203_patch_default/patches_{P,T} $O/1203_patch_published/patches_{P,T}
$PY /w/s/60_patch_stats.py $S3/$(K PHerc1218 20250521120456) $O/stats_1218.json 8.64 $O/1218_patch_default/patches_{P,T} $O/1218_patch_published/patches_{P,T}
echo AFTER_DONE
