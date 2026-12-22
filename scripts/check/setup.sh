#!/bin/bash
# README of the bundle, step by step, on a fresh machine
exec > >(tee out/setup_$1.log) 2>&1
set -x
echo "aws env: $(env | grep -ic aws)  ~/.aws: $(ls -d ~/.aws 2>/dev/null || echo none)"
J=$PWD; cd ~
date +T0_%s
git clone -q https://github.com/ScrollPrize/villa.git && cd villa || exit 1
git checkout -q adbc99aab32a9b3c960b4da54c25d2ccc8247433 || exit 1
git worktree add -q --detach ~/main HEAD
git apply $J/new-scroll-fixes.patch || exit 1
git status --short
sudo env -u AGENTS_AGENT_MODE bash volume-cartographer/scripts/install_build_deps.sh minimal-build > ~/deps.log 2>&1; echo deps_exit=$?
tail -3 ~/deps.log
date +DEPS_%s
command -v uv || { curl -LsSf https://astral.sh/uv/install.sh | sh; }
export PATH=$HOME/.local/bin:$PATH
export UV_CONCURRENT_BUILDS=1 CMAKE_BUILD_PARALLEL_LEVEL=2   # 12 GB machine: the parallel C++ build ran out of memory
cd spiral-fitting && uv sync --extra cpu $SYNCX > ~/uv.log 2>&1; echo uv_exit=$?
tail -5 ~/uv.log
date +END_%s
df -h / | tail -1
test -x ~/villa/spiral-fitting/.venv/bin/python || exit 9
