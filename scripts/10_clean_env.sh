#!/bin/bash
# Clean Ubuntu 24.04 container, no AWS keys; the tutorial's install steps as printed, plus the VC3D dependency list it points to.
#   10_clean_env.sh NAME [REF]
set -x
N=$1; REF=${2:-adbc99aab32a9b3c960b4da54c25d2ccc8247433}
docker rm -f $N 2>/dev/null
mkdir -p $HOME/w/$N $HOME/w/data
docker run -d --gpus all --name $N --shm-size 100g -v $HOME/w/$N:/w -v $HOME/w/data:/data ubuntu:24.04 sleep infinity
docker exec -e REF=$REF $N bash -c '
export DEBIAN_FRONTEND=noninteractive
env | grep -i aws; ls ~/.aws
apt-get -qq update && apt-get -qq install -y git curl ca-certificates sudo python3 >/dev/null
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH=/root/.local/bin:$PATH
cd /w && git clone -q https://github.com/ScrollPrize/villa.git && cd villa && git checkout -q $REF
date +DEPS_%s
AGENTS_ALLOW_INSTALL=1 bash volume-cartographer/scripts/install_build_deps.sh minimal-build > /w/deps.log 2>&1; echo deps_exit=$?
date +SYNC_%s
cd /w/villa/spiral-fitting && uv sync > /w/uv_sync.log 2>&1; echo uv_sync_exit=$?
date +END_%s
.venv/bin/python extract_surface_tracks.py --help | head -5
'
echo CLEAN_ENV_DONE
