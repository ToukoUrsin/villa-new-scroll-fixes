#!/usr/bin/env python3
"""Run the tutorial's track, crossing and patch commands exactly as printed, with only the placeholders filled in (PLAN.md A1).
  90_as_printed.py VILLA_CHECKOUT DATASET_DIR      reads scrollprize.org/docs/38_tutorial_spiral.md of that checkout"""
import re, subprocess, sys, time
villa, ds = sys.argv[1:3]
text = open(villa + "/scrollprize.org/docs/38_tutorial_spiral.md", encoding="utf-8").read()
P = "s3://vesuvius-challenge-open-data/PHerc1545/representations/predictions/surfaces/20250821151648-surface-20260413222639-surface-m7-L0-th0.2.zarr/0"
fill = [("/path/to/surface-prediction.zarr/0", P), ("/path/to/dataset", ds), ("<name>", "PHerc1545"), ("--z-min 4000 --z-max 17000", "--z-min 8800 --z-max 10000")]
blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
for script in ("extract_surface_tracks.py", "build_track_crossings.py", "grow_track_graph.py"):
    cmd = next(b for b in blocks if script in b).strip()
    for a, b in fill: cmd = cmd.replace(a, b)
    print("$ " + cmd, flush=True); t = time.time()
    r = subprocess.run(["bash", "-c", cmd], cwd=villa + "/spiral-fitting", capture_output=True, text=True)
    print("\n".join((r.stdout + r.stderr).replace("\r", "\n").strip().split("\n")[-3:]))
    print(f"exit {r.returncode}, {time.time() - t:.0f} s\n", flush=True)
    if r.returncode: sys.exit(1)
print("ALL_PRINTED_COMMANDS_PASS")
