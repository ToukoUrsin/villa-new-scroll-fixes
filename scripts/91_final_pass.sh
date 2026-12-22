#!/bin/bash
# In the second clean container: main and the patched tree, printed commands and tests.   91_final_pass.sh
PY=.venv/bin/python; env | grep -ci '^aws' ; ls -d ~/.aws 2>&1
cd /w/villa && git config --global --add safe.directory '*'; git checkout -q -- .; echo "== main $(git rev-parse --short HEAD)"
python3 /w/s/90_as_printed.py /w/villa /w/ds_main
cp /w/patch.diff /tmp/p.diff; git apply /tmp/p.diff; echo "== patched, diff $(sha256sum < /tmp/p.diff | cut -c1-12)"
python3 /w/s/90_as_printed.py /w/villa /w/ds_patch
cd spiral-fitting; echo "== tests, patched"; $PY -m pytest -q tests/test_extract_surface_tracks.py tests/test_grow_track_store.py tests/test_track_crossing_cache.py 2>&1 | tail -4
git show HEAD:spiral-fitting/extract_surface_tracks.py > /tmp/main.py; cp extract_surface_tracks.py /tmp/patched.py; cp /tmp/main.py extract_surface_tracks.py
echo "== new tests on main's script"; $PY -m pytest -q tests/test_extract_surface_tracks.py 2>&1 | grep -E "^FAILED|passed|failed"; cp /tmp/patched.py extract_surface_tracks.py
echo FINAL_DONE
