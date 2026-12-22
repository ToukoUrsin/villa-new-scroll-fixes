#!/usr/bin/env python3
"""Seconds per batch of one ink model, eager and compiled, and the cost of compiling (PLAN.md S6).
  45_compile_breakeven.py CKPT OUT.json BATCH [BATCH...]     (one process per batch size and mode keeps compile caches apart)
Uses villa's own model builder and prepare_model_for_inference; the input is random, of the size the model asks for.
"""
import json, os, subprocess, sys, tempfile, time
def child(ckpt, batch, compiled, cache):
    import torch
    from vesuvius.ink_detection.inference import infer
    from vesuvius.ink_detection.inference.inference_runtime import prepare_model_for_inference
    torch.set_float32_matmul_precision("high")
    args = infer.normalize_inference_paths(infer.parse_args(["x.zarr", ckpt, "o.tif"]))
    c = infer.configure_model(args)
    model, device = prepare_model_for_inference(c.model, gpu_ids=(), compile_model=compiled, compile_mode="reduce-overhead")
    x = torch.rand(batch, 1, c.input_depth, c.patch_size, c.patch_size, device=device)
    def run(n):
        torch.cuda.synchronize(); t = time.perf_counter()
        for _ in range(n):
            model(x).float().cpu()
        torch.cuda.synchronize(); return time.perf_counter() - t
    with torch.inference_mode(), torch.autocast("cuda", dtype=c.amp_dtype):
        first = [run(1) for _ in range(4)]     # compiling, and the CUDA-graph recording runs
        n = 60 if batch > 1 else 300
        run(5); steady = sorted(run(n) / n for _ in range(3))[1]
    print("RESULT " + json.dumps(dict(batch=batch, compiled=compiled, cache=cache, first_runs_s=first, steady_s_per_batch=steady,
          amp=str(c.amp_dtype), patch=c.patch_size, depth=c.input_depth, gpu=torch.cuda.get_device_name(), torch=torch.__version__)))
if sys.argv[1] == "child":
    child(sys.argv[2], int(sys.argv[3]), sys.argv[4] == "1", sys.argv[5]); sys.exit()
ckpt, out, batches = sys.argv[1], sys.argv[2], [int(b) for b in sys.argv[3:]]
rows = []
for b in batches:
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, TORCHINDUCTOR_CACHE_DIR=d, TRITON_CACHE_DIR=d + "/triton")
        for compiled, cache in ((0, "-"), (1, "cold"), (1, "warm")):
            r = subprocess.run([sys.executable, __file__, "child", ckpt, str(b), str(compiled), cache], env=env, capture_output=True, text=True)
            line = [l for l in r.stdout.splitlines() if l.startswith("RESULT ")]
            if not line: print(r.stdout[-2000:], r.stderr[-3000:]); continue
            rows.append(json.loads(line[0][7:])); print(line[0], flush=True)
            json.dump(rows, open(out, "w"), indent=1)
