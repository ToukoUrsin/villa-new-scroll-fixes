#!/bin/bash
mkdir -p out; bash setup.sh readme || { echo SETUP_FAILED; exit 9; }; J=$PWD; PY=~/villa/spiral-fitting/.venv/bin/python
exec > >(tee $J/out/readme_run.log) 2>&1
cd ~/villa/spiral-fitting
echo "== tests, patched"; $PY -m pytest -q tests/test_extract_surface_tracks.py tests/test_grow_track_store.py tests/test_grow_track_coarse_mask.py tests/test_track_crossing_cache.py 2>&1 | tail -4
echo "== new tests on main's script"; cp tests/test_extract_surface_tracks.py ~/main/spiral-fitting/tests/; (cd ~/main/spiral-fitting; $PY -m pytest -q tests/test_extract_surface_tracks.py 2>&1 | grep -E "^FAILED|passed|failed" | cut -c1-200)
P=s3://vesuvius-challenge-open-data/PHerc0268/representations/predictions/surfaces/20251110183117-surface-20260413222639-surface-m7-L0-th0.2.zarr/0
echo "== main on s3://"; (cd ~/main/spiral-fitting; $PY extract_surface_tracks.py --predictions $P --out ~/m/t.dbm --z-min 9024 --z-max 9056 2>&1 | tail -2)
echo "== patched on s3://"; t=$(date +%s)
timeout 3000 $PY extract_surface_tracks.py --predictions $P --out ~/d/t.dbm --z-min 9024 --z-max 9056 --preset published 2>&1 | tr '\r' '\n' | tail -3; echo "exit ${PIPESTATUS[0]} s $(( $(date +%s)-t ))"
cat ~/d/t.dbm.slab_layout.json; echo
$PY build_track_crossings.py ~/d/t.dbm 2>&1 | tr '\r' '\n' | tail -1; echo "exit ${PIPESTATUS[0]}"
$PY grow_track_graph.py ~/d/t.dbm.vctracks ~/d/t.dbm.crossings.npz ~/d/gp --random-count 20 --workers 8 2>&1 | tail -2; echo "exit ${PIPESTATUS[0]}"
echo "== resume with another layout"; $PY extract_surface_tracks.py --predictions $P --out ~/d/t.dbm --z-min 9024 --z-max 9056 2>&1 | tail -1
echo README_DONE
