# What we ran, in order
On a machine with an NVIDIA card (Ampere or newer) and Docker. `~/w/c1` is `/w` in the container, `~/w/data` is `/data`.

1. `10_clean_env.sh c1` on the host: clean Ubuntu 24.04, villa main, `uv sync`.
2. Copy this folder to `~/w/c1/s` and the patch to `~/w/c1/`, then in the container `12_patch_tree.sh /w/new-scroll-fixes.patch`.
3. In the container `31_run_all_tracks.sh` (about 45 minutes), then `32_after_tracks.sh`, `61_inside.py /w/out /w/out/inside.json` and `80_figure.py /w/out /w/out/figure.png`.
4. Ink timing: `35_render_846b.sh` on the host (downloads the public PHerc0846B segment; link its work folder as `~/w/data/seg846b` and copy `reader-v3.pth` to `~/w/data`). In the container `11_ves_env.sh`, `41_ink_all.sh breakeven`, `41_ink_all.sh main`.
5. Final pass: `10_clean_env.sh c2`, `uv sync --extra cpu` in `spiral-fitting`, the patch as `/w/patch.diff`, then `91_final_pass.sh`.

`check/` is the repeat on three other scrolls, on a machine without a graphics card: `job_tracks.sh`, then `fetchpred.py`, `turnmap.py` (needs the published PHerc0139 wraps on disk) and `analyse.py`.

`20_published_params.py`, `50_links.py` and `92_winding_help.sh` are the small checks of the published settings and the tutorial page.
