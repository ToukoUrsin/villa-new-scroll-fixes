#!/bin/bash
# job_tracks.sh NAME KEY Z0 Y0 X0 LAYOUT COUNT...
N=$1; K=$2; Z=$3; Y=$4; X=$5; L=$6; shift 6
mkdir -p out; SYNCX="--no-group cuda" bash setup.sh $N-$L || { echo SETUP_FAILED; exit 9; }; J=$PWD; PY=~/villa/spiral-fitting/.venv/bin/python
exec > >(tee $J/out/$N-$L.log) 2>&1
SW=4; [ $N = 0268 ] && SW=1   # 12,160-voxel slices: four workers ran out of 12 GB
S() { date +%s; }
(cd $J; $PY window.py $K $Z $Y $X ~/pred.zarr/0)
cd ~/villa/spiral-fitting
sed -i 's/^import re$/import re\nimport sys/' extract_surface_tracks.py   # villa #3068, so that --slab-workers runs; same for both layouts
O=""; [ $L = published ] && O="--preset published"
t=$(S); $PY extract_surface_tracks.py --predictions ~/pred.zarr/0 --out ~/t/t.dbm --z-min $Z --z-max $((Z+600)) --backend cpu --slab-workers $SW --kimimaro-parallel $((4/SW)) $O > ~/ex.log 2>&1; echo "extract exit=$? s=$(( $(S)-t ))"; tr '\r' '\n' < ~/ex.log | tail -4; cat ~/t/t.dbm.slab_layout.json; echo
t=$(S); $PY build_track_crossings.py ~/t/t.dbm > ~/cr.log 2>&1; echo "crossings exit=$? s=$(( $(S)-t ))"; grep -o '"track_count": *[0-9]*' ~/t/t.dbm.vctracks/metadata.json
for c in "$@"; do t=$(S)
  timeout 5400 $PY grow_track_graph.py ~/t/t.dbm.vctracks ~/t/t.dbm.crossings.npz ~/g$c --random-count $c --workers 4 > ~/g$c.log 2>&1; echo "grow $c exit=$? s=$(( $(S)-t )) kept=$(ls ~/g$c | grep -c tifxyz) discarded=$(grep -c discarded ~/g$c.log)"
  grep discarded ~/g$c.log | sed -E 's/seed [0-9]+ discarded: //; s/[0-9.]+/N/g' | sort | uniq -c | sort -rn | head -4
  $PY $J/collect.py ~/g$c $J/out/$N-$L-$c.npz
done
echo TRACKS_DONE
