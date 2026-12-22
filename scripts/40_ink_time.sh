#!/bin/bash
# Inside the clean container: time vesuvius.ink_detection.inference.infer on one rendered segment, whole command as a user sees it.
#   40_ink_time.sh TREE LABEL OUT ZARR CKPT MASK [infer options...]
set -u
TREE=$1; L=$2; OUT=$3; Z=$4; CK=$5; M=$6; shift 6; mkdir -p $OUT
cd $TREE/vesuvius
t=$(date +%s.%N)
PYTHONPATH=$TREE/vesuvius/src /w/villa/vesuvius/.venv/bin/python -m vesuvius.ink_detection.inference.infer $Z $CK $OUT/$L.tif --mask-path $M --overlap 0.5 --blend-mode hann --direction forward "$@" > $OUT/$L.log 2>&1
rc=$?; echo "$L exit=$rc s=$(echo "$(date +%s.%N)-$t" | bc) options: $*" | tee -a $OUT/times.txt
