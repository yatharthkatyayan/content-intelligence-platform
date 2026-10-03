#!/usr/bin/env bash
set -euo pipefail

APP_ROOT="${APP_ROOT:-/workspace/content-platform-media-worker}"
EPISODE_RELATIVE_PATH="${1:?episode relative path is required}"

source "${APP_ROOT}/gridshare-runtime.env"

cd "${APP_ROOT}"

if ! pgrep -f "uvicorn app.application:app" >/dev/null 2>&1; then
  mkdir -p /workspace/logs
  nohup uvicorn app.application:app \
    --host 127.0.0.1 \
    --port 8090 \
    > /workspace/logs/media-worker.log 2>&1 &
fi

python - <<'PY'
import time
from urllib.request import urlopen

deadline = time.monotonic() + 120
last_error = None

while time.monotonic() < deadline:
    try:
        with urlopen(
            "http://127.0.0.1:8090/docs",
            timeout=5,
        ) as response:
            if response.status < 500:
                print("[GRIDSHARE-RUN] media worker ready")
                raise SystemExit(0)
    except Exception as exception:
        last_error = exception
        time.sleep(2)

raise SystemExit(
    "media worker did not become ready: "
    + str(last_error)
)
PY

python "${APP_ROOT}/gpu-benchmark.py" \
  --episode "${EPISODE_RELATIVE_PATH}"
