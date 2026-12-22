#!/bin/bash
# The winding-inference tools: does the folder the tutorial names hold them, and do they know every flag it prints?
#   92_winding_help.sh VILLA_CHECKOUT    (vesuvius environment of /w/villa)
T=$1/scrollprize.org/docs/38_tutorial_spiral.md
D=$(grep -oE "tools live in \[.vesuvius/[^\`]*" $T | sed 's/.*\[.//'); echo "folder named: $D"
cd $1/$D; for s in infer_winding_volume.py export_spiral_supervision.py; do
  [ -f $s ] || { echo "$s: No such file"; continue; }
  PYTHONPATH=$1/vesuvius/src /w/villa/vesuvius/.venv/bin/python $s --help > /tmp/h 2>&1; echo "$s --help exit=$?"
  for f in $(python3 - $T $s <<'E'
import re,sys
b=[x for x in re.findall(r"```bash\n(.*?)```",open(sys.argv[1]).read(),re.S) if sys.argv[2] in x]
print(" ".join(sorted(set(re.findall(r"--[a-z-]+"," ".join(b))))))
E
); do grep -q -- "$f" /tmp/h && echo "  $f known" || echo "  $f UNKNOWN"; done; done
