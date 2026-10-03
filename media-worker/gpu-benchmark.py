from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "http://127.0.0.1:8090"
DEFAULT_TIMEOUT_SECONDS = 4 * 60 * 60


def post_json(
    base_url: str,
    path: str,
    payload: dict[str, Any],
    timeout_seconds: int,
) -> dict[str, Any]:
    request = Request(
        base_url.rstrip("/") + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(
            request,
            timeout=timeout_seconds,
        ) as response:
            body = response.read().decode(
                "utf-8",
                errors="replace",
            )
            parsed = json.loads(body) if body else {}
            return {
                "httpStatus": response.status,
                "body": parsed,
            }
    except HTTPError as exception:
        body = exception.read().decode(
            "utf-8",
            errors="replace",
        )
        raise RuntimeError(
            f"HTTP {exception.code} {path}: {body}"
        ) from exception
    except URLError as exception:
        raise RuntimeError(
            f"Request failed for {path}: {exception}"
        ) from exception


def nvidia_snapshot() -> dict[str, Any]:
    command = [
        "nvidia-smi",
        "--query-gpu="
        "name,driver_version,memory.total,memory.used,"
        "utilization.gpu,temperature.gpu,power.draw",
        "--format=csv,noheader,nounits",
    ]
    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception as exception:
        return {
            "available": False,
            "error": str(exception),
        }

    line = result.stdout.strip().splitlines()[0]
    values = [item.strip() for item in line.split(",")]
    keys = [
        "name",
        "driverVersion",
        "memoryTotalMiB",
        "memoryUsedMiB",
        "utilizationPercent",
        "temperatureC",
        "powerDrawW",
    ]
    return {
        "available": True,
        **dict(zip(keys, values, strict=False)),
    }


def timed_call(label: str, function):
    started = time.monotonic()
    result = function()
    elapsed = time.monotonic() - started
    print(
        f"[GPU-BENCHMARK] {label} completed in {elapsed:.2f}s",
        flush=True,
    )
    return result, elapsed


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Benchmark one local anime episode through the GPU media worker."
        )
    )
    parser.add_argument(
        "--episode",
        required=True,
        help=(
            "Episode path relative to LOCAL_MEDIA_ROOT, "
            "for example 'JJK/S02E04.mkv'."
        ),
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
    )
    parser.add_argument(
        "--output-dir",
        default="/workspace/benchmarks",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=DEFAULT_TIMEOUT_SECONDS,
    )
    parser.add_argument(
        "--language",
        default="en",
    )
    parser.add_argument(
        "--audio-stream-index",
        type=int,
        default=None,
    )
    parser.add_argument(
        "--skip-proxy",
        action="store_true",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    episode_stem = Path(args.episode).stem
    run_id = time.strftime("%Y%m%d-%H%M%S")
    prefix = (
        output_dir
        / f"{episode_stem}-{run_id}"
    )

    summary: dict[str, Any] = {
        "episode": args.episode,
        "baseUrl": args.base_url,
        "environment": {
            "whisperxModel": os.getenv("WHISPERX_MODEL"),
            "whisperxDevice": os.getenv("WHISPERX_DEVICE"),
            "whisperxComputeType": os.getenv(
                "WHISPERX_COMPUTE_TYPE"
            ),
            "whisperxBatchSize": os.getenv(
                "WHISPERX_BATCH_SIZE"
            ),
            "whisperxVadMethod": os.getenv(
                "WHISPERX_VAD_METHOD"
            ),
        },
        "gpuBefore": nvidia_snapshot(),
        "stages": {},
    }

    overall_started = time.monotonic()

    inspect_result, inspect_seconds = timed_call(
        "inspect",
        lambda: post_json(
            args.base_url,
            "/api/v1/media/local-episode/inspect",
            {
                "relativePath": args.episode,
            },
            args.timeout_seconds,
        ),
    )
    summary["stages"]["inspect"] = {
        "elapsedSeconds": round(inspect_seconds, 3),
        "httpStatus": inspect_result["httpStatus"],
        "body": inspect_result["body"],
    }

    transcript_payload: dict[str, Any] = {
        "relativePath": args.episode,
        "language": args.language,
    }
    if args.audio_stream_index is not None:
        transcript_payload["audioStreamIndex"] = (
            args.audio_stream_index
        )

    transcript_result, transcript_seconds = timed_call(
        "whisperx",
        lambda: post_json(
            args.base_url,
            "/api/v1/media/local-episode/dub-transcript",
            transcript_payload,
            args.timeout_seconds,
        ),
    )

    transcript_path = Path(
        str(prefix) + "-transcript.json"
    )
    transcript_path.write_text(
        json.dumps(
            transcript_result["body"],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    transcript_body = transcript_result["body"]
    summary["stages"]["whisperx"] = {
        "elapsedSeconds": round(
            transcript_seconds,
            3,
        ),
        "httpStatus": transcript_result["httpStatus"],
        "model": transcript_body.get("model"),
        "language": transcript_body.get("language"),
        "wordCount": len(
            transcript_body.get("words") or []
        ),
        "transcriptFile": str(transcript_path),
    }

    if not args.skip_proxy:
        proxy_result, proxy_seconds = timed_call(
            "analysis-proxy",
            lambda: post_json(
                args.base_url,
                (
                    "/api/v1/media/local-episode/"
                    "analysis-proxy"
                ),
                {
                    "relativePath": args.episode,
                },
                args.timeout_seconds,
            ),
        )
        summary["stages"]["analysisProxy"] = {
            "elapsedSeconds": round(
                proxy_seconds,
                3,
            ),
            "httpStatus": proxy_result["httpStatus"],
            "body": proxy_result["body"],
        }

    summary["gpuAfter"] = nvidia_snapshot()
    summary["totalElapsedSeconds"] = round(
        time.monotonic() - overall_started,
        3,
    )

    summary_path = Path(
        str(prefix) + "-summary.json"
    )
    summary_path.write_text(
        json.dumps(
            summary,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "status": "OK",
                "summaryFile": str(summary_path),
                "transcriptFile": str(transcript_path),
                "totalElapsedSeconds": (
                    summary["totalElapsedSeconds"]
                ),
                "whisperxElapsedSeconds": (
                    summary["stages"]["whisperx"][
                        "elapsedSeconds"
                    ]
                ),
                "analysisProxyElapsedSeconds": (
                    summary["stages"]
                    .get("analysisProxy", {})
                    .get("elapsedSeconds")
                ),
            },
            indent=2,
        ),
        flush=True,
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
