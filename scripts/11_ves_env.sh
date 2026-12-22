#!/bin/bash
# Inside the clean container, after 10_clean_env.sh: the vesuvius environment of tutorial 5.
export PATH=/root/.local/bin:$PATH
cd /w/villa/vesuvius && date +VSYNC_%s && uv sync --extra models > /w/uv_sync_vesuvius.log 2>&1; echo ves_sync_exit=$?; date +VEND_%s
.venv/bin/python -c "import torch, vesuvius; print(torch.__version__, torch.cuda.get_device_name())"
echo VES_ENV_DONE
