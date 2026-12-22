#!/bin/bash
# Inside the clean container, nothing else on the machine: PLAN.md S6, then S4 and S5 on main.  41_ink_all.sh breakeven|main|patch
Z=/data/seg846b/surface_volume.zarr; C=/data/reader-v3.pth; M=/data/seg846b/mask.tif; O=/w/out/ink; mkdir -p $O
T="bash /w/s/40_ink_time.sh"
cold() { rm -rf /tmp/ink_cache; mkdir -p /tmp/ink_cache; }
export TORCHINDUCTOR_CACHE_DIR=/tmp/ink_cache/inductor TRITON_CACHE_DIR=/tmp/ink_cache/triton
case $1 in
breakeven) cd /w/villa/vesuvius; .venv/bin/python /w/s/45_compile_breakeven.py $C $O/breakeven.json 16 4 1 ;;
main)
  cold; $T /w/villa main_b16_cold $O $Z $C $M --batch-size 16 --num-workers 8
  $T /w/villa main_b16_warm1 $O $Z $C $M --batch-size 16 --num-workers 8
  $T /w/villa main_b16_warm2 $O $Z $C $M --batch-size 16 --num-workers 8
  for i in 1 2 3; do $T /w/villa main_b16_nocompile$i $O $Z $C $M --batch-size 16 --num-workers 8 --no-compile; done
  cold; $T /w/villa main_b1_cold $O $Z $C $M
  $T /w/villa main_b1_warm $O $Z $C $M
  $T /w/villa main_b1_nocompile $O $Z $C $M --no-compile ;;
patch)
  cold; for i in 1 2 3; do $T /w/patch patch_b16_$i $O $Z $C $M --batch-size 16 --num-workers 8; done
  cold; $T /w/patch patch_b16_compile_cold $O $Z $C $M --batch-size 16 --num-workers 8 --compile
  cold; $T /w/patch patch_b1 $O $Z $C $M ;;
esac
echo INK_$1_DONE
