#!/usr/bin/env bash
set -euo pipefail

APP_ROOT="${APP_ROOT:-/workspace/content-platform-media-worker}"
MODEL_ROOT="${MODEL_ROOT:-/workspace/model-cache}"
BENCHMARK_ROOT="${BENCHMARK_ROOT:-/workspace/benchmarks}"
LOCAL_MEDIA_ROOT="${LOCAL_MEDIA_ROOT:-/workspace/local-media}"
ANALYSIS_PROXY_ROOT="${ANALYSIS_PROXY_ROOT:-/workspace/analysis-proxy}"
GENERATED_ROOT="${GENERATED_ROOT:-/workspace/generated}"

echo "[GRIDSHARE-BOOTSTRAP] appRoot=${APP_ROOT}"

if [[ ! -f "${APP_ROOT}/requirements.gpu.txt" ]]; then
  echo "[GRIDSHARE-BOOTSTRAP] requirements.gpu.txt not found under ${APP_ROOT}" >&2
  exit 2
fi

apt-get update
apt-get install -y --no-install-recommends \
  ffmpeg \
  ca-certificates \
  libsndfile1 \
  libgomp1
rm -rf /var/lib/apt/lists/*

python -m pip install \
  --timeout 1000 \
  --retries 10 \
  -r "${APP_ROOT}/requirements.gpu.txt"

mkdir -p \
  "${MODEL_ROOT}/huggingface" \
  "${MODEL_ROOT}/torch" \
  "${MODEL_ROOT}/whisperx" \
  "${BENCHMARK_ROOT}" \
  "${LOCAL_MEDIA_ROOT}" \
  "${ANALYSIS_PROXY_ROOT}" \
  "${GENERATED_ROOT}/media" \
  "${GENERATED_ROOT}/videos"

cat > "${APP_ROOT}/gridshare-runtime.env" <<EOF
export PYTHONPATH="${APP_ROOT}"
export MEDIA_ROOT="${GENERATED_ROOT}"
export LOCAL_MEDIA_ROOT="${LOCAL_MEDIA_ROOT}"
export ANALYSIS_PROXY_ROOT="${ANALYSIS_PROXY_ROOT}"
export HF_HOME="${MODEL_ROOT}/huggingface"
export TORCH_HOME="${MODEL_ROOT}/torch"
export WHISPERX_MODEL_DIR="${MODEL_ROOT}/whisperx"
export WHISPERX_MODEL="large-v3"
export WHISPERX_LANGUAGE="en"
export WHISPERX_DEVICE="cuda"
export WHISPERX_COMPUTE_TYPE="float16"
export WHISPERX_BATCH_SIZE="8"
export WHISPERX_VAD_METHOD="silero"
export WHISPERX_CONFIG_VERSION="gpu-large-v3-v1"
export WHISPERX_SUBPROCESS_TIMEOUT_SECONDS="10800"
export ANALYSIS_PROXY_HEIGHT="480"
export ANALYSIS_PROXY_VIDEO_BITRATE="650k"
export ANALYSIS_PROXY_MAXRATE="850k"
export ANALYSIS_PROXY_BUFSIZE="1700k"
export ANALYSIS_PROXY_AUDIO_BITRATE="96k"
export ANALYSIS_PROXY_PRESET="veryfast"
export ANALYSIS_PROXY_VERSION="v1"
EOF

source "${APP_ROOT}/gridshare-runtime.env"

echo "[GRIDSHARE-BOOTSTRAP] verifying Python stack"
python - <<'PY'
import torch
import whisperx
import ctranslate2

print("torch", torch.__version__)
print("torch.cuda", torch.version.cuda)
print("cuda available", torch.cuda.is_available())
print("ctranslate2", ctranslate2.__version__)
print("whisperx", whisperx.__name__)

if not torch.__version__.startswith("2.8.0"):
    raise SystemExit(
        "Expected torch 2.8.0 family, got " + torch.__version__
    )
if torch.version.cuda is None:
    raise SystemExit("Torch is not a CUDA build")
PY

echo "[GRIDSHARE-BOOTSTRAP] complete"
echo "[GRIDSHARE-BOOTSTRAP] next:"
echo "  source ${APP_ROOT}/gridshare-runtime.env"
echo "  python ${APP_ROOT}/gpu-smoke.py"
echo "  cd ${APP_ROOT} && uvicorn app.application:app --host 0.0.0.0 --port 8090"
