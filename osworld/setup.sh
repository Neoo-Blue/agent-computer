#!/bin/bash
# OSWorld as it is at the commit of the sample, its packages, its Docker image and its machine
set -x; mkdir -p ~/osw && cd ~/osw
[ -d repo ] || { git clone -q https://github.com/xlang-ai/OSWorld repo && git -C repo checkout -q 61d031b59b60e8fa350181fbcb522d116552a789; }
(docker pull -q happysixd/osworld-docker; echo "docker $?" >> ~/osw/steps) &
(aria2c -q -x 12 -s 12 -k 8M -o Ubuntu.qcow2.zip https://huggingface.co/datasets/xlangai/ubuntu_osworld/resolve/main/Ubuntu.qcow2.zip; echo "download $?" >> ~/osw/steps; mkdir -p repo/docker_vm_data; 7z x -y -orepo/docker_vm_data Ubuntu.qcow2.zip > unzip.log; echo "unzip $?" >> ~/osw/steps; ls -la repo/docker_vm_data) &
curl -LsSf https://astral.sh/uv/install.sh | sh > /dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH
sudo apt-get install -y -q ffmpeg qemu-utils > /dev/null 2>&1; uv venv -q --python 3.10 env; UV_TORCH_BACKEND=cpu uv pip install -q --python env/bin/python -r repo/requirements.txt; echo "packages $?" >> ~/osw/steps
wait; date; env/bin/python -u $GITHUB_WORKSPACE/osworld/bake.py; echo "bake $?" >> ~/osw/steps; date; echo over >> ~/osw/steps
