#!/bin/sh
# Brain Lab on this computer, at http://127.0.0.1:8097. Needs git, curl and uv (https://docs.astral.sh/uv), and about 4 GB.
set -eu
cd "$(dirname "$0")"; export QUACK_REPO=${QUACK_REPO:-$PWD/.quack}
[ -d "$QUACK_REPO" ] || git clone -q https://github.com/cagataycali/quack-the-microduck "$QUACK_REPO"
[ -d .venv ] || uv venv -q --python 3.12 .venv; uv pip install -q --python .venv/bin/python -r requirements.txt
get() { [ -s "models/$2" ] || { mkdir -p "$(dirname "models/$2")"; echo "Getting $2"; curl -fL --progress-bar "$1" -o "models/$2.part"; mv "models/$2.part" "models/$2"; }; }
H=https://huggingface.co; T=$H/facebook/tribev2-mini/resolve/f3463fd77b17d80e4f61636bc2674b375803e743; V=$H/facebook/vjepa2-vitl-fpc64-256/resolve/b3c1679b7c34d3255ef3547f27c7b226aefab26f; P=$H/pollen-robotics/microduck-policies/resolve/9a27b7ae49d1d1fadfaeb8e0a4a783514319d8dc
for f in config.yaml best.ckpt; do get $T/$f tribev2-mini/$f; done
for f in config.json video_preprocessor_config.json model.safetensors; do get $V/$f vjepa2-l/$f; done
for f in velstand alpha_ground_pick ball_kick_left ball_kick_right; do get $P/$f.onnx policies/$f.onnx; done
get $H/pollen-robotics/microduck-object-detector/resolve/main/object_detect.onnx object_detect.onnx
get "https://raw.githubusercontent.com/facebookresearch/tribev2/af58661791a351a448a489042a28f6c37e1c14b7/tribev2/model.py" tribev2-code/model.py
exec .venv/bin/python lab/server.py "${1:-8097}"
