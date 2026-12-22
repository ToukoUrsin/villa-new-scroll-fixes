#!/bin/bash
# Inside the clean container: tracks, crossings and graph patches for one band, one setting.
#   30_tracks.sh TREE SAMPLE URL Z0 Z1 OUT [extract options...]
# TREE = checkout whose extract_surface_tracks.py is used (its .venv runs everything). Protocol P and T of PLAN.md.
set -u
TREE=$1; S=$2; URL=$3; Z0=$4; Z1=$5; OUT=$6; shift 6
PY=/w/villa/spiral-fitting/.venv/bin/python; mkdir -p $OUT; cd $TREE/spiral-fitting
log() { echo "$*" | tee -a $OUT/times.txt; }
echo "commit $(git -C $TREE rev-parse --short HEAD) diff $(git -C $TREE diff | sha256sum | cut -c1-12)  options: $*" | tee $OUT/setting.txt
t=$(date +%s.%N); $PY extract_surface_tracks.py --predictions $URL --out $OUT/t.dbm --z-min $Z0 --z-max $Z1 "$@" > $OUT/extract.log 2>&1; rc=$?
log "extract exit=$rc s=$(echo "$(date +%s.%N)-$t" | bc)"; [ $rc = 0 ] || { tail -3 $OUT/extract.log; exit $rc; }
t=$(date +%s.%N); $PY build_track_crossings.py $OUT/t.dbm > $OUT/crossings.log 2>&1; log "crossings exit=$? s=$(echo "$(date +%s.%N)-$t" | bc)"
# Protocol P
$PY /w/s/pick_seeds.py $OUT/t.dbm.vctracks $Z0 $Z1 128 > $OUT/seeds.txt 2> $OUT/seeds.log
t=$(date +%s.%N); $PY grow_track_graph.py $OUT/t.dbm.vctracks $OUT/t.dbm.crossings.npz $OUT/patches_P --seeds $(cat $OUT/seeds.txt) --workers 16 --min-size 1 --max-size 30 > $OUT/grow_P.log 2>&1
log "grow_P exit=$? seeds=$(wc -l < $OUT/seeds.txt) patches=$(ls $OUT/patches_P 2>/dev/null | wc -l) s=$(echo "$(date +%s.%N)-$t" | bc)"
# Protocol T: the tutorial's command, nothing added
t=$(date +%s.%N); $PY grow_track_graph.py $OUT/t.dbm.vctracks $OUT/t.dbm.crossings.npz $OUT/patches_T --random-count 1000 --workers 16 > $OUT/grow_T.log 2>&1
log "grow_T exit=$? patches=$(ls $OUT/patches_T 2>/dev/null | wc -l) s=$(echo "$(date +%s.%N)-$t" | bc)"
echo BAND_DONE
