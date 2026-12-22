#!/bin/bash
# Inside the container: a second checkout, /w/patch, with the patch applied. The environment of /w/villa runs both.
#   12_patch_tree.sh /w/new-scroll-fixes.patch
set -e
git config --global --add safe.directory '*'; cd /w/villa
[ -d /w/patch ] || git worktree add -q --detach /w/patch HEAD
cd /w/patch && git checkout -q -- . && git apply "$1" && git status --short
apt-get install -y -qq bc > /dev/null
