#!/bin/bash
# Inside the clean container: every band of PLAN.md S1 and S2. main = unpatched checkout, patch = patched checkout.
K() { echo "$1/representations/predictions/surfaces/$2-surface-20260413222639-surface-m7-L0-th0.2.zarr/0"; }
S3=s3://vesuvius-challenge-open-data; HT=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com
O=/w/out; mkdir -p $O
echo "aws variables in the environment: $(env | grep -ci aws); ~/.aws: $(ls -d ~/.aws 2>/dev/null || echo none)" | tee $O/keys.txt
K1545=$(K PHerc1545 20250821151648); K1203=$(K PHerc1203 20250820131727); K1218=$(K PHerc1218 20250521120456)
R="bash /w/s/30_tracks.sh"
$R /w/villa PHerc1545 $S3/$K1545 8800 10000 $O/1545_main_s3                                  # A1/K3: does main open the public address?
$R /w/villa PHerc1545 $HT/$K1545 8800 10000 $O/1545_main_https                               # main with the https work-around: the default layout
$R /w/patch PHerc1545 $S3/$K1545 8800 10000 $O/1545_patch_default
$R /w/patch PHerc1545 $S3/$K1545 8800 10000 $O/1545_patch_published --preset published
$R /w/patch PHerc1203 $S3/$K1203 8880 10080 $O/1203_patch_default
$R /w/patch PHerc1203 $S3/$K1203 8880 10080 $O/1203_patch_published --preset published
$R /w/patch PHerc1218 $S3/$K1218 11024 12224 $O/1218_patch_default
$R /w/patch PHerc1218 $S3/$K1218 11024 12224 $O/1218_patch_published --preset published
echo ALL_TRACKS_DONE
