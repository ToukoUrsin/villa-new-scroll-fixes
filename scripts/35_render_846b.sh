#!/bin/bash
# Render the public PHerc0846B segment (tifxyz and code from github.com/brkzak/Pherc0846B_submission) to a 17-layer surface volume.
set -ex
export PATH=$HOME/.local/bin:$PATH; unset LD_LIBRARY_PATH
command -v uv || curl -LsSf https://astral.sh/uv/install.sh | sh
D=$HOME/w/data/ink846b; mkdir -p $D; cd $D
[ -d repo ] || git clone -q https://github.com/brkzak/Pherc0846B_submission.git repo
cd repo; git checkout -q daabe53 || git log -1; git log -1 --format=%H
uv venv -q --python 3.14 .venv; uv pip install -q --python .venv -r requirements.txt
sed -n 1,400p infer_letters.py > ../infer_letters.txt
grep -n "def \|zarr\|mask" infer_letters.py | head -60
cat > ../render_only.py <<'EOF'
import sys, time; sys.path.insert(0, '.')
import infer_letters as il
if __name__ == '__main__':
    def stop(argv): print('INFER_ARGS', argv); raise SystemExit(0)
    il.infer.main = stop
    n = 'PHerc0846B-s20mm-b03-g08-t2-01-grow20261020153902-grow20261021205750'
    c = il.load_config(il.HERE / 'input' / f'{n}.json')
    il.infer_segment(il.HERE / 'input' / n, c)
EOF
cp ../render_only.py . ; .venv/bin/python render_only.py 2>&1 | tr '\r' '\n' | grep -v '^render: ' | tail -20
ls -la work/*; echo RENDER_DONE
