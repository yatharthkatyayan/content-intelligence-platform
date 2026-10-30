from __future__ import annotations

import hashlib
import json
import math
import re
import os
import shlex
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from whisperx_recovery import recover_window, recovery_status, import_recovery
from whisperx_episode_job import start_episode, job_status, pause_episode
from whisperx_scoped_repair import stage_window_result, preview_repair, import_repair
from subdl_caption_probe import inspect_subdl_cc_archive


GITHUB_API_BASE = os.getenv("CONTENT_CONTROL_GITHUB_API_BASE", "https://api.github.com").rstrip("/")
GITHUB_REPOSITORY = os.getenv(
    "CONTENT_CONTROL_GITHUB_REPOSITORY",
    "yatharthkatyayan/content-intelligence-platform",
).strip()
GITHUB_TOKEN = os.getenv("CONTENT_CONTROL_GITHUB_TOKEN", "").strip()
GITHUB_REF = os.getenv(
    "CONTENT_CONTROL_GITHUB_REF",
    "feature/engagement-bait-cross-episode-render",
).strip()

SPRING_BASE_URL = os.getenv(
    "CONTENT_CONTROL_SPRING_BASE_URL",
    "http://host.docker.internal:8080",
).rstrip("/")
MEDIA_WORKER_BASE_URL = os.getenv(
    "CONTENT_CONTROL_MEDIA_WORKER_BASE_URL",
    "http://media-worker:8090",
).rstrip("/")
STICKMAN_RENDERER_BASE_URL = os.getenv(
    "CONTENT_CONTROL_STICKMAN_RENDERER_BASE_URL",
    "http://stickman-renderer:8095",
).rstrip("/")
MCP_TUNNEL_ADMIN_BASE_URL = os.getenv(
    "CONTENT_CONTROL_MCP_TUNNEL_ADMIN_BASE_URL",
    "http://media-bridge-tunnel:8080",
).rstrip("/")

GRIDSHARE_API_BASE = os.getenv(
    "GRIDSHARE_API_BASE",
    "https://gridshare.in",
).rstrip("/")
GRIDSHARE_API_KEY = os.getenv(
    "GRIDSHARE_API_KEY",
    "",
).strip()

POLL_SECONDS = max(2.0, float(os.getenv("CONTENT_CONTROL_POLL_SECONDS", "5")))
REQUEST_TIMEOUT_SECONDS = max(
    5,
    int(os.getenv("CONTENT_CONTROL_REQUEST_TIMEOUT_SECONDS", "1800")),
)
PRIORITY_REQUEST_TIMEOUT_SECONDS = max(
    2,
    int(os.getenv("CONTENT_CONTROL_PRIORITY_REQUEST_TIMEOUT_SECONDS", "10")),
)
STATE_DB = Path(
    os.getenv(
        "CONTENT_CONTROL_STATE_DB",
        "/app/state/control-agent.db",
    )
)
LOCAL_MEDIA_ROOT = Path(
    os.getenv(
        "CONTENT_CONTROL_LOCAL_MEDIA_ROOT",
        "/app/local-media",
    )
).resolve()
REPO_MEDIA_WORKER_ROOT = Path(
    os.getenv(
        "CONTENT_CONTROL_REPO_MEDIA_WORKER_ROOT",
        "/app/repo-media-worker",
    )
).resolve()
CLOUD_ARTIFACT_ROOT = Path(
    os.getenv(
        "CONTENT_CONTROL_CLOUD_ARTIFACT_ROOT",
        "/app/cloud-artifacts",
    )
).resolve()
ANALYSIS_PROXY_ROOT = Path(
    os.getenv(
        "CONTENT_CONTROL_ANALYSIS_PROXY_ROOT",
        "/app/analysis-proxy",
    )
).resolve()
SSH_KEY_PATH = Path(
    os.getenv(
        "CONTENT_CONTROL_SSH_KEY_PATH",
        "/app/ssh/id_ed25519",
    )
).resolve()
UPDATER_ROOT = Path(
    os.getenv(
        "CONTENT_CONTROL_UPDATER_ROOT",
        "/app/updater",
    )
).resolve()
UPDATER_REQUEST_PATH = UPDATER_ROOT / "update-request.json"
UPDATER_DEPLOYED_SHA_PATH = (
    UPDATER_ROOT / "deployed-platform-stack.sha"
)
UPDATER_LOG_PATH = UPDATER_ROOT / "logs" / "updater.log"
UPDATER_LISTENER_HEARTBEAT_PATH = (
    UPDATER_ROOT / "listener-heartbeat.json"
)
UPDATER_LISTENER_STOP_PATH = (
    UPDATER_ROOT / "listener-stop.request"
)
TITLE_PREFIX = "[CONTROL]"

ASYNC_GRIDSHARE_ACTIONS = {
    "gridshare.worker.bootstrap-start",
    "gridshare.worker.benchmark-start",
}

NOTIFICATION_SIDE_CHANNEL_ACTIONS = {
    "notification.send",
    "media.notification-test",
}

PRIORITY_SIDE_CHANNEL_ACTIONS = (
    NOTIFICATION_SIDE_CHANNEL_ACTIONS
    | {
        "control-agent.update",
        "control-agent.update-status",
        "control-agent.listener-status",
        "local-media.whisperx-recovery-episode-job-status",
        "notification.status",
        "notification.event",
        "gridshare.instance.stop",
        "gridshare.instance.status",
        "gridshare.esrgan-trial-status",
        "gridshare.anime6b-fullshort-status",
        "gridshare.esrgan-trial-artifact",
        "gridshare.worker.bootstrap-status",
        "gridshare.worker.benchmark-status",
        "episode.status",
    }
)

CONTROL_NOTIFICATION_EXECUTOR = ThreadPoolExecutor(
    max_workers=max(
        2,
        int(os.getenv("CONTENT_CONTROL_NOTIFICATION_WORKERS", "2")),
    ),
    thread_name_prefix="control-notify",
)

# Starting/planning/rendering a new Short through the control agent is not
# allowed on cached YouTube DB analytics. Each attempt gets a fresh read-only
# Google Data + Analytics round trip before its business action executes.
# P01 creative decisions made outside control-agent still require the explicit
# youtube.analytics.live-preflight check in the workflow contract.
# New-Short editorial PLANNING only. Locked CreativePlans, local renders,
# media-job enqueue/retry and storage handoffs must not call Analytics or fail
# because Google API is unavailable. Each actual new idea/plan still requires
# a fresh authenticated read-only NEXT_SHORT_START preflight. P07 scheduling
# separately requires SCHEDULE_RECOMMENDATION regardless of render readiness.
NEXT_SHORT_START_GUARDED_ACTIONS = {
    "episode.creative",
    "moment.plan",
    "recap.series.register",
}

MUTATING_ACTIONS = {
    "control-agent.update",
    "media.notification-test",
    "notification.send",
    "media.rendered-access-ensure",
    "media.final-short.promote",
    "media.final-short.promote-source87-episode2-highlights",
    "media.final-short.promote-source119-reviewed",
    "media.final-short.promote-source119-v57",
    "media.final-short.promote-source119-uro-v1",
    "media.final-short.promote-source119-uro-v3",
    "media.final-short.promote-source119-uro-v4",
    "media.generated-video-access-ensure",
    "episode.analysis-proxy-remote-ensure",
    "episode.analysis-proxy-remote-delete",
    "youtube.analytics.sync",
    "youtube.auth-revoke",
    "control-agent.listener-stop",
    "episode.ingest",
    "episode.preprocess",
    "episode.preprocess-batch",
    "episode.transcript-preprocess",
    "local-media.whisperx-recovery-episode-start",
    "local-media.whisperx-scoped-repair-stage",
    "local-media.whisperx-scoped-repair-import",
    "local-media.whisperx-recovery-episode-pause",
    "local-media.dub-transcript-full",
    "episode.transcript-verification.submit",
    "episode.analysis-proxy",
    "episode.intelligence.submit",
    "episode.creative",
    "moment.plan",
    "moment.editorial-package.submit",
    "moment.editorial-script.submit",
    "moment.queue",
    "moment.retry",
    "moment.queue-all",
    "moment.final-plan.submit",
    "media.render",
    "media.visual-finish-benchmark",
    "media.visual-finish-master",
    "media.sendai-recap-retention-fix",
    "media.sendai-recap-white-brand-finish",
    "media.sendai-recap-series-archive",
    "media.episode-recap-archive",
    "media.episode-highlight-archive",
    "media.meme-archive",
    "media.fishing-scene-bank.export",
    "media.fishing-action-pickups.export",
    "media.stickman-v0.render",
    "media.stickman-zombie-v1.render",
    "media.stickman-zombie-v2.master-audio",
    "media.stickman-comic-v3.render",
    "media.stickman-film01.mirror-acting-v1.render",
    "media.stickman-film01.premium-v1.render",
    "media.stickman-film01.premium-reference-still-v1.render",
    "media.stickman-film01.premium-reference-still-v2.render",
    "media.ep03.remotion-preview30.render",
    "media.ep03.remotion-preview30-v3.render",
    "media.stickman-svg-motion-v1.render",
    "media.stickman-motion-test-v1.render",
    "media.multiplane-depth-travel.poc",
    "media.multiplane-depth-travel.cinematic-gothic.render",
    "media.multiplane-depth-travel.words.render",
    "media.multiplane-depth-travel.words.r2.render",
    "media.multiplane-depth-travel.words.r3.render",
    "media.multiplane-depth-travel.words.r4.render",
    "media.multiplane-depth-travel.words.r5.render",
    "media.multiplane-depth-travel.lanka-foreground-r1.render",
    "media.multiplane-depth-travel.lanka-foreground-r2.render",
    "media.multiplane-depth-travel.lanka-premium-arrow-volley-r1.render",
    "media.multiplane-depth-travel.lanka-premium-arrow-volley-r2.render",
    "media.multiplane-depth-travel.lanka-premium-arrow-volley-r3.render",
    "media.multiplane-depth-travel.cartoon-forest-walk-r1.render",
    "media.multiplane-depth-travel.cartoon-forest-forward-z-r4.render",
    "media.multiplane-depth-travel.cartoon-forest-coherent-world-r5.render",
    "media.multiplane-depth-travel.cartoon-forest-word-camera-r6.render",
    "media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r7.render",
    "media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r8.render",
    "media.multiplane-depth-travel.forest-approach-b-camera-v1.render",
    "media.asset-library.organize",
    "media.derpy-episode03.references.rename",
    "media.derpy-episode03.batches.rename",
    "media.derpy-episode03.batches.promote-approved",
    "media.forest-svg-kit.install",
    "media.forest-static-scene.render",
    "media.forest-png-source.install",
    "media.forest-v2-source.install",
    "media.forest-v2-scene.preview",
    "media.forest-v2-reference.calibrate",
    "media.forest-v2-reference.fit-candidate",
    "media.forest-v2-reference.gold-candidate",
    "media.forest-v2-reference.visual-fit-propose",
    "media.forest-v2-reference.visual-fit-camera-qa",
    "media.forest-v2-reference.frame-zero-next",
    "media.forest-v2-reference.scenery-only-render",
    "media.forest-v8.rock-poses.render",
    "media.multiplane-scene.prepare-from-reference",
    "media.multiplane-scene.render",
    "media.multiplane-scene.camera-flight.render",
    "media.multiplane.world-transition.render",
    "media.multiplane.portal-scene.render",
    "media.multiplane.portal-flight.render",
    "media.multiplane.physical-corridor.render",
    "media.multiplane.connected-worlds.render",
    "media.forest-v2-reference.frame-zero-extract-left-tree",
    "media.forest-png-compare.render",
    "media.forest-png-compare-v2.render",
    "media.stickman-comic-v4.render",
    "media.stickman-run-reference.render",
    "media.stickman-hero-art.render",
    "media.render-repo-file",
    "media.render-meme-repo-file",
    "media.aml-watermark-previews.render",
    "media.aml-neon-brush-previews.render",
    "media.meme-sound-preview",
    "media.highlight-phonk-preview",
    "media.highlight-phonk-overlay-preview",
    "media.highlight-cosmetic-finish-preview",
    "media.highlight-h05-original-r2-native-score-quiet-gap-cleanup",
    "media.highlight-h05-original-r2-dialogue-only-review",
    "media.highlight-h05-original-r2-fully-silent-review",
    "media.meme-batch-flat-replace",
    "recap.series.register",
    "publication.prepare",
    "publication.review-metadata",
    "publication.schedule-review",
    "publication.approve",
    "publication.retry",
    "publication.create-media-job",
    "gridshare.instance.launch",
    "gridshare.esrgan-trial",
    "gridshare.anime6b-fullshort",
    "gridshare.launch-best-gpu",
    "gridshare.instance.stop",
    "gridshare.worker.fetch-artifacts",
    "gridshare.worker.import-artifacts",
    "gridshare.worker.benchmark",
    "gridshare.worker.benchmark-start",
    "gridshare.worker.bootstrap-start",
    "gridshare.worker.upload-episode",
    "gridshare.worker.upload-analysis-proxy",
    "gridshare.worker.bootstrap",
}


@dataclass(frozen=True)
class HttpCall:
    method: str
    url: str
    body: Any | None = None


def log(message: str) -> None:
    print(f"[CONTENT-CONTROL] {message}", flush=True)


def require_configuration() -> None:
    if not GITHUB_TOKEN:
        raise RuntimeError("CONTENT_CONTROL_GITHUB_TOKEN is required")
    if "/" not in GITHUB_REPOSITORY:
        raise RuntimeError(
            "CONTENT_CONTROL_GITHUB_REPOSITORY must be owner/repo"
        )


def github_request(
    method: str,
    path: str,
    body: Any | None = None,
    query: dict[str, Any] | None = None,
) -> Any:
    url = f"{GITHUB_API_BASE}{path}"
    if query:
        url += "?" + urlencode(
            {
                key: value
                for key, value in query.items()
                if value is not None
            }
        )

    data = None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "content-platform-control-agent/1.0",
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(
            request,
            timeout=REQUEST_TIMEOUT_SECONDS,
        ) as response:
            raw = response.read()
            if not raw:
                return None
            return json.loads(raw.decode("utf-8"))
    except HTTPError as exception:
        response_text = exception.read().decode(
            "utf-8",
            errors="replace",
        )
        raise RuntimeError(
            f"GitHub HTTP {exception.code}: {response_text}"
        ) from exception
    except URLError as exception:
        raise RuntimeError(
            f"GitHub request failed: {exception}"
        ) from exception


def endpoint_request(
    call: HttpCall,
    timeout_seconds: int | None = None,
) -> Any:
    data = None
    headers = {"Accept": "application/json"}
    if call.body is not None:
        data = json.dumps(
            call.body,
            ensure_ascii=False,
        ).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"

    request = Request(
        call.url,
        data=data,
        headers=headers,
        method=call.method,
    )

    try:
        with urlopen(
            request,
            timeout=(
                timeout_seconds
                if timeout_seconds is not None
                else REQUEST_TIMEOUT_SECONDS
            ),
        ) as response:
            raw = response.read()
            if not raw:
                return {"httpStatus": response.status}
            text = raw.decode("utf-8", errors="replace")
            try:
                payload = json.loads(text)
            except json.JSONDecodeError:
                payload = {"rawResponse": text}
            return {
                "httpStatus": response.status,
                "body": payload,
            }
    except HTTPError as exception:
        response_text = exception.read().decode(
            "utf-8",
            errors="replace",
        )
        try:
            error_body = json.loads(response_text)
        except json.JSONDecodeError:
            error_body = {"rawResponse": response_text}
        raise RuntimeError(
            json.dumps(
                {
                    "endpoint": call.url,
                    "httpStatus": exception.code,
                    "body": error_body,
                },
                ensure_ascii=False,
            )
        ) from exception
    except URLError as exception:
        raise RuntimeError(
            f"Endpoint request failed for {call.url}: {exception}"
        ) from exception


def _send_platform_notification(
    payload: dict[str, Any],
) -> None:
    # Notification delivery must not depend on any long-running control/media
    # action. This runs on dedicated notification threads and only hands events
    # to the durable Spring outbox.
    max_attempts = 4
    for attempt in range(1, max_attempts + 1):
        try:
            endpoint_request(
                HttpCall(
                    "POST",
                    (
                        f"{SPRING_BASE_URL}"
                        "/api/v1/notifications/events"
                    ),
                    payload,
                ),
                timeout_seconds=PRIORITY_REQUEST_TIMEOUT_SECONDS,
            )
            return
        except Exception as exception:
            if attempt >= max_attempts:
                log(
                    "notification callback failed after retries: "
                    f"{type(exception).__name__}: {exception}"
                )
                return
            log(
                "notification callback attempt failed; retrying. "
                f"attempt={attempt}/{max_attempts} "
                f"error={type(exception).__name__}: {exception}"
            )
            time.sleep(min(2 ** (attempt - 1), 4))


def post_platform_notification(
    payload: dict[str, Any],
) -> None:
    try:
        CONTROL_NOTIFICATION_EXECUTOR.submit(
            _send_platform_notification,
            payload,
        )
    except Exception as exception:
        # Notification enqueue failure is logged but never blocks/fails the
        # task that produced the event.
        log(
            "notification enqueue failed: "
            f"{type(exception).__name__}: {exception}"
        )


def post_control_task_notification(
    action: str,
    task_id: str,
    status: str,
    elapsed_seconds: float | None = None,
    message: str | None = None,
) -> None:
    post_platform_notification(
        {
            "notificationKind": "TASK",
            "sourceSystem": "control-agent",
            "taskId": task_id,
            "taskType": action,
            "taskStatus": status,
            "message": message,
            "elapsedSeconds": elapsed_seconds,
            "metadata": {},
        }
    )


def gridshare_request(
    method: str,
    path: str,
    body: Any | None = None,
    query: dict[str, Any] | None = None,
) -> Any:
    if not GRIDSHARE_API_KEY:
        raise RuntimeError(
            "GRIDSHARE_API_KEY is not configured"
        )

    data = None
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {GRIDSHARE_API_KEY}",
    }
    if body is not None:
        data = json.dumps(
            body,
            ensure_ascii=False,
        ).encode("utf-8")
        headers["Content-Type"] = "application/json"

    url = f"{GRIDSHARE_API_BASE}{path}"
    if query:
        url += "?" + urlencode(
            {
                key: value
                for key, value in query.items()
                if value is not None
            }
        )

    request = Request(
        url,
        data=data,
        headers=headers,
        method=method,
    )
    try:
        with urlopen(request, timeout=120) as response:
            raw = response.read()
            payload = (
                json.loads(raw.decode("utf-8"))
                if raw
                else {}
            )
            return {
                "httpStatus": response.status,
                "body": payload,
            }
    except HTTPError as exception:
        response_text = exception.read().decode(
            "utf-8",
            errors="replace",
        )
        try:
            error_body = json.loads(response_text)
        except json.JSONDecodeError:
            error_body = {"rawResponse": response_text}
        raise RuntimeError(
            json.dumps(
                {
                    "provider": "gridshare",
                    "path": path,
                    "httpStatus": exception.code,
                    "body": error_body,
                },
                ensure_ascii=False,
            )
        ) from exception
    except URLError as exception:
        raise RuntimeError(
            f"GridShare request failed: {exception}"
        ) from exception


def stop_gridshare_instance_with_retries(
    instance_id: str,
    max_attempts: int = 4,
) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return gridshare_request(
                "DELETE",
                f"/v1/instances/{instance_id}",
            )
        except Exception as exception:
            last_error = exception
            if attempt >= max_attempts:
                break
            time.sleep(min(2 ** (attempt - 1), 4))
    raise RuntimeError(
        "Failed to stop GridShare instance after retries: "
        f"{instance_id}: {last_error}"
    )


def finalize_gridshare_audio_preprocessing(
    *,
    instance_id: str,
    artifact_key: str,
    source_content_id: int,
    source_relative_path: str,
    remote_relative_path: str,
) -> dict[str, Any]:
    fetch_error: Exception | None = None
    fetch_result: dict[str, Any] | None = None

    # Paid GPU cleanup must not depend on a later chat/manual command. Retry
    # durable artifact retrieval briefly while the worker is still available.
    for attempt in range(1, 4):
        try:
            fetch_result = execute_gridshare_action(
                "gridshare.worker.fetch-artifacts",
                {
                    "instanceId": instance_id,
                    "artifactKey": artifact_key,
                },
            )
            fetch_error = None
            break
        except Exception as exception:
            fetch_error = exception
            if attempt < 3:
                time.sleep(10 * attempt)

    if fetch_result is None:
        # Cost safety wins after bounded retrieval retries. Do not leave a paid
        # worker running indefinitely because local artifact transfer failed.
        try:
            stop_gridshare_instance_with_retries(instance_id)
        except Exception:
            log(
                "automatic GPU stop also failed after artifact fetch failure. "
                f"instanceId={instance_id}"
            )
        raise RuntimeError(
            "GPU preprocessing completed but durable artifact retrieval failed "
            f"after retries: {fetch_error}"
        )

    # fetch-artifacts has already verified the local bundle and stopped the GPU.
    # Import is intentionally local-only from this point onward, so a busy media
    # worker can never extend paid GPU lifetime.
    import_result = execute_gridshare_action(
        "gridshare.worker.import-artifacts",
        {
            "artifactKey": artifact_key,
            "sourceContentId": source_content_id,
            "sourceRelativePath": source_relative_path,
            "remoteRelativePath": remote_relative_path,
        },
    )

    return {
        "fetch": fetch_result,
        "import": import_result,
        "gpuStopped": True,
    }


def required_instance_id(
    args: dict[str, Any],
) -> str:
    value = required_text(args, "instanceId")
    if "/" in value or "\\" in value or ".." in value:
        raise ValueError("Invalid GridShare instanceId")
    return value


def run_local_command(
    command: list[str],
    timeout_seconds: int | None = None,
) -> dict[str, Any]:
    timeout = timeout_seconds or REQUEST_TIMEOUT_SECONDS
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    payload = {
        "returnCode": result.returncode,
        "stdout": result.stdout[-20000:],
        "stderr": result.stderr[-20000:],
    }
    if result.returncode != 0:
        raise RuntimeError(
            json.dumps(
                {
                    "command": command[0],
                    **payload,
                },
                ensure_ascii=False,
            )
        )
    return payload


def gridshare_job_paths(
    instance_id: str,
    job_type: str,
    remote_relative_path: str | None = None,
) -> dict[str, Path]:
    if job_type not in {"bootstrap", "benchmark"}:
        raise ValueError("Unsupported GridShare job type")

    suffix = ""
    if remote_relative_path:
        suffix = "-" + hashlib.sha256(
            remote_relative_path.encode("utf-8")
        ).hexdigest()[:12]

    root = (STATE_DB.parent / "gridshare-jobs").resolve()
    root.mkdir(parents=True, exist_ok=True)
    stem = f"{job_type}-{instance_id}{suffix}"
    job_root = (root / stem).resolve()
    try:
        job_root.relative_to(root)
    except ValueError as exception:
        raise RuntimeError(
            "GridShare job state escapes the control-agent state root"
        ) from exception
    job_root.mkdir(parents=True, exist_ok=True)
    return {
        "root": job_root,
        "state": job_root / "state.json",
        "log": job_root / "job.log",
    }


def _write_gridshare_job_state(
    state_path: Path,
    payload: dict[str, Any],
) -> None:
    temporary = state_path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    temporary.replace(state_path)


def _read_gridshare_job_state(
    state_path: Path,
) -> dict[str, Any]:
    if not state_path.exists():
        return {}
    try:
        parsed = json.loads(
            state_path.read_text(
                encoding="utf-8",
                errors="replace",
            )
        )
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}


def _process_is_running(pid: int | None) -> bool:
    if not pid or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _infer_gridshare_job_stage(
    job_type: str,
    log_text: str,
) -> str:
    if job_type == "bootstrap":
        if '"status": "OK"' in log_text:
            return "CUDA_SMOKE_COMPLETE"
        if "[GRIDSHARE-BOOTSTRAP] complete" in log_text:
            return "GPU_SMOKE"
        if "[GRIDSHARE-BOOTSTRAP] verifying Python stack" in log_text:
            return "CUDA_STACK_VERIFY"
        if (
            "Installing collected packages:" in log_text
            or "Successfully installed" in log_text
            or "Downloading torch-" in log_text
        ):
            return "PYTHON_DEPENDENCIES"
        if (
            "Reading package lists" in log_text
            or "Setting up ffmpeg" in log_text
        ):
            return "SYSTEM_PACKAGES"
        return "STARTING"

    if "[GPU-BENCHMARK] analysis-proxy completed" in log_text:
        return "COMPLETE"
    if "[GPU-BENCHMARK] whisperx completed" in log_text:
        return "ANALYSIS_PROXY"
    if "[GPU-BENCHMARK] inspect completed" in log_text:
        return "WHISPERX"
    if "[GRIDSHARE-RUN] media worker ready" in log_text:
        return "INSPECT"
    return "STARTING"


def start_gridshare_background_job(
    command: list[str],
    *,
    instance_id: str,
    job_type: str,
    remote_relative_path: str | None = None,
    notification_action: str | None = None,
    notification_task_id: str | None = None,
    finalization: dict[str, Any] | None = None,
) -> dict[str, Any]:
    paths = gridshare_job_paths(
        instance_id,
        job_type,
        remote_relative_path,
    )
    state_path = paths["state"]
    log_path = paths["log"]

    prior = _read_gridshare_job_state(state_path)
    prior_pid = prior.get("localProcessPid")
    if isinstance(prior_pid, int) and _process_is_running(prior_pid):
        return {
            **prior,
            "status": "ALREADY_RUNNING",
            "logPath": str(log_path),
        }

    log_handle = log_path.open("ab", buffering=0)
    process = subprocess.Popen(
        command,
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
    )
    started_at = time.time()
    state = {
        "status": "RUNNING",
        "jobType": job_type,
        "instanceId": instance_id,
        "remoteRelativePath": remote_relative_path,
        "localProcessPid": process.pid,
        "startedAtEpoch": started_at,
        "completedAtEpoch": None,
        "returnCode": None,
        "logPath": str(log_path),
        "notificationAction": notification_action,
        "notificationTaskId": notification_task_id,
        "finalization": finalization,
        "finalizationStatus": None,
    }
    _write_gridshare_job_state(
        state_path,
        state,
    )

    def wait_for_completion() -> None:
        return_code = process.wait()
        try:
            log_handle.flush()
        finally:
            log_handle.close()

        latest = _read_gridshare_job_state(
            state_path
        )
        elapsed_seconds = max(
            0.0,
            time.time() - float(
                latest.get("startedAtEpoch") or started_at
            ),
        )

        if return_code != 0:
            latest.update(
                {
                    "status": "FAILED",
                    "returnCode": return_code,
                    "completedAtEpoch": time.time(),
                    "finalizationStatus": "NOT_RUN",
                }
            )
            _write_gridshare_job_state(
                state_path,
                latest,
            )
            if job_type in {"bootstrap", "benchmark"}:
                try:
                    stop_gridshare_instance_with_retries(
                        instance_id
                    )
                except Exception as exception:
                    log(
                        "failed to stop GPU after background job failure. "
                        f"instanceId={instance_id} error={exception}"
                    )
            if notification_action and notification_task_id:
                post_control_task_notification(
                    notification_action,
                    notification_task_id,
                    "FAILED",
                    round(elapsed_seconds, 3),
                    (
                        "GPU background task failed; paid worker stop was "
                        "attempted automatically."
                    ),
                )
            return

        finalization_result = None
        if job_type == "benchmark" and finalization:
            latest.update(
                {
                    "status": "FINALIZING",
                    "returnCode": return_code,
                    "finalizationStatus": "RUNNING",
                }
            )
            _write_gridshare_job_state(
                state_path,
                latest,
            )
            try:
                finalization_result = (
                    finalize_gridshare_audio_preprocessing(
                        instance_id=instance_id,
                        artifact_key=str(
                            finalization["artifactKey"]
                        ),
                        source_content_id=int(
                            finalization["sourceContentId"]
                        ),
                        source_relative_path=str(
                            finalization["sourceRelativePath"]
                        ),
                        remote_relative_path=str(
                            remote_relative_path
                        ),
                    )
                )
            except Exception as exception:
                latest = _read_gridshare_job_state(
                    state_path
                )
                latest.update(
                    {
                        "status": "FAILED",
                        "returnCode": return_code,
                        "completedAtEpoch": time.time(),
                        "finalizationStatus": "FAILED",
                        "finalizationError": str(exception),
                    }
                )
                _write_gridshare_job_state(
                    state_path,
                    latest,
                )
                if notification_action and notification_task_id:
                    post_control_task_notification(
                        notification_action,
                        notification_task_id,
                        "FAILED",
                        round(
                            max(
                                0.0,
                                time.time()
                                - float(
                                    latest.get("startedAtEpoch")
                                    or started_at
                                ),
                            ),
                            3,
                        ),
                        str(exception)[:180],
                    )
                return

        latest = _read_gridshare_job_state(
            state_path
        )
        latest.update(
            {
                "status": "COMPLETED",
                "returnCode": return_code,
                "completedAtEpoch": time.time(),
                "finalizationStatus": (
                    "COMPLETED"
                    if finalization_result is not None
                    else "NOT_REQUIRED"
                ),
                "finalizationResult": finalization_result,
            }
        )
        _write_gridshare_job_state(
            state_path,
            latest,
        )

        if notification_action and notification_task_id:
            message = None
            if job_type == "benchmark" and finalization_result is not None:
                message = (
                    "GPU preprocessing finished, artifacts were verified/"
                    "imported locally, and the paid GPU was stopped."
                )
            post_control_task_notification(
                notification_action,
                notification_task_id,
                "COMPLETED",
                round(
                    max(
                        0.0,
                        time.time()
                        - float(
                            latest.get("startedAtEpoch")
                            or started_at
                        ),
                    ),
                    3,
                ),
                message,
            )

    threading.Thread(
        target=wait_for_completion,
        name=(
            f"gridshare-{job_type}-"
            f"{instance_id[:8]}"
        ),
        daemon=True,
    ).start()

    return state


def _read_gridshare_job_log(
    log_path: Path,
    max_chars: int = 20000,
) -> tuple[str, int, float | None]:
    if not log_path.exists():
        return "", 0, None
    size = log_path.stat().st_size
    modified = log_path.stat().st_mtime
    with log_path.open(
        "rb",
    ) as handle:
        if size > max_chars:
            handle.seek(-max_chars, os.SEEK_END)
        raw = handle.read()
    return (
        raw.decode("utf-8", errors="replace"),
        size,
        modified,
    )


def gridshare_remote_observation(
    instance_body: dict[str, Any],
) -> dict[str, Any]:
    ssh_args, ssh_target = ssh_base_args(
        instance_body
    )

    gpu_result = run_local_command(
        [
            *ssh_args,
            ssh_target,
            (
                "nvidia-smi --query-gpu="
                "name,memory.total,memory.used,"
                "utilization.gpu,temperature.gpu,power.draw "
                "--format=csv,noheader,nounits"
            ),
        ],
        timeout_seconds=60,
    )
    gpu_line = gpu_result["stdout"].strip().splitlines()
    gpu: dict[str, Any] | None = None
    if gpu_line:
        values = [
            item.strip()
            for item in gpu_line[0].split(",")
        ]
        if len(values) >= 6:
            gpu = {
                "name": values[0],
                "memoryTotalMiB": values[1],
                "memoryUsedMiB": values[2],
                "utilizationPercent": values[3],
                "temperatureC": values[4],
                "powerDrawW": values[5],
            }

    compute_result = run_local_command(
        [
            *ssh_args,
            ssh_target,
            (
                "nvidia-smi --query-compute-apps="
                "pid,process_name,used_gpu_memory "
                "--format=csv,noheader,nounits || true"
            ),
        ],
        timeout_seconds=60,
    )
    compute_processes = [
        line.strip()
        for line in compute_result["stdout"].splitlines()
        if line.strip()
    ]

    artifact_result = run_local_command(
        [
            *ssh_args,
            ssh_target,
            (
                "find /workspace/benchmarks "
                "/workspace/analysis-proxy "
                "-type f -printf '%s\\n' "
                "2>/dev/null || true"
            ),
        ],
        timeout_seconds=60,
    )
    sizes = []
    for line in artifact_result["stdout"].splitlines():
        value = line.strip()
        if value.isdigit():
            sizes.append(int(value))

    return {
        "gpu": gpu,
        "computeProcesses": compute_processes,
        "artifactFileCount": len(sizes),
        "artifactBytes": sum(sizes),
    }


def gridshare_observable_job_status(
    instance_id: str,
    job_type: str,
    remote_relative_path: str | None = None,
) -> dict[str, Any]:
    paths = gridshare_job_paths(
        instance_id,
        job_type,
        remote_relative_path,
    )
    state = _read_gridshare_job_state(
        paths["state"]
    )
    log_text, log_size, log_modified = (
        _read_gridshare_job_log(
            paths["log"]
        )
    )
    pid = state.get("localProcessPid")
    process_running = (
        isinstance(pid, int)
        and _process_is_running(pid)
    )
    now = time.time()
    started_at = state.get("startedAtEpoch")
    elapsed = (
        max(0.0, now - float(started_at))
        if isinstance(started_at, (int, float))
        else None
    )
    log_age = (
        max(0.0, now - log_modified)
        if log_modified is not None
        else None
    )

    instance_body = gridshare_instance_body(
        instance_id
    )
    instance_status = str(
        instance_body.get("status") or ""
    ).lower()
    remote = {
        "gpu": None,
        "computeProcesses": [],
        "artifactFileCount": 0,
        "artifactBytes": 0,
    }
    remote_error = None
    if instance_status == "running":
        try:
            remote = gridshare_remote_observation(
                instance_body
            )
        except Exception as exception:
            remote_error = str(exception)

    gpu_utilization = 0
    gpu = remote.get("gpu")
    if isinstance(gpu, dict):
        try:
            gpu_utilization = int(
                str(
                    gpu.get(
                        "utilizationPercent",
                        "0",
                    )
                ).strip()
            )
        except ValueError:
            gpu_utilization = 0

    stage = _infer_gridshare_job_stage(
        job_type,
        log_text,
    )
    current_status = str(
        state.get("status") or "NOT_STARTED"
    )
    if current_status == "RUNNING" and not process_running:
        current_status = "UNKNOWN_EXIT"

    stall_suspected = bool(
        current_status == "RUNNING"
        and elapsed is not None
        and elapsed >= 120
        and log_age is not None
        and log_age >= 180
        and gpu_utilization <= 0
    )

    meaningful_progress = bool(
        current_status == "COMPLETED"
        or gpu_utilization > 0
        or log_size > 0
        or int(remote.get("artifactBytes") or 0) > 0
    )

    return {
        **state,
        "status": current_status,
        "instanceStatus": instance_status,
        "localProcessRunning": process_running,
        "stage": stage,
        "elapsedSeconds": (
            round(elapsed, 3)
            if elapsed is not None
            else None
        ),
        "logSizeBytes": log_size,
        "logAgeSeconds": (
            round(log_age, 3)
            if log_age is not None
            else None
        ),
        "logTail": log_text.splitlines()[-120:],
        "gpu": remote.get("gpu"),
        "computeProcesses": remote.get(
            "computeProcesses"
        ),
        "artifactFileCount": remote.get(
            "artifactFileCount"
        ),
        "artifactBytes": remote.get(
            "artifactBytes"
        ),
        "remoteObservationError": remote_error,
        "meaningfulProgress": meaningful_progress,
        "stallSuspected": stall_suspected,
        "recommendedAction": (
            "STOP_INSTANCE"
            if stall_suspected
            else None
        ),
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)
    return digest.hexdigest()


def validated_local_episode_path(
    relative_path: str,
) -> Path:
    candidate = (
        LOCAL_MEDIA_ROOT
        / relative_path
    ).resolve()
    try:
        candidate.relative_to(
            LOCAL_MEDIA_ROOT
        )
    except ValueError as exception:
        raise ValueError(
            "Episode path escapes local media root"
        ) from exception

    if not candidate.is_file():
        raise FileNotFoundError(
            f"Episode file does not exist: {relative_path}"
        )

    if candidate.suffix.lower() not in {
        ".mkv",
        ".mp4",
        ".mov",
        ".webm",
    }:
        raise ValueError(
            "Unsupported episode media type"
        )
    return candidate


def validated_analysis_proxy_path(
    proxy_file_name: str,
) -> Path:
    if Path(proxy_file_name).name != proxy_file_name:
        raise ValueError(
            "proxyFileName must be a single safe filename"
        )
    candidate = (ANALYSIS_PROXY_ROOT / proxy_file_name).resolve()
    try:
        candidate.relative_to(ANALYSIS_PROXY_ROOT)
    except ValueError as exception:
        raise ValueError(
            "Analysis proxy path escapes approved root"
        ) from exception
    if not candidate.is_file():
        raise FileNotFoundError(
            f"Analysis proxy does not exist: {proxy_file_name}"
        )
    if candidate.suffix.lower() not in {
        ".mkv",
        ".mp4",
        ".mov",
        ".webm",
    }:
        raise ValueError(
            "Unsupported analysis proxy media type"
        )
    return candidate


def gridshare_instance_body(
    instance_id: str,
) -> dict[str, Any]:
    result = gridshare_request(
        "GET",
        f"/v1/instances/{instance_id}",
    )
    body = result.get("body")
    if not isinstance(body, dict):
        raise RuntimeError(
            "GridShare instance response was not an object"
        )
    return body


def wait_for_gridshare_running(
    instance_id: str,
    max_wait_seconds: int = 900,
) -> dict[str, Any]:
    deadline = time.monotonic() + max_wait_seconds
    last_body: dict[str, Any] | None = None

    while time.monotonic() < deadline:
        body = gridshare_instance_body(
            instance_id
        )
        last_body = body
        status = str(
            body.get("status") or ""
        ).lower()
        if status == "running":
            return body
        if status in {
            "stopped",
            "failed",
            "error",
            "terminated",
        }:
            raise RuntimeError(
                "GridShare instance became unavailable "
                f"while waiting: {status}"
            )
        time.sleep(5)

    raise RuntimeError(
        "Timed out waiting for GridShare instance "
        f"to run. Last state: {last_body}"
    )


def gridshare_ssh_target(
    instance_body: dict[str, Any],
) -> tuple[str, int, str]:
    ssh = instance_body.get("ssh")
    if not isinstance(ssh, dict):
        raise RuntimeError(
            "GridShare instance has no SSH metadata"
        )

    host = str(
        ssh.get("host") or ""
    ).strip()
    user = str(
        ssh.get("user") or "root"
    ).strip()
    try:
        port = int(ssh.get("port"))
    except (TypeError, ValueError) as exception:
        raise RuntimeError(
            "GridShare SSH port is missing"
        ) from exception

    if host != "relay.gridshare.in":
        raise RuntimeError(
            "Unexpected GridShare SSH host"
        )
    if user != "root":
        raise RuntimeError(
            "Unexpected GridShare SSH user"
        )
    if port < 1 or port > 65535:
        raise RuntimeError(
            "Invalid GridShare SSH port"
        )

    if not SSH_KEY_PATH.is_file():
        raise RuntimeError(
            f"SSH private key is not mounted: {SSH_KEY_PATH}"
        )
    return host, port, user


def ensure_gridshare_ssh_keypair() -> tuple[Path, Path]:
    state_root = STATE_DB.parent.resolve()
    state_root.mkdir(parents=True, exist_ok=True)

    private_key = (
        state_root / "gridshare_automation_id_ed25519"
    ).resolve()
    public_key = Path(str(private_key) + ".pub").resolve()

    for candidate in (private_key, public_key):
        try:
            candidate.relative_to(state_root)
        except ValueError as exception:
            raise RuntimeError(
                "GridShare automation SSH key escapes the control-agent state root"
            ) from exception

    if not private_key.is_file() or not public_key.is_file():
        private_key.unlink(missing_ok=True)
        public_key.unlink(missing_ok=True)
        run_local_command(
            [
                "ssh-keygen",
                "-q",
                "-t",
                "ed25519",
                "-N",
                "",
                "-C",
                "content-platform-gridshare",
                "-f",
                str(private_key),
            ]
        )

    if not private_key.is_file() or not public_key.is_file():
        raise RuntimeError(
            "GridShare automation SSH keypair was not created"
        )

    os.chmod(private_key, 0o600)
    os.chmod(public_key, 0o644)

    public_text = public_key.read_text(
        encoding="utf-8",
    ).strip()
    if not public_text.startswith("ssh-ed25519 "):
        raise RuntimeError(
            "GridShare automation public key is not ED25519"
        )

    return private_key, public_key


def prepared_ssh_key_path() -> Path:
    private_key, _ = ensure_gridshare_ssh_keypair()
    return private_key


def derived_ssh_public_key() -> str:
    _, public_key = ensure_gridshare_ssh_keypair()
    return public_key.read_text(
        encoding="utf-8",
    ).strip()


def gridshare_known_hosts_path(
    instance_body: dict[str, Any],
) -> Path:
    instance_id = str(
        instance_body.get("id") or ""
    ).strip()
    allowed = (
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "0123456789-_"
    )
    if (
        not instance_id
        or any(char not in allowed for char in instance_id)
    ):
        raise RuntimeError(
            "GridShare instance id is invalid for known-hosts isolation"
        )

    state_root = STATE_DB.parent.resolve()
    state_root.mkdir(parents=True, exist_ok=True)
    known_hosts = (
        state_root
        / f"gridshare_known_hosts_{instance_id}"
    ).resolve()
    try:
        known_hosts.relative_to(state_root)
    except ValueError as exception:
        raise RuntimeError(
            "GridShare known-hosts file escapes the control-agent state root"
        ) from exception
    return known_hosts


def ssh_base_args(
    instance_body: dict[str, Any],
) -> tuple[list[str], str]:
    host, port, user = gridshare_ssh_target(
        instance_body
    )
    key_path = prepared_ssh_key_path()
    known_hosts = gridshare_known_hosts_path(
        instance_body
    )
    common = [
        "-i",
        str(key_path),
        "-o",
        "BatchMode=yes",
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        f"UserKnownHostsFile={known_hosts}",
        "-o",
        "ConnectTimeout=20",
    ]
    ssh_args = [
        "ssh",
        "-p",
        str(port),
        *common,
    ]
    return ssh_args, f"{user}@{host}"


def scp_base_args(
    instance_body: dict[str, Any],
) -> tuple[list[str], str]:
    host, port, user = gridshare_ssh_target(
        instance_body
    )
    key_path = prepared_ssh_key_path()
    known_hosts = gridshare_known_hosts_path(
        instance_body
    )
    common = [
        "-i",
        str(key_path),
        "-o",
        "BatchMode=yes",
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        f"UserKnownHostsFile={known_hosts}",
        "-o",
        "ConnectTimeout=20",
    ]
    scp_args = [
        "scp",
        "-P",
        str(port),
        *common,
    ]
    return scp_args, f"{user}@{host}"


def repo_file_json(path: str, ref: str | None) -> Any:
    normalized_path = path.strip().lstrip("/")
    if not normalized_path or ".." in Path(normalized_path).parts:
        raise ValueError("Invalid repository file path")

    encoded_path = quote(normalized_path, safe="/")
    payload = github_request(
        "GET",
        f"/repos/{GITHUB_REPOSITORY}/contents/{encoded_path}",
        query={"ref": ref or GITHUB_REF},
    )

    download_url = payload.get("download_url")
    if not download_url:
        raise RuntimeError(
            f"GitHub file has no download_url: {path}"
        )

    request = Request(
        download_url,
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "User-Agent": "content-platform-control-agent/1.0",
        },
        method="GET",
    )
    with urlopen(
        request,
        timeout=REQUEST_TIMEOUT_SECONDS,
    ) as response:
        raw = response.read()

    return json.loads(raw.decode("utf-8"))


def required_int(args: dict[str, Any], key: str) -> int:
    value = args.get(key)
    if isinstance(value, bool):
        raise ValueError(f"{key} must be an integer")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exception:
        raise ValueError(
            f"{key} must be an integer"
        ) from exception
    if parsed <= 0:
        raise ValueError(f"{key} must be positive")
    return parsed


def required_text(args: dict[str, Any], key: str) -> str:
    value = args.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} is required")
    return value.strip()


def required_review_artifact_type(
    args: dict[str, Any],
) -> str:
    artifact_type = required_text(
        args,
        "artifactType",
    ).upper()
    if artifact_type not in {
        "ANALYSIS_PROXY",
        "GENERATED_VIDEO",
        "FINISH_BENCHMARK",
        "FINISH_MASTER",
    }:
        raise ValueError(
            "artifactType must be ANALYSIS_PROXY, GENERATED_VIDEO, FINISH_BENCHMARK, or FINISH_MASTER"
        )
    return artifact_type


def execute_gridshare_action(
    action: str,
    args: dict[str, Any],
) -> Any:
    if action == "gridshare.anime6b-fullshort":
        from gpu_anime6b_fullshort import trial
        return trial(args, sys.modules[__name__])

    if action == "gridshare.anime6b-fullshort-status":
        from gpu_anime6b_fullshort import status
        return {"httpStatus": 200, "body": status(sys.modules[__name__])}

    if action == "gridshare.esrgan-trial":
        from gpu_esrgan_trial import run_trial
        return run_trial(args, sys.modules[__name__])

    if action == "gridshare.esrgan-trial-status":
        from gpu_esrgan_trial import read_status
        return {"httpStatus": 200, "body": read_status(sys.modules[__name__])}

    if action == "gridshare.esrgan-trial-artifact":
        from gpu_esrgan_trial import read_trial_artifact
        label = required_text(args, "label")
        return {"httpStatus": 200,
                "body": read_trial_artifact(sys.modules[__name__], label)}

    if action == "gridshare.account":
        return gridshare_request(
            "GET",
            "/buyers/me",
        )

    if action == "gridshare.instances":
        return gridshare_request(
            "GET",
            "/v1/instances/",
        )

    if action == "gridshare.gpus":
        min_vram_gb = args.get("minVramGb")
        city = args.get("city")
        available_only = bool(
            args.get("availableOnly", True)
        )

        query: dict[str, Any] = {
            "available_only": (
                "true"
                if available_only
                else None
            ),
        }
        if min_vram_gb is not None:
            parsed_vram = float(min_vram_gb)
            if parsed_vram < 0:
                raise ValueError(
                    "minVramGb must be non-negative"
                )
            if parsed_vram > 0:
                query["min_vram_gb"] = parsed_vram

        if city is not None:
            city_text = str(city).strip()
            if city_text:
                query["city"] = city_text

        return gridshare_request(
            "GET",
            "/nodes/marketplace",
            query=query,
        )

    if action == "gridshare.instance.status":
        instance_id = required_instance_id(args)
        return gridshare_request(
            "GET",
            f"/v1/instances/{instance_id}",
        )

    if action == "gridshare.instance.stop":
        instance_id = required_instance_id(args)
        return stop_gridshare_instance_with_retries(
            instance_id
        )

    if action == "gridshare.worker.bootstrap-status":
        instance_id = required_instance_id(args)
        return {
            "httpStatus": 200,
            "body": gridshare_observable_job_status(
                instance_id,
                "bootstrap",
            ),
        }

    if action == "gridshare.worker.bootstrap-start":
        instance_id = required_instance_id(args)
        max_wait_seconds = int(
            args.get("maxWaitSeconds", 900)
        )
        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=max_wait_seconds,
        )

        required_paths = [
            REPO_MEDIA_WORKER_ROOT / "app",
            REPO_MEDIA_WORKER_ROOT / "requirements.gpu.txt",
            REPO_MEDIA_WORKER_ROOT / "gpu-smoke.py",
            REPO_MEDIA_WORKER_ROOT / "gpu-benchmark.py",
            REPO_MEDIA_WORKER_ROOT / "gridshare-bootstrap.sh",
            REPO_MEDIA_WORKER_ROOT / "gridshare-run-benchmark.sh",
        ]
        missing = [
            str(path)
            for path in required_paths
            if not path.exists()
        ]
        if missing:
            raise RuntimeError(
                "Required GPU worker files are missing: "
                + ", ".join(missing)
            )

        ssh_args, ssh_target = ssh_base_args(
            instance_body
        )
        scp_args, scp_target = scp_base_args(
            instance_body
        )
        remote_root = (
            "/workspace/content-platform-media-worker"
        )

        mkdir_result = run_local_command(
            [
                *ssh_args,
                ssh_target,
                (
                    "mkdir -p "
                    + shlex.quote(remote_root)
                ),
            ]
        )
        upload_result = run_local_command(
            [
                *scp_args,
                "-r",
                *[
                    str(path)
                    for path in required_paths
                ],
                (
                    f"{scp_target}:"
                    f"{remote_root}/"
                ),
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                1800,
            ),
        )
        bootstrap_command = (
            "sed -i 's/\\r$//' "
            + shlex.quote(
                f"{remote_root}/gridshare-bootstrap.sh"
            )
            + " "
            + shlex.quote(
                f"{remote_root}/gridshare-run-benchmark.sh"
            )
            + " && chmod +x "
            + shlex.quote(
                f"{remote_root}/gridshare-bootstrap.sh"
            )
            + " "
            + shlex.quote(
                f"{remote_root}/gridshare-run-benchmark.sh"
            )
            + " && "
            + shlex.quote(
                f"{remote_root}/gridshare-bootstrap.sh"
            )
            + " && source "
            + shlex.quote(
                f"{remote_root}/gridshare-runtime.env"
            )
            + " && python "
            + shlex.quote(
                f"{remote_root}/gpu-smoke.py"
            )
        )
        job = start_gridshare_background_job(
            [
                *ssh_args,
                ssh_target,
                bootstrap_command,
            ],
            instance_id=instance_id,
            job_type="bootstrap",
            notification_action="gridshare.worker.bootstrap-start",
            notification_task_id=(
                str(args.get("_taskNotificationId") or "").strip()
                or None
            ),
        )
        return {
            "httpStatus": 202,
            "body": {
                "status": "BOOTSTRAP_STARTED",
                "instanceId": instance_id,
                "nodeId": instance_body.get("node_id"),
                "mkdir": mkdir_result,
                "upload": upload_result,
                "job": job,
            },
        }

    if action == "gridshare.worker.bootstrap":
        instance_id = required_instance_id(args)
        max_wait_seconds = int(
            args.get("maxWaitSeconds", 900)
        )
        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=max_wait_seconds,
        )

        required_paths = [
            REPO_MEDIA_WORKER_ROOT / "app",
            REPO_MEDIA_WORKER_ROOT / "requirements.gpu.txt",
            REPO_MEDIA_WORKER_ROOT / "gpu-smoke.py",
            REPO_MEDIA_WORKER_ROOT / "gpu-benchmark.py",
            REPO_MEDIA_WORKER_ROOT / "gridshare-bootstrap.sh",
            REPO_MEDIA_WORKER_ROOT / "gridshare-run-benchmark.sh",
        ]
        missing = [
            str(path)
            for path in required_paths
            if not path.exists()
        ]
        if missing:
            raise RuntimeError(
                "Required GPU worker files are missing: "
                + ", ".join(missing)
            )

        ssh_args, ssh_target = ssh_base_args(
            instance_body
        )
        scp_args, scp_target = scp_base_args(
            instance_body
        )
        remote_root = (
            "/workspace/content-platform-media-worker"
        )

        mkdir_result = run_local_command(
            [
                *ssh_args,
                ssh_target,
                (
                    "mkdir -p "
                    + shlex.quote(remote_root)
                ),
            ]
        )

        upload_result = run_local_command(
            [
                *scp_args,
                "-r",
                *[
                    str(path)
                    for path in required_paths
                ],
                (
                    f"{scp_target}:"
                    f"{remote_root}/"
                ),
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                1800,
            ),
        )

        bootstrap_command = (
            "sed -i 's/\\r$//' "
            + shlex.quote(
                f"{remote_root}/gridshare-bootstrap.sh"
            )
            + " "
            + shlex.quote(
                f"{remote_root}/gridshare-run-benchmark.sh"
            )
            + " && chmod +x "
            + shlex.quote(
                f"{remote_root}/gridshare-bootstrap.sh"
            )
            + " "
            + shlex.quote(
                f"{remote_root}/gridshare-run-benchmark.sh"
            )
            + " && "
            + shlex.quote(
                f"{remote_root}/gridshare-bootstrap.sh"
            )
            + " && source "
            + shlex.quote(
                f"{remote_root}/gridshare-runtime.env"
            )
            + " && python "
            + shlex.quote(
                f"{remote_root}/gpu-smoke.py"
            )
        )
        bootstrap_result = run_local_command(
            [
                *ssh_args,
                ssh_target,
                bootstrap_command,
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                3600,
            ),
        )

        return {
            "httpStatus": 200,
            "body": {
                "status": "BOOTSTRAPPED",
                "instanceId": instance_id,
                "nodeId": instance_body.get("node_id"),
                "mkdir": mkdir_result,
                "upload": upload_result,
                "smoke": bootstrap_result,
            },
        }

    if action == "gridshare.worker.upload-analysis-proxy":
        instance_id = required_instance_id(args)
        proxy_file_name = required_text(
            args,
            "proxyFileName",
        )
        local_path = validated_analysis_proxy_path(
            proxy_file_name
        )
        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=int(
                args.get("maxWaitSeconds", 900)
            ),
        )

        local_hash = sha256_file(local_path)
        remote_name = (
            local_hash[:16]
            + local_path.suffix.lower()
        )
        remote_path = (
            f"/workspace/local-media/{remote_name}"
        )

        ssh_args, ssh_target = ssh_base_args(
            instance_body
        )
        scp_args, scp_target = scp_base_args(
            instance_body
        )

        run_local_command(
            [
                *ssh_args,
                ssh_target,
                "mkdir -p /workspace/local-media",
            ]
        )
        upload_result = run_local_command(
            [
                *scp_args,
                str(local_path),
                f"{scp_target}:{remote_path}",
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                3600,
            ),
        )

        remote_hash_result = run_local_command(
            [
                *ssh_args,
                ssh_target,
                "sha256sum " + shlex.quote(remote_path),
            ]
        )
        remote_hash = (
            remote_hash_result["stdout"]
            .strip()
            .split()[0]
        )
        if remote_hash != local_hash:
            raise RuntimeError(
                "Uploaded analysis proxy SHA-256 mismatch"
            )

        return {
            "httpStatus": 200,
            "body": {
                "status": "ANALYSIS_PROXY_UPLOADED",
                "instanceId": instance_id,
                "proxyFileName": proxy_file_name,
                "remoteRelativePath": remote_name,
                "remotePath": remote_path,
                "sizeBytes": local_path.stat().st_size,
                "sha256": local_hash,
                "upload": upload_result,
            },
        }

    if action == "gridshare.worker.upload-episode":
        instance_id = required_instance_id(args)
        relative_path = required_text(
            args,
            "relativePath",
        )
        local_path = validated_local_episode_path(
            relative_path
        )
        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=int(
                args.get("maxWaitSeconds", 900)
            ),
        )

        local_hash = sha256_file(local_path)
        remote_name = (
            local_hash[:16]
            + local_path.suffix.lower()
        )
        remote_relative_path = remote_name
        remote_path = (
            f"/workspace/local-media/{remote_name}"
        )

        ssh_args, ssh_target = ssh_base_args(
            instance_body
        )
        scp_args, scp_target = scp_base_args(
            instance_body
        )

        run_local_command(
            [
                *ssh_args,
                ssh_target,
                "mkdir -p /workspace/local-media",
            ]
        )
        upload_result = run_local_command(
            [
                *scp_args,
                str(local_path),
                (
                    f"{scp_target}:"
                    f"{remote_path}"
                ),
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                7200,
            ),
        )

        remote_hash_result = run_local_command(
            [
                *ssh_args,
                ssh_target,
                (
                    "sha256sum "
                    + shlex.quote(remote_path)
                ),
            ]
        )
        remote_hash = (
            remote_hash_result["stdout"]
            .strip()
            .split()[0]
        )
        if remote_hash != local_hash:
            raise RuntimeError(
                "Uploaded episode SHA-256 mismatch"
            )

        return {
            "httpStatus": 200,
            "body": {
                "status": "UPLOADED",
                "instanceId": instance_id,
                "sourceRelativePath": relative_path,
                "remoteRelativePath": (
                    remote_relative_path
                ),
                "remotePath": remote_path,
                "sizeBytes": local_path.stat().st_size,
                "sha256": local_hash,
                "upload": upload_result,
            },
        }

    if action == "gridshare.worker.benchmark-status":
        instance_id = required_instance_id(args)
        remote_relative_path = required_text(
            args,
            "remoteRelativePath",
        )
        return {
            "httpStatus": 200,
            "body": gridshare_observable_job_status(
                instance_id,
                "benchmark",
                remote_relative_path,
            ),
        }

    if action == "gridshare.worker.benchmark-start":
        instance_id = required_instance_id(args)
        remote_relative_path = required_text(
            args,
            "remoteRelativePath",
        )
        if (
            "/" in remote_relative_path
            or "\\" in remote_relative_path
            or ".." in remote_relative_path
        ):
            raise ValueError(
                "remoteRelativePath must be a single safe filename"
            )
        if Path(
            remote_relative_path
        ).suffix.lower() not in {
            ".mkv",
            ".mp4",
            ".mov",
            ".webm",
        }:
            raise ValueError(
                "Unsupported remote episode media type"
            )

        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=int(
                args.get("maxWaitSeconds", 900)
            ),
        )
        ssh_args, ssh_target = ssh_base_args(
            instance_body
        )
        command = (
            "/workspace/content-platform-media-worker/"
            "gridshare-run-benchmark.sh "
            + shlex.quote(remote_relative_path)
        )
        source_content_id = required_int(
            args,
            "sourceContentId",
        )
        source_relative_path = required_text(
            args,
            "sourceRelativePath",
        )
        artifact_key = str(
            args.get("artifactKey") or instance_id
        ).strip()
        if (
            not artifact_key
            or ".." in artifact_key
            or any(
                char not in (
                    "abcdefghijklmnopqrstuvwxyz"
                    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                    "0123456789-_."
                )
                for char in artifact_key
            )
        ):
            raise ValueError(
                "artifactKey contains unsupported characters"
            )

        job = start_gridshare_background_job(
            [
                *ssh_args,
                ssh_target,
                command,
            ],
            instance_id=instance_id,
            job_type="benchmark",
            remote_relative_path=remote_relative_path,
            notification_action="gridshare.worker.benchmark-start",
            notification_task_id=(
                str(args.get("_taskNotificationId") or "").strip()
                or None
            ),
            finalization={
                "artifactKey": artifact_key,
                "sourceContentId": source_content_id,
                "sourceRelativePath": source_relative_path,
            },
        )
        return {
            "httpStatus": 202,
            "body": {
                "status": "BENCHMARK_STARTED",
                "instanceId": instance_id,
                "remoteRelativePath": (
                    remote_relative_path
                ),
                "job": job,
            },
        }

    if action == "gridshare.worker.benchmark":
        instance_id = required_instance_id(args)
        remote_relative_path = required_text(
            args,
            "remoteRelativePath",
        )
        if (
            "/" in remote_relative_path
            or "\\" in remote_relative_path
            or ".." in remote_relative_path
        ):
            raise ValueError(
                "remoteRelativePath must be a single safe filename"
            )
        if Path(
            remote_relative_path
        ).suffix.lower() not in {
            ".mkv",
            ".mp4",
            ".mov",
            ".webm",
        }:
            raise ValueError(
                "Unsupported remote episode media type"
            )

        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=int(
                args.get("maxWaitSeconds", 900)
            ),
        )
        ssh_args, ssh_target = ssh_base_args(
            instance_body
        )
        command = (
            "/workspace/content-platform-media-worker/"
            "gridshare-run-benchmark.sh "
            + shlex.quote(remote_relative_path)
        )
        benchmark_result = run_local_command(
            [
                *ssh_args,
                ssh_target,
                command,
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                14400,
            ),
        )
        return {
            "httpStatus": 200,
            "body": {
                "status": "BENCHMARK_COMPLETED",
                "instanceId": instance_id,
                "remoteRelativePath": (
                    remote_relative_path
                ),
                "result": benchmark_result,
            },
        }

    if action == "gridshare.worker.import-artifacts":
        artifact_key = required_text(args, "artifactKey")
        source_content_id = required_int(args, "sourceContentId")
        source_relative_path = required_text(args, "sourceRelativePath")
        remote_relative_path = required_text(args, "remoteRelativePath")

        artifact_root = (CLOUD_ARTIFACT_ROOT / artifact_key).resolve()
        try:
            artifact_root.relative_to(CLOUD_ARTIFACT_ROOT)
        except ValueError as exception:
            raise ValueError(
                "Artifact path escapes cloud artifact root"
            ) from exception
        if not artifact_root.is_dir():
            raise FileNotFoundError(
                f"Fetched artifact bundle does not exist: {artifact_key}"
            )

        summaries = []
        for summary_path in artifact_root.rglob("*-summary.json"):
            try:
                parsed = json.loads(
                    summary_path.read_text(encoding="utf-8")
                )
            except Exception:
                continue
            if str(parsed.get("episode") or "") == remote_relative_path:
                summaries.append((summary_path, parsed))

        if not summaries:
            raise RuntimeError(
                "No benchmark summary matched the requested remote episode"
            )
        summaries.sort(
            key=lambda item: item[0].stat().st_mtime_ns,
            reverse=True,
        )
        summary_path, summary = summaries[0]

        whisper_stage = (
            (summary.get("stages") or {}).get("whisperx") or {}
        )
        transcript_remote = str(
            whisper_stage.get("transcriptFile") or ""
        ).strip()
        if not transcript_remote:
            raise RuntimeError(
                "Benchmark summary omitted transcriptFile"
            )
        transcript_name = Path(transcript_remote).name
        transcript_matches = list(
            artifact_root.rglob(transcript_name)
        )
        if not transcript_matches:
            raise RuntimeError(
                "Fetched transcript artifact was not found"
            )
        transcript = json.loads(
            transcript_matches[0].read_text(encoding="utf-8")
        )

        inspection_result = endpoint_request(
            HttpCall(
                "POST",
                (
                    f"{MEDIA_WORKER_BASE_URL}"
                    "/api/v1/media/local-episode/inspect"
                ),
                {"relativePath": source_relative_path},
            )
        )
        inspection = inspection_result.get("body") or {}
        authoritative_source_fingerprint = str(
            inspection.get("sourceFingerprint") or ""
        ).strip()
        authoritative_config_fingerprint = str(
            inspection.get("transcriptionConfigFingerprint") or ""
        ).strip()
        if not authoritative_source_fingerprint:
            raise RuntimeError(
                "Local source inspection omitted sourceFingerprint"
            )
        if not authoritative_config_fingerprint:
            raise RuntimeError(
                "Local source inspection omitted transcriptionConfigFingerprint"
            )

        transcript["sourceFingerprint"] = (
            authoritative_source_fingerprint
        )
        # The GPU may transcribe an audio-identical low-resolution proxy whose
        # container/stream layout differs from the original. Persist the transcript
        # under the original episode's authoritative transcription config so all
        # later verification/editorial lookups reuse it.
        transcript["transcriptionConfigFingerprint"] = (
            authoritative_config_fingerprint
        )
        transcript["windowStartTimeSeconds"] = None
        transcript["windowEndTimeSeconds"] = None

        imported = endpoint_request(
            HttpCall(
                "POST",
                (
                    f"{SPRING_BASE_URL}"
                    f"/api/v1/anime-source-content/{source_content_id}"
                    "/dub-transcript/import"
                ),
                transcript,
            )
        )

        proxy_stage = (
            (summary.get("stages") or {}).get("analysisProxy") or {}
        )
        proxy_body = proxy_stage.get("body") or {}
        proxy_name = str(
            proxy_body.get("proxyFileName") or ""
        ).strip()
        proxy_config_fingerprint = str(
            proxy_body.get("proxyConfigFingerprint") or ""
        ).strip()
        if not proxy_name or not proxy_config_fingerprint:
            raise RuntimeError(
                "Benchmark summary omitted analysis proxy identity"
            )

        proxy_matches = list(artifact_root.rglob(proxy_name))
        if not proxy_matches:
            raise RuntimeError(
                "Fetched analysis proxy artifact was not found"
            )
        source_proxy = proxy_matches[0]
        if not source_proxy.is_file() or source_proxy.stat().st_size <= 0:
            raise RuntimeError(
                "Fetched analysis proxy artifact is invalid"
            )

        promoted_name = (
            "anime-analysis-"
            + authoritative_source_fingerprint[:16]
            + "-"
            + proxy_config_fingerprint[:10]
            + ".mp4"
        )
        ANALYSIS_PROXY_ROOT.mkdir(parents=True, exist_ok=True)
        promoted_path = (ANALYSIS_PROXY_ROOT / promoted_name).resolve()
        try:
            promoted_path.relative_to(ANALYSIS_PROXY_ROOT)
        except ValueError as exception:
            raise RuntimeError(
                "Promoted analysis proxy escapes approved root"
            ) from exception

        temporary_path = promoted_path.with_suffix(".tmp.mp4")
        shutil.copy2(source_proxy, temporary_path)
        temporary_path.replace(promoted_path)

        return {
            "httpStatus": 200,
            "body": {
                "status": "IMPORTED_TO_LOCAL_PIPELINE",
                "artifactKey": artifact_key,
                "sourceContentId": source_content_id,
                "sourceRelativePath": source_relative_path,
                "sourceFingerprint": authoritative_source_fingerprint,
                "summaryPath": str(summary_path),
                "transcriptImport": imported.get("body"),
                "promotedProxyFileName": promoted_name,
                "promotedProxySizeBytes": promoted_path.stat().st_size,
            },
        }

    if action == "gridshare.worker.fetch-artifacts":
        instance_id = required_instance_id(args)
        artifact_key = str(
            args.get(
                "artifactKey",
                instance_id,
            )
        ).strip()
        if (
            not artifact_key
            or any(
                char not in (
                    "abcdefghijklmnopqrstuvwxyz"
                    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                    "0123456789-_."
                )
                for char in artifact_key
            )
            or ".." in artifact_key
        ):
            raise ValueError(
                "artifactKey contains unsupported characters"
            )

        instance_body = wait_for_gridshare_running(
            instance_id,
            max_wait_seconds=int(
                args.get("maxWaitSeconds", 900)
            ),
        )
        scp_args, scp_target = scp_base_args(
            instance_body
        )
        artifact_root = (
            CLOUD_ARTIFACT_ROOT
            / artifact_key
        ).resolve()
        try:
            artifact_root.relative_to(
                CLOUD_ARTIFACT_ROOT
            )
        except ValueError as exception:
            raise ValueError(
                "Artifact path escapes cloud artifact root"
            ) from exception

        artifact_root.mkdir(
            parents=True,
            exist_ok=True,
        )

        benchmark_dir = (
            artifact_root / "benchmarks"
        )
        proxy_dir = (
            artifact_root / "analysis-proxy"
        )
        benchmark_dir.mkdir(
            parents=True,
            exist_ok=True,
        )
        proxy_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        benchmark_copy = run_local_command(
            [
                *scp_args,
                "-r",
                (
                    f"{scp_target}:"
                    "/workspace/benchmarks/."
                ),
                str(benchmark_dir),
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                3600,
            ),
        )
        proxy_copy = run_local_command(
            [
                *scp_args,
                "-r",
                (
                    f"{scp_target}:"
                    "/workspace/analysis-proxy/."
                ),
                str(proxy_dir),
            ],
            timeout_seconds=max(
                REQUEST_TIMEOUT_SECONDS,
                3600,
            ),
        )

        transcript_files = sorted(
            benchmark_dir.glob(
                "*-transcript.json"
            )
        )
        summary_files = sorted(
            benchmark_dir.glob(
                "*-summary.json"
            )
        )
        proxy_files = sorted(
            path
            for path in proxy_dir.rglob("*")
            if path.is_file()
        )

        if not transcript_files:
            raise RuntimeError(
                "No transcript artifact was copied locally"
            )
        if not summary_files:
            raise RuntimeError(
                "No benchmark summary was copied locally"
            )
        if not proxy_files:
            raise RuntimeError(
                "No analysis proxy artifact was copied locally"
            )

        files = []
        for file_path in sorted(
            path
            for path in artifact_root.rglob("*")
            if path.is_file()
        ):
            relative = file_path.relative_to(
                artifact_root
            ).as_posix()
            files.append(
                {
                    "path": relative,
                    "sizeBytes": (
                        file_path.stat().st_size
                    ),
                    "sha256": sha256_file(
                        file_path
                    ),
                }
            )

        manifest = {
            "version": 1,
            "instanceId": instance_id,
            "nodeId": instance_body.get("node_id"),
            "createdAtEpoch": time.time(),
            "files": files,
        }
        manifest_path = (
            artifact_root / "manifest.json"
        )
        manifest_path.write_text(
            json.dumps(
                manifest,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        # Hard cost-safety invariant for GPU audio preprocessing:
        # once required artifacts are verified on durable local storage, the
        # paid GPU must be stopped automatically. This is intentionally not
        # caller-configurable.
        stop_result = stop_gridshare_instance_with_retries(
            instance_id
        )

        return {
            "httpStatus": 200,
            "body": {
                "status": "ARTIFACTS_VERIFIED_LOCALLY",
                "instanceId": instance_id,
                "artifactKey": artifact_key,
                "localArtifactRoot": str(
                    artifact_root
                ),
                "manifestPath": str(
                    manifest_path
                ),
                "fileCount": len(files),
                "transcriptCount": len(
                    transcript_files
                ),
                "summaryCount": len(
                    summary_files
                ),
                "proxyCount": len(
                    proxy_files
                ),
                "benchmarkCopy": benchmark_copy,
                "proxyCopy": proxy_copy,
                "stopAfterFetch": True,
                "stopResult": stop_result,
            },
        }

    if action == "gridshare.launch-best-gpu":
        min_vram_gb = float(
            args.get("minVramGb", 12)
        )
        min_system_ram_gb = float(
            args.get("minSystemRamGb", 12)
        )
        max_hourly_rate_inr = float(
            args.get("maxHourlyRateInr", 40)
        )
        min_reliability_score = float(
            args.get("minReliabilityScore", 2.5)
        )
        max_attempts = int(
            args.get("maxAttempts", 4)
        )

        if min_vram_gb <= 0:
            raise ValueError(
                "minVramGb must be positive"
            )
        if min_system_ram_gb <= 0:
            raise ValueError(
                "minSystemRamGb must be positive"
            )
        if max_hourly_rate_inr <= 0:
            raise ValueError(
                "maxHourlyRateInr must be positive"
            )
        if (
            min_reliability_score < 0
            or min_reliability_score > 5
        ):
            raise ValueError(
                "minReliabilityScore must be between 0 and 5"
            )
        if max_attempts < 1 or max_attempts > 10:
            raise ValueError(
                "maxAttempts must be between 1 and 10"
            )

        inventory = gridshare_request(
            "GET",
            "/nodes/marketplace",
            query={"available_only": "true"},
        )
        inventory_body = inventory.get("body")
        if not isinstance(inventory_body, list):
            raise RuntimeError(
                "GridShare marketplace response was not an array"
            )

        candidates: list[dict[str, Any]] = []
        for node in inventory_body:
            if not isinstance(node, dict):
                continue
            if not bool(node.get("is_available")):
                continue
            if not bool(node.get("cuda_available")):
                continue

            try:
                vram_gb = float(
                    node.get("gpu_vram_gb") or 0
                )
                ram_gb = float(
                    node.get("ram_total_gb") or 0
                )
                hourly_rate = float(
                    node.get("price_per_hour_inr") or 0
                )
                reliability = float(
                    node.get("reliability_score") or 0
                )
                benchmark_tflops = float(
                    node.get("benchmark_tflops") or 0
                )
            except (TypeError, ValueError):
                continue

            if vram_gb + 0.01 < min_vram_gb:
                continue
            if ram_gb + 0.01 < min_system_ram_gb:
                continue
            if hourly_rate <= 0:
                continue
            if hourly_rate > max_hourly_rate_inr:
                continue
            if reliability < min_reliability_score:
                continue

            candidate = dict(node)
            candidate["_rank_vram"] = vram_gb
            candidate["_rank_ram"] = ram_gb
            candidate["_rank_rate"] = hourly_rate
            candidate["_rank_reliability"] = reliability
            candidate["_rank_tflops"] = benchmark_tflops
            candidates.append(candidate)

        # Strongest qualifying GPU first. Reliability breaks near-ties, then
        # VRAM, with lower price as the final tie-breaker.
        candidates.sort(
            key=lambda node: (
                -float(node["_rank_tflops"]),
                -float(node["_rank_reliability"]),
                -float(node["_rank_vram"]),
                float(node["_rank_rate"]),
            )
        )

        if not candidates:
            return {
                "httpStatus": 409,
                "body": {
                    "status": "NO_QUALIFYING_GPU_AVAILABLE",
                    "constraints": {
                        "minVramGb": min_vram_gb,
                        "minSystemRamGb": min_system_ram_gb,
                        "maxHourlyRateInr": (
                            max_hourly_rate_inr
                        ),
                        "minReliabilityScore": (
                            min_reliability_score
                        ),
                    },
                },
            }

        common_args = dict(args)
        common_args.setdefault(
            "image",
            (
                "pytorch/pytorch:"
                "2.8.0-cuda12.8-cudnn9-runtime"
            ),
        )
        for key in (
            "maxAttempts",
        ):
            common_args.pop(key, None)

        attempts: list[dict[str, Any]] = []
        for candidate in candidates[:max_attempts]:
            node_id = str(
                candidate.get("id") or ""
            ).strip()
            if not node_id:
                continue

            attempt_args = dict(common_args)
            attempt_args["nodeId"] = node_id
            attempt_args["maxHourlyRateInr"] = (
                max_hourly_rate_inr
            )

            try:
                result = execute_gridshare_action(
                    "gridshare.instance.launch",
                    attempt_args,
                )
            except RuntimeError as exception:
                attempts.append(
                    {
                        "nodeId": node_id,
                        "gpu": candidate.get("gpu_name"),
                        "status": "PRELAUNCH_REJECTED",
                        "error": str(exception),
                    }
                )
                continue

            status = (
                result.get("body", {}).get("status")
                if isinstance(result, dict)
                else None
            )
            if (
                isinstance(result, dict)
                and int(result.get("httpStatus", 0)) < 400
            ):
                result_body = result.get("body")
                if isinstance(result_body, dict):
                    result_body[
                        "bestGpuSelection"
                    ] = {
                        "selectedNodeId": node_id,
                        "selectedGpu": candidate.get(
                            "gpu_name"
                        ),
                        "selectedVramGb": candidate.get(
                            "gpu_vram_gb"
                        ),
                        "selectedSystemRamGb": candidate.get(
                            "ram_total_gb"
                        ),
                        "selectedRatePerHourInr": (
                            candidate.get(
                                "price_per_hour_inr"
                            )
                        ),
                        "selectedBenchmarkTflops": (
                            candidate.get(
                                "benchmark_tflops"
                            )
                        ),
                        "selectedReliabilityScore": (
                            candidate.get(
                                "reliability_score"
                            )
                        ),
                        "attemptCount": (
                            len(attempts) + 1
                        ),
                    }
                return result

            attempts.append(
                {
                    "nodeId": node_id,
                    "gpu": candidate.get("gpu_name"),
                    "status": (
                        status
                        or "REJECTED_AFTER_LAUNCH"
                    ),
                    "result": result.get("body")
                    if isinstance(result, dict)
                    else result,
                }
            )

        return {
            "httpStatus": 409,
            "body": {
                "status": "NO_ACCEPTABLE_GPU_PROVISIONED",
                "attemptCount": len(attempts),
                "attempts": attempts,
                "constraints": {
                    "minVramGb": min_vram_gb,
                    "minSystemRamGb": min_system_ram_gb,
                    "maxHourlyRateInr": (
                        max_hourly_rate_inr
                    ),
                    "minReliabilityScore": (
                        min_reliability_score
                    ),
                },
            },
        }

    if action == "gridshare.instance.launch":
        preferred_node_id = required_text(
            args,
            "nodeId",
        )
        if (
            "/" in preferred_node_id
            or "\\" in preferred_node_id
            or ".." in preferred_node_id
        ):
            raise ValueError("Invalid GridShare nodeId")

        disk_gb = int(args.get("diskGb", 50))
        if disk_gb < 20 or disk_gb > 200:
            raise ValueError(
                "diskGb must be between 20 and 200"
            )

        image = str(
            args.get(
                "image",
                "gridshare/pytorch:latest",
            )
        ).strip()
        if not (
            image == "gridshare/pytorch:latest"
            or image == (
                "pytorch/pytorch:"
                "2.8.0-cuda12.8-cudnn9-runtime"
            )
            or image.startswith(
                "ghcr.io/yatharthkatyayan/"
            )
        ):
            raise ValueError(
                "GridShare image is not in the allowlist"
            )

        exposed_ports = args.get(
            "exposedPorts",
            [8090],
        )
        if not isinstance(exposed_ports, list):
            raise ValueError(
                "exposedPorts must be an array"
            )

        allowed_ports = {8090, 8888}
        normalized_ports: list[int] = []
        for raw_port in exposed_ports:
            port = int(raw_port)
            if port not in allowed_ports:
                raise ValueError(
                    f"Port {port} is not allowed"
                )
            normalized_ports.append(port)

        marketplace = gridshare_request(
            "GET",
            "/nodes/marketplace",
            query={"available_only": "true"},
        )
        marketplace_body = marketplace.get("body")
        if not isinstance(marketplace_body, list):
            raise RuntimeError(
                "GridShare marketplace response was not an array"
            )

        preferred_node = next(
            (
                node
                for node in marketplace_body
                if (
                    isinstance(node, dict)
                    and str(node.get("id") or "")
                    == preferred_node_id
                )
            ),
            None,
        )
        if preferred_node is None:
            raise RuntimeError(
                "Preferred GridShare node is no longer present "
                f"in live inventory: {preferred_node_id}"
            )
        if not bool(preferred_node.get("is_available")):
            raise RuntimeError(
                "Preferred GridShare node is not currently available: "
                f"{preferred_node_id}"
            )
        if not bool(preferred_node.get("cuda_available")):
            raise RuntimeError(
                "Preferred GridShare node is not CUDA-capable: "
                f"{preferred_node_id}"
            )

        preferred_gpu = str(
            preferred_node.get("gpu_name") or ""
        ).strip()
        preferred_vram = float(
            preferred_node.get("gpu_vram_gb") or 0
        )
        preferred_ram = float(
            preferred_node.get("ram_total_gb") or 0
        )
        preferred_price = float(
            preferred_node.get("price_per_hour_inr") or 0
        )
        preferred_tflops = float(
            preferred_node.get("benchmark_tflops") or 0
        )

        minimum_vram = float(
            args.get("minVramGb", preferred_vram)
        )
        minimum_system_ram = float(
            args.get("minSystemRamGb", preferred_ram)
        )
        minimum_reliability = float(
            args.get("minReliabilityScore", 0)
        )

        if preferred_vram <= 0:
            raise RuntimeError(
                "Preferred GridShare node did not report VRAM"
            )

        max_rate = args.get("maxHourlyRateInr")
        if max_rate is None:
            max_rate = preferred_price
        try:
            parsed_max_rate = float(max_rate)
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "maxHourlyRateInr must be numeric"
            ) from exception

        payload: dict[str, Any] = {
            "image": image,
            "gpu_count": 1,
            "min_vram_gb": preferred_vram,
            "disk_gb": disk_gb,
            "label": str(
                args.get(
                    "label",
                    "content-platform-gpu-worker",
                )
            )[:80],
            "exposed_ports": normalized_ports,
            "env": {},
        }

        environment = args.get("env")
        if environment is not None:
            if not isinstance(environment, dict):
                raise ValueError(
                    "env must be an object"
                )
            allowed_env = {
                "WHISPERX_MODEL",
                "WHISPERX_LANGUAGE",
                "WHISPERX_DEVICE",
                "WHISPERX_COMPUTE_TYPE",
                "WHISPERX_BATCH_SIZE",
                "WHISPERX_VAD_METHOD",
                "WHISPERX_CONFIG_VERSION",
                "WHISPERX_SUBPROCESS_TIMEOUT_SECONDS",
            }
            unexpected = (
                set(environment.keys()) - allowed_env
            )
            if unexpected:
                raise ValueError(
                    "Unsupported GridShare env keys: "
                    + ", ".join(sorted(unexpected))
                )
            payload["env"] = {
                str(key): str(value)
                for key, value in environment.items()
            }

        ssh_public_key = args.get("sshPublicKey")
        if ssh_public_key is None:
            ssh_public_key = derived_ssh_public_key()

        ssh_public_key = str(
            ssh_public_key
        ).strip()
        if not ssh_public_key.startswith(
            ("ssh-ed25519 ", "ssh-rsa ")
        ):
            raise ValueError(
                "sshPublicKey must be an SSH public key"
            )
        payload["ssh_pubkey"] = ssh_public_key

        launch_result = gridshare_request(
            "POST",
            "/v1/instances/",
            payload,
        )
        launch_body = launch_result.get("body")
        if not isinstance(launch_body, dict):
            raise RuntimeError(
                "GridShare launch response was not an object"
            )

        instance_id = str(
            launch_body.get("id") or ""
        ).strip()
        if not instance_id:
            raise RuntimeError(
                "GridShare launch response did not include instance id"
            )

        # Fetch authoritative instance details because the create response may
        # not include every scheduling field.
        instance_result = gridshare_request(
            "GET",
            f"/v1/instances/{instance_id}",
        )
        instance_body = instance_result.get("body")
        if not isinstance(instance_body, dict):
            instance_body = launch_body

        returned_node_id = str(
            instance_body.get("node_id")
            or launch_body.get("node_id")
            or ""
        ).strip()
        returned_rate_raw = (
            instance_body.get("rate_per_hr_inr")
            if instance_body.get("rate_per_hr_inr") is not None
            else launch_body.get("rate_per_hr_inr")
        )
        try:
            returned_rate = float(returned_rate_raw)
        except (TypeError, ValueError):
            returned_rate = 0.0

        actual_node = next(
            (
                node
                for node in marketplace_body
                if (
                    isinstance(node, dict)
                    and str(node.get("id") or "")
                    == returned_node_id
                )
            ),
            None,
        )

        rejection_reasons: list[str] = []
        if actual_node is None:
            rejection_reasons.append(
                "RETURNED_NODE_NOT_IN_LIVE_INVENTORY"
            )
        else:
            actual_gpu = str(
                actual_node.get("gpu_name") or ""
            ).strip()
            actual_vram = float(
                actual_node.get("gpu_vram_gb") or 0
            )
            actual_ram = float(
                actual_node.get("ram_total_gb") or 0
            )
            actual_tflops = float(
                actual_node.get("benchmark_tflops") or 0
            )
            actual_reliability = float(
                actual_node.get("reliability_score") or 0
            )
            actual_hw_class = str(
                actual_node.get("hw_class") or ""
            ).strip().lower()

            # A rented CUDA node may report cuda_available=false after
            # allocation because it is no longer available to the marketplace.
            # Prefer the hardware class when present; older/test inventory
            # payloads may omit it, so fall back to cuda_available there.
            actual_is_cuda = (
                actual_hw_class == "cuda"
                if actual_hw_class
                else bool(actual_node.get("cuda_available"))
            )
            if not actual_is_cuda:
                rejection_reasons.append(
                    "RETURNED_NODE_NOT_CUDA"
                )
            if actual_gpu != preferred_gpu and (
                preferred_tflops <= 0
                or actual_tflops + 0.01 < preferred_tflops
            ):
                rejection_reasons.append(
                    "GPU_MODEL_MISMATCH"
                )
            if actual_vram + 0.01 < minimum_vram:
                rejection_reasons.append(
                    "VRAM_BELOW_REQUIRED_MINIMUM"
                )
            # Validate against the caller's real floor, not the exact preferred
            # node's RAM. GridShare may substitute an equivalent node.
            if actual_ram + 0.01 < minimum_system_ram:
                rejection_reasons.append(
                    "SYSTEM_RAM_BELOW_REQUIRED_MINIMUM"
                )
            if actual_reliability + 0.001 < minimum_reliability:
                rejection_reasons.append(
                    "RELIABILITY_BELOW_REQUIRED_MINIMUM"
                )

        if returned_rate > parsed_max_rate:
            rejection_reasons.append(
                "RATE_EXCEEDED"
            )

        if rejection_reasons:
            try:
                stop_result = gridshare_request(
                    "DELETE",
                    f"/v1/instances/{instance_id}",
                )
            except Exception as stop_exception:
                stop_result = {
                    "status": "STOP_FAILED",
                    "errorType": type(stop_exception).__name__,
                    "error": str(stop_exception),
                }

            return {
                "httpStatus": 409,
                "body": {
                    "status": "REJECTED_INSTANCE_MISMATCH",
                    "reasons": rejection_reasons,
                    "preferredNodeId": preferred_node_id,
                    "preferredGpu": preferred_gpu,
                    "preferredVramGb": preferred_vram,
                    "preferredSystemRamGb": preferred_ram,
                    "preferredPricePerHourInr": preferred_price,
                    "instanceId": instance_id,
                    "returnedNodeId": (
                        returned_node_id or None
                    ),
                    "returnedRatePerHourInr": returned_rate,
                    "actualNode": actual_node,
                    "stopResult": stop_result,
                },
            }

        return {
            "httpStatus": launch_result.get(
                "httpStatus",
                201,
            ),
            "body": {
                **launch_body,
                "selection": {
                    "preferredNodeId": preferred_node_id,
                    "preferredGpu": preferred_gpu,
                    "preferredVramGb": preferred_vram,
                    "preferredSystemRamGb": preferred_ram,
                    "maxHourlyRateInr": parsed_max_rate,
                    "actualNode": actual_node,
                },
            },
        }

    raise ValueError(
        f"Unsupported GridShare action: {action}"
    )



def inspect_aml_production_source(args: dict[str, Any]) -> dict[str, Any]:
    """Read-only owner-original logo preflight inside Windows generated bind mount.

    Never return pixel bytes, accept user paths, or treat 280px test preview as
    the source logo. The renderer itself repeats the SHA/dimensions check.
    """
    if args:
        raise ValueError("Owner PNG production inspection has no arguments")
    import struct
    expected_sha = "c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658"
    relative = "images/branding/anime_moment_lab_neon_brush_original.png"
    root = Path("/app/generated").resolve()
    path = root / relative
    if not path.exists() or path.is_symlink() or not path.is_file():
        return {
            "status": "OWNER_ORIGINAL_NOT_STAGED",
            "expectedRelativePath": "generated/" + relative,
            "expectedSha256": expected_sha,
            "sourceBytesTransferred": False,
            "canRenderOwnerSelectedLogo": False,
        }
    path.resolve().relative_to(root)
    if not 0 < path.stat().st_size < 12_000_000:
        raise ValueError("Owner original PNG violates file-size limit")
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n" or raw[12:16] != b"IHDR":
        raise ValueError("Original logo staged path does not contain PNG")
    width, height = struct.unpack(">II", raw[16:24])
    digest = hashlib.sha256(raw).hexdigest()
    approved = digest == expected_sha and (width, height) == (2172, 724)
    return {
        "status": "OWNER_ORIGINAL_SHA_VERIFIED" if approved else "WRONG_OR_DEGRADED_LOGO_REJECTED",
        "relativePath": "generated/" + relative,
        "sizeBytes": len(raw),
        "dimensions": [width, height],
        "sha256": digest,
        "expectedSha256": expected_sha,
        "sourceBytesTransferred": False,
        "canRenderOwnerSelectedLogo": approved,
    }


def inspect_local_jjk_cc(args: dict[str, Any]) -> dict[str, Any]:
    """Read-only, bounded CC inspection inside generated/cc/jjk; never auto-approve captions."""
    import re
    import html

    root = (Path("/app/generated") / "cc" / "jjk").resolve()
    mode = str(args.get("mode") or "inventory").lower()
    if mode not in {"inventory", "cues"}:
        raise ValueError("CC inspector mode must be inventory or cues")
    if not root.is_dir():
        return {"status": "CC_ROOT_NOT_FOUND", "root": "generated/cc/jjk", "files": []}
    extensions = {".srt", ".vtt", ".ass", ".ssa", ".txt", ".sub"}
    if mode == "inventory":
        files = []
        for file in sorted(root.rglob("*"), key=lambda p: p.as_posix().lower()):
            if not file.is_file() or file.suffix.lower() not in extensions or file.is_symlink():
                continue
            try:
                file.resolve().relative_to(root)
            except ValueError:
                continue
            size = file.stat().st_size
            if size > 4194304:
                continue
            files.append({
                "relativePath": file.relative_to(root).as_posix(),
                "sizeBytes": size,
                "extension": file.suffix.lower(),
                "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
            })
            if len(files) >= 180:
                break
        return {"status": "INVENTORIED", "root": "generated/cc/jjk", "files": files, "count": len(files)}

    rel = args.get("relativePath")
    if not isinstance(rel, str) or not rel or len(rel) > 400 or "\\" in rel or rel.startswith("/"):
        raise ValueError("CC relativePath is invalid")
    candidate = root / rel
    if candidate.is_symlink() or any(part in {".", ".."} for part in Path(rel).parts):
        raise ValueError("CC path traversal or symlink rejected")
    resolved = candidate.resolve()
    try:
        resolved.relative_to(root)
    except ValueError as e:
        raise ValueError("CC path escapes authorized directory") from e
    if not candidate.is_file() or candidate.suffix.lower() not in extensions:
        raise ValueError("CC file missing or unsupported")
    raw = candidate.read_bytes()
    if len(raw) > 4194304:
        raise ValueError("CC file exceeds 4 MiB")
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        content = raw.decode("utf-16")
    else:
        try:
            content = raw.decode("utf-8-sig")
        except UnicodeError:
            content = raw.decode("cp1252", errors="replace")

    def seconds(t: str) -> float:
        h, m, sec = t.strip().replace(",", ".").split(":")
        return round(int(h) * 3600 + int(m) * 60 + float(sec), 3)

    def clean(t: str) -> str:
        t = re.sub(r"\{[^}]{0,400}\}", "", t)
        t = t.replace(r"\N", " ").replace(r"\n", " ")
        t = re.sub(r"<[^>]{0,180}>", "", t)
        return " ".join(html.unescape(t).split())

    cues = []
    if candidate.suffix.lower() in {".ass", ".ssa"}:
        for line in content.splitlines():
            if not line.startswith("Dialogue:"):
                continue
            fields = line[len("Dialogue:"):].lstrip().split(",", 9)
            if len(fields) < 10:
                continue
            try:
                a, b = seconds(fields[1]), seconds(fields[2])
            except (ValueError, IndexError):
                continue
            cues.append({"startTimeSeconds": a, "endTimeSeconds": b, "text": clean(fields[9])})
    else:
        time_pat = re.compile(r"((?:\d{1,2}:)?\d{1,2}:\d{2}[.,]\d{1,3})\s*-->\s*((?:\d{1,2}:)?\d{1,2}:\d{2}[.,]\d{1,3})")
        match_pat = re.compile(r"(?:\d{1,2}:)?\d{1,2}:\d{2}[.,]\d{1,3}")
        def srt_seconds(s: str) -> float:
            if s.count(":") == 1:
                s = "00:" + s
            return seconds(s)
        lines = content.splitlines()
        for i, line in enumerate(lines):
            mat = time_pat.search(line)
            if not mat:
                continue
            try:
                start, end = srt_seconds(mat.group(1)), srt_seconds(mat.group(2))
            except ValueError:
                continue
            parts = []
            for following in lines[i+1:i+8]:
                if not following.strip() or time_pat.search(following):
                    break
                if following.isdecimal() or following.strip().upper().startswith("NOTE"):
                    continue
                parts.append(following)
            cues.append({"startTimeSeconds": start, "endTimeSeconds": end, "text": clean(" ".join(parts))})
    start = float(args.get("startTimeSeconds", 0.0))
    end = float(args.get("endTimeSeconds", 86400.0))
    if start < 0 or end <= start or end - start > 86400:
        raise ValueError("CC cue window invalid")
    max_cues = max(1, min(220, int(args.get("maxCues", 100))))
    chosen = [c for c in cues if c["endTimeSeconds"] >= start and c["startTimeSeconds"] <= end]
    return {
        "status": "CUES_READ_RESEARCH_ONLY",
        "relativePath": rel,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "fileSizeBytes": len(raw),
        "format": candidate.suffix.lower(),
        "totalCueCount": len(cues),
        "windowCueCount": len(chosen),
        "truncated": len(chosen) > max_cues,
        "cues": chosen[:max_cues],
        "rawHeader": content[:350] if len(cues) == 0 else None,
        "notOriginalDubVerified": True,
    }


def search_local_media(
    args: dict[str, Any],
) -> dict[str, Any]:
    """Search only the mounted anime media root for supported video files."""
    query = required_text(args, "query").lower()
    limit = args.get("limit", 25)
    try:
        limit = int(limit)
    except (TypeError, ValueError) as exception:
        raise ValueError("limit must be an integer") from exception
    limit = max(1, min(limit, 100))

    if not LOCAL_MEDIA_ROOT.exists():
        raise RuntimeError(
            f"Local media root does not exist: {LOCAL_MEDIA_ROOT}"
        )

    supported = {".mkv", ".mp4", ".mov", ".webm"}
    matches: list[dict[str, Any]] = []

    for path in LOCAL_MEDIA_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in supported:
            continue

        relative = path.relative_to(
            LOCAL_MEDIA_ROOT
        ).as_posix()
        if query not in relative.lower():
            continue

        matches.append(
            {
                "relativePath": relative,
                "sizeBytes": path.stat().st_size,
            }
        )
        if len(matches) >= limit:
            break

    return {
        "query": args["query"],
        "count": len(matches),
        "matches": matches,
    }


def request_platform_update(
    args: dict[str, Any],
) -> dict[str, Any]:
    UPDATER_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    reason = str(
        args.get("reason")
        or "explicit ChatGPT control request"
    ).strip()
    if len(reason) > 500:
        raise ValueError(
            "control-agent.update reason must be <= 500 characters"
        )

    payload = {
        "requestedAtEpoch": time.time(),
        "requestedRef": GITHUB_REF,
        "reason": reason,
    }

    temporary = UPDATER_REQUEST_PATH.with_suffix(
        ".json.tmp"
    )
    temporary.write_text(
        json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    temporary.replace(UPDATER_REQUEST_PATH)

    return {
        "status": "UPDATE_REQUESTED",
        "requestedRef": GITHUB_REF,
        "requestPath": str(UPDATER_REQUEST_PATH),
    }


def platform_listener_status() -> dict[str, Any]:
    heartbeat = None
    running = False

    if UPDATER_LISTENER_HEARTBEAT_PATH.exists():
        try:
            heartbeat = json.loads(
                UPDATER_LISTENER_HEARTBEAT_PATH.read_text(
                    encoding="utf-8-sig"
                )
            )
            updated_at = float(
                heartbeat.get("updatedAtEpoch") or 0
            )
            poll_seconds = max(
                1.0,
                float(
                    heartbeat.get("pollSeconds") or 2
                ),
            )
            running = (
                time.time() - updated_at
                <= max(10.0, poll_seconds * 4.0)
            )
        except Exception:
            heartbeat = {
                "status": "UNREADABLE_HEARTBEAT",
            }

    return {
        "status": (
            "LISTENING"
            if running
            else "STOPPED"
        ),
        "heartbeat": heartbeat,
    }


def request_listener_stop() -> dict[str, Any]:
    UPDATER_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )
    UPDATER_LISTENER_STOP_PATH.write_text(
        "stop\n",
        encoding="utf-8",
    )
    return {
        "status": "STOP_REQUESTED",
        "listenerStatus": platform_listener_status(),
    }


def platform_update_status() -> dict[str, Any]:
    deployed_sha = None
    if UPDATER_DEPLOYED_SHA_PATH.exists():
        deployed_sha = (
            UPDATER_DEPLOYED_SHA_PATH
            .read_text(encoding="utf-8")
            .strip()
            or None
        )

    pending_request = None
    if UPDATER_REQUEST_PATH.exists():
        try:
            pending_request = json.loads(
                UPDATER_REQUEST_PATH.read_text(
                    encoding="utf-8"
                )
            )
        except Exception:
            pending_request = {
                "status": "UNREADABLE_REQUEST_FILE",
            }

    log_tail: list[str] = []
    if UPDATER_LOG_PATH.exists():
        try:
            log_tail = (
                UPDATER_LOG_PATH
                .read_text(
                    encoding="utf-8",
                    errors="replace",
                )
                .splitlines()[-40:]
            )
        except Exception:
            log_tail = [
                "Unable to read updater log."
            ]

    return {
        "status": (
            "UPDATE_PENDING"
            if pending_request is not None
            else "IDLE"
        ),
        "requestedRef": GITHUB_REF,
        "deployedSha": deployed_sha,
        "pendingRequest": pending_request,
        "logTail": log_tail,
    }


def mcp_tunnel_status() -> dict[str, Any]:
    checks: dict[str, Any] = {}
    for name, path in (("health", "/healthz"), ("ready", "/readyz")):
        try:
            checks[name] = endpoint_request(
                HttpCall(
                    "GET",
                    f"{MCP_TUNNEL_ADMIN_BASE_URL}{path}",
                )
            )
        except Exception as exception:
            checks[name] = {
                "httpStatus": None,
                "error": str(exception),
            }

    health_ok = int(checks["health"].get("httpStatus") or 0) < 400
    ready_ok = int(checks["ready"].get("httpStatus") or 0) < 400
    status = (
        "READY"
        if health_ok and ready_ok
        else "HEALTHY_NOT_READY"
        if health_ok
        else "UNAVAILABLE"
    )
    return {
        "status": status,
        "adminBaseUrl": MCP_TUNNEL_ADMIN_BASE_URL,
        "health": checks["health"],
        "ready": checks["ready"],
    }


def execute_action(
    action: str,
    args: dict[str, Any],
) -> Any:
    if action in {
        "local-media.whisperx-recovery-window",
        "local-media.whisperx-recovery-status",
        "local-media.whisperx-recovery-import",
        "local-media.whisperx-recovery-episode-start",
        "local-media.whisperx-recovery-episode-job-status",
        "local-media.whisperx-recovery-episode-pause",
    }:
        def recovery_request(method: str, url: str, body: dict[str, Any]) -> dict[str, Any]:
            return endpoint_request(HttpCall(method, url, body))

        def episode_finished(state: dict[str, Any]) -> None:
            source_id = state["sourceContentId"]
            complete = state["status"] == "TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW"
            post_platform_notification({
                "notificationKind": "INFO",
                "sourceSystem": "chatgpt-control-agent",
                "title": (
                    f"✅ S03E09 source {source_id} audio preprocessing complete"
                    if complete else f"⚠️ Source {source_id} local WhisperX preprocessing stopped"
                ),
                "message": (
                    "Full local WhisperX audio was imported. Next: two full word-by-word "
                    "caption verification passes; video rendering remains gated."
                    if complete else
                    f"Status: {state['status']}\n"
                    f"Last window: {state.get('lastWindow')}\n"
                    f"Error: {state.get('error') or 'Pause or interruption'}\n"
                    "All completed windows remain checkpointed for local-only resume."
                ),
                "metadata": {"sourceContentId": str(source_id)},
            })

        if action == "local-media.whisperx-recovery-window":
            payload = recover_window(
                args, STATE_DB.parent, MEDIA_WORKER_BASE_URL, recovery_request,
            )
        elif action == "local-media.whisperx-recovery-status":
            payload = recovery_status(args, STATE_DB.parent)
        elif action == "local-media.whisperx-recovery-import":
            payload = import_recovery(
                args, STATE_DB.parent, MEDIA_WORKER_BASE_URL,
                SPRING_BASE_URL, recovery_request,
            )
        elif action == "local-media.whisperx-recovery-episode-start":
            payload = start_episode(
                args, STATE_DB.parent, MEDIA_WORKER_BASE_URL,
                SPRING_BASE_URL, recovery_request, episode_finished,
            )
        elif action == "local-media.whisperx-recovery-episode-pause":
            payload = pause_episode(args, STATE_DB.parent)
        else:
            payload = job_status(args, STATE_DB.parent)
        return {"httpStatus": 200, "body": payload}

    if action in {
        "local-media.whisperx-scoped-repair-stage",
        "local-media.whisperx-scoped-repair-preview",
        "local-media.whisperx-scoped-repair-import",
    }:
        def scoped_request(method: str, url: str, body: dict[str, Any] | None):
            return endpoint_request(HttpCall(method, url, body))

        if action == "local-media.whisperx-scoped-repair-stage":
            evidence_issue = required_int(args, "controlEvidenceIssue")
            github_comments = github_request(
                "GET",
                f"/repos/{GITHUB_REPOSITORY}/issues/{evidence_issue}/comments",
            )
            if not isinstance(github_comments, list):
                raise ValueError("Could not read original successful diagnostic issue")
            diagnostic = None
            for comment in github_comments:
                body = str(comment.get("body") or "")
                if not body.startswith("### CONTENT CONTROL RESULT\n"):
                    continue
                if "```json\n" not in body:
                    continue
                candidate = json.loads(
                    body.split("```json\n", 1)[1].split("\n```", 1)[0]
                )
                if candidate.get("action") not in {
                    "local-media.dub-transcript-window",
                    "local-media.dub-cc-forced-align-window",
                }:
                    continue
                result = candidate.get("result") or {}
                if result.get("httpStatus") != 200:
                    continue
                diagnostic = result.get("body")
                break
            if not isinstance(diagnostic, dict):
                raise ValueError("Original diagnostic issue has no successful local WhisperX result")
            scoped_args = dict(args)
            scoped_args["windowResult"] = diagnostic
            payload = stage_window_result(
                scoped_args, STATE_DB.parent, MEDIA_WORKER_BASE_URL, scoped_request,
            )
        elif action == "local-media.whisperx-scoped-repair-preview":
            payload = preview_repair(
                args, STATE_DB.parent, SPRING_BASE_URL, scoped_request,
            )
        else:
            payload = import_repair(
                args, STATE_DB.parent, SPRING_BASE_URL, scoped_request,
            )
        return {"httpStatus": 200, "body": payload}

    if action == "control-agent.update":
        return {
            "httpStatus": 202,
            "body": request_platform_update(args),
        }

    if action == "control-agent.listener-status":
        return {
            "httpStatus": 200,
            "body": platform_listener_status(),
        }

    if action == "control-agent.listener-stop":
        return {
            "httpStatus": 202,
            "body": request_listener_stop(),
        }

    if action == "control-agent.update-status":
        return {
            "httpStatus": 200,
            "body": platform_update_status(),
        }

    if action == "mcp.tunnel.status":
        return {
            "httpStatus": 200,
            "body": mcp_tunnel_status(),
        }

    if action.startswith("gridshare."):
        return execute_gridshare_action(
            action,
            args,
        )

    if action == "local-media.aml-production-logo-inspect":
        return {"httpStatus": 200, "body": inspect_aml_production_source(args)}

    if action == "local-media.jjk-cc-inspect":
        return {"httpStatus": 200, "body": inspect_local_jjk_cc(args)}

    if action == "local-media.subdl-cc-package-inspect":
        return {
            "httpStatus": 200,
            "body": inspect_subdl_cc_archive(args),
        }

    if action == "local-media.search":
        return {
            "httpStatus": 200,
            "body": search_local_media(args),
        }

    # P01 planning actions require fresh Google evidence, but execution of a
    # previously defined Short (queue/render/finish/archive) must never be
    # blocked by missing Analytics. P07 scheduling has an independent gate.
    youtube_preflight_summary = None
    if action in NEXT_SHORT_START_GUARDED_ACTIONS:
        live_result = endpoint_request(
            command_to_call(
                "youtube.analytics.live-preflight",
                {"trigger": "NEXT_SHORT_START", "days": 28},
            ),
        )
        live_body = (
            live_result.get("body")
            if isinstance(live_result, dict)
            else None
        )
        if (
            not isinstance(live_result, dict)
            or live_result.get("httpStatus") != 200
            or not isinstance(live_body, dict)
            or live_body.get("trigger") != "NEXT_SHORT_START"
            or live_body.get("apiDirectResponseVerified") is not True
            or live_body.get("status") != (
                "LIVE_YOUTUBE_API_PREFLIGHT_PASSED_WITH_STUDIO_CHECKS_PENDING"
            )
        ):
            raise RuntimeError(
                "LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED: "
                "fresh direct YouTube evidence missing; "
                "new Short generation was not started"
            )
        youtube_preflight_summary = {
            key: live_body.get(key)
            for key in (
                "trigger", "requestedAt", "completedAt", "channelId",
                "status", "apiDirectResponseVerified", "periodStart",
                "periodEnd", "latestProcessedAnalyticsDay",
                "publicEligibleVideoCount", "distributionCensoredVideoCount",
                "studioRightsCheckPending",
                "studioScheduleReconciliationPending",
            )
        }

    call = command_to_call(
        action,
        args,
    )
    log(
        f"action={action} "
        f"method={call.method} url={call.url}"
    )
    action_result = endpoint_request(
        call,
        timeout_seconds=(
            PRIORITY_REQUEST_TIMEOUT_SECONDS
            if action in PRIORITY_SIDE_CHANNEL_ACTIONS
            else None
        ),
    )
    if youtube_preflight_summary is not None and isinstance(action_result, dict):
        action_result["liveYouTubePreflight"] = youtube_preflight_summary
    return action_result


def command_to_call(
    action: str,
    args: dict[str, Any],
) -> HttpCall:
    if action == "media.derpy-episode03.references.page":
        if set(args) != {"page"} or type(args["page"]) is not int or not 0 <= args["page"] <= 19:
            raise ValueError("Episode 03 inspect requires page integer 0..19")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/references/page/{args['page']}")

    if action == "media.derpy-episode03.batches.summary":
        if args:
            raise ValueError("Batch summary accepts no arguments")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/batches/summary")

    if action == "media.derpy-episode03.batches.page":
        if set(args) != {"batch", "page"} or type(args["batch"]) is not int or args["batch"] not in tuple(range(1, 9)) or type(args["page"]) is not int or not 0 <= args["page"] <= 39:
            raise ValueError("Batch page requires batch 1..8 and page 0..39")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/batches/{args['batch']}/page/{args['page']}")

    if action == "media.derpy-episode03.batches.detail":
        if set(args) != {"batch", "index"} or type(args["batch"]) is not int or args["batch"] not in tuple(range(1, 9)) or type(args["index"]) is not int or not 0 <= args["index"] <= 119:
            raise ValueError("Batch detail requires batch 1..8 and image index 0..119")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/batches/{args['batch']}/detail/{args['index']}")

    if action == "media.derpy-episode03.batches.promote-approved":
        if set(args) != {"files"} or not isinstance(args["files"], list):
            raise ValueError("Approved Batch 2 promotion requires files array")
        return HttpCall("POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/batches/2/promote-approved", {"files": args["files"]})

    if action == "media.derpy-episode03.batches.rename":
        if set(args) != {"batch", "files"} or type(args["batch"]) is not int or args["batch"] not in tuple(range(1, 9)) or not isinstance(args["files"], list):
            raise ValueError("Batch rename requires batch 1..8 and files array")
        return HttpCall("POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/batches/{args['batch']}/rename", {"files": args["files"]})

    if action == "media.derpy-episode03.references.rename":
        if set(args) != {"files"} or not isinstance(args["files"], list):
            raise ValueError("Episode 03 rename requires files array")
        return HttpCall("POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/derpy-episode03/references/rename", args)

    if action == "media.amv-v3-subject-focus-preview":
        # Bounded read-only source detector preview; never authorizes crop,
        # actor identity, source processing, release or arbitrary commands.
        permitted = {
            "relativePath", "timestampsSeconds",
            "minimumConfidence", "squareCropFocusX",
        }
        if set(args) - permitted:
            raise ValueError("V3 subject preview has unknown arguments")
        relative_path = required_text(args, "relativePath")
        if (
            Path(relative_path).is_absolute()
            or relative_path.startswith(chr(92))
            or ":" in relative_path
            or ".." in relative_path.replace(chr(92), "/").split("/")
            or not relative_path.lower().endswith(
                (".mkv", ".mp4", ".mov", ".webm")
            )
        ):
            raise ValueError("V3 preview requires a contained relative video path")
        raw_times = args.get("timestampsSeconds")
        if not isinstance(raw_times, list) or not 1 <= len(raw_times) <= 5:
            raise ValueError("V3 preview accepts 1–5 source timestamps")
        times = []
        for value in raw_times:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("V3 preview timestamps must be numeric")
            time_value = float(value)
            if not math.isfinite(time_value) or not 0 <= time_value <= 14400:
                raise ValueError("V3 preview source timestamps must be 0..14400")
            times.append(time_value)
        conf = args.get("minimumConfidence", 0.72)
        square = args.get("squareCropFocusX", 0.5)
        for label, value, lower, upper in (
            ("minimumConfidence", conf, .5, .98),
            ("squareCropFocusX", square, 0., 1.),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"V3 preview {label} must be numeric")
            if not math.isfinite(float(value)) or not lower <= float(value) <= upper:
                raise ValueError(f"V3 preview {label} is out of bounds")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/amv-v3/subject-focus-preview",
            {
                "relativePath": relative_path,
                "timestampsSeconds": times,
                "minimumConfidence": float(conf),
                "squareCropFocusX": float(square),
            },
        )

    if action == "local-media.inspect":
        relative_path = required_text(
            args,
            "relativePath",
        )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/local-episode/inspect"
            ),
            {
                "relativePath": relative_path,
            },
        )

    if action == "local-media.subtitle-transcript":
        # Read-only supporting English CC evidence from the existing worker
        # subtitle extractor; NEVER timing authority for dub WhisperX words.
        relative_path = required_text(args, "relativePath")
        stream_index = args.get("subtitleStreamIndex")
        if stream_index is None:
            raise ValueError("subtitleStreamIndex is required")
        if type(stream_index) is not int or stream_index < 0:
            raise ValueError("subtitleStreamIndex must be a nonnegative integer")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/local-episode/transcript",
            {"relativePath": relative_path,
             "subtitleStreamIndex": stream_index},
        )

    if action == "local-media.dub-transcript-full":
        relative_path = required_text(
            args,
            "relativePath",
        )
        language = str(
            args.get("language") or "en"
        ).strip()
        payload = {
            "relativePath": relative_path,
            "language": language,
        }
        if args.get("audioStreamIndex") is not None:
            payload["audioStreamIndex"] = required_int(
                args,
                "audioStreamIndex",
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/local-episode/dub-transcript"
            ),
            payload,
        )

    if action == "local-media.dub-transcript-cache-key":
        relative_path = required_text(args, "relativePath")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/local-episode/dub-transcript/cache-key",
            {"relativePath": relative_path},
        )

    if action == "local-media.jjk-s02-cc-force-align":
        relative_path = required_text(args, "relativePath")
        cc_path = required_text(args, "ccRelativePath")
        cc_sha = required_text(args, "ccSha256")
        if not re.fullmatch(r"S02/(?:0[1-9]|1[0-9]|2[0-3])\.srt", cc_path):
            raise ValueError("Only exact numbered Season 2 CC paths are allowed")
        if not re.fullmatch(r"[0-9a-f]{64}", cc_sha):
            raise ValueError("S02 CC SHA256 must be an exact lowercase digest")
        try:
            start = float(args.get("startTimeSeconds"))
            end = float(args.get("endTimeSeconds"))
        except (ValueError, TypeError) as exc:
            raise ValueError("Bounded local S02 audio range required") from exc
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or not 0 < end - start <= 30:
            raise ValueError("Original audio window must be within 30 seconds")
        if args.get("language", "en") != "en":
            raise ValueError("Original English audio only")
        audio_index = args.get("audioStreamIndex")
        if audio_index is not None and (type(audio_index) is not int or audio_index < 0):
            raise ValueError("audioStreamIndex must be a nonnegative integer")
        slack = args.get("cueEndSlackSeconds", 0)
        if isinstance(slack, bool) or not isinstance(slack, (float, int)) or not math.isfinite(slack) or not 0 <= slack <= 1.25:
            raise ValueError("cueEndSlackSeconds must be between 0 and 1.25")
        payload = {
            "relativePath": relative_path, "ccRelativePath": cc_path, "ccSha256": cc_sha,
            "startTimeSeconds": start, "endTimeSeconds": end, "language": "en",
            "cueEndSlackSeconds": float(slack),
        }
        if audio_index is not None:
            payload["audioStreamIndex"] = audio_index
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/local-episode/dub-transcript/local-s02-cc-force-align",
            payload,
        )

    if action == "local-media.dub-cc-forced-align-window":
        relative_path = required_text(args, "relativePath")
        try:
            start = float(args.get("startTimeSeconds"))
            end = float(args.get("endTimeSeconds"))
        except (ValueError, TypeError) as exc:
            raise ValueError("CC forced-alignment window requires numeric bounds") from exc
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or not 0 < end - start <= 30.0:
            raise ValueError("CC forced-alignment window must be 0..30s")
        stream = args.get("subtitleStreamIndex")
        if type(stream) is not int or stream < 0:
            raise ValueError("Explicit nonnegative original English CC subtitle stream required")
        audio_stream = args.get("audioStreamIndex")
        if audio_stream is not None and (type(audio_stream) is not int or audio_stream < 0):
            raise ValueError("Explicit audio stream must be nonnegative")
        if args.get("language", "en") != "en":
            raise ValueError("Local CC alignment supports original English dub only")
        payload = {
            "relativePath": relative_path,
            "startTimeSeconds": start, "endTimeSeconds": end,
            "subtitleStreamIndex": stream, "language": "en",
        }
        if audio_stream is not None:
            payload["audioStreamIndex"] = audio_stream
        cue_end_slack = args.get("cueEndSlackSeconds", 0.0)
        if (isinstance(cue_end_slack, bool)
                or not isinstance(cue_end_slack, (int, float))
                or not math.isfinite(float(cue_end_slack))
                or not 0 <= float(cue_end_slack) <= 1.25):
            raise ValueError("cueEndSlackSeconds must be a finite 0..1.25s number")
        if cue_end_slack:
            payload["cueEndSlackSeconds"] = float(cue_end_slack)
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/local-episode/dub-transcript/cc-forced-align-window",
            payload,
        )

    if action == "local-media.dub-transcript-window":
        relative_path = required_text(
            args,
            "relativePath",
        )
        try:
            start_time = float(args.get("startTimeSeconds"))
            end_time = float(args.get("endTimeSeconds"))
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "local-media.dub-transcript-window requires numeric "
                "startTimeSeconds and endTimeSeconds"
            ) from exception
        if start_time < 0 or end_time <= start_time:
            raise ValueError(
                "dub-transcript-window requires "
                "endTimeSeconds > startTimeSeconds >= 0"
            )
        if end_time - start_time > 180.0:
            raise ValueError(
                "dub-transcript-window diagnostic window must be <= 180 seconds"
            )
        language = str(
            args.get("language") or "en"
        ).strip()
        local_whisperx_only = args.get("localWhisperxOnly", False)
        if not isinstance(local_whisperx_only, bool):
            raise ValueError("localWhisperxOnly must be a boolean")
        model_override = args.get("modelOverride")
        if local_whisperx_only:
            if end_time - start_time > 30.0:
                raise ValueError("Local CPU WhisperX probe must be <=30 seconds")
            if model_override not in (None, "small.en", "medium.en", "large-v3"):
                raise ValueError("Unsupported local WhisperX diagnostic model")
        elif model_override is not None:
            raise ValueError("modelOverride requires localWhisperxOnly=true")
        context_prompt = args.get("contextPrompt")
        if context_prompt is not None:
            if (local_whisperx_only or language != "en"
                    or not isinstance(context_prompt, str)
                    or not context_prompt.strip()
                    or len(context_prompt) > 480
                    or len(context_prompt.split()) > 75
                    or end_time - start_time > 30.0):
                raise ValueError(
                    "contextPrompt requires <=480 chars, <=75 English words, "
                    "<=30sec Groq-only audio window"
                )
        payload = {
            "relativePath": relative_path,
            "language": language,
            "startTimeSeconds": start_time,
            "endTimeSeconds": end_time,
        }
        if local_whisperx_only:
            payload["localWhisperxOnly"] = True
            payload["modelOverride"] = model_override or "medium.en"
        if context_prompt is not None:
            payload["contextPrompt"] = context_prompt.strip()
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/local-episode/dub-transcript/window"
            ),
            payload,
        )

    if action == "local-media.visual-context":
        relative_path = required_text(
            args,
            "relativePath",
        )
        try:
            start_time = float(args.get("startTimeSeconds"))
            end_time = float(args.get("endTimeSeconds"))
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "local-media.visual-context requires numeric "
                "startTimeSeconds and endTimeSeconds"
            ) from exception
        max_samples = args.get("maxSamples", 8)
        try:
            max_samples = int(max_samples)
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "maxSamples must be an integer"
            ) from exception
        if start_time < 0 or end_time <= start_time:
            raise ValueError(
                "visual-context requires endTimeSeconds > startTimeSeconds >= 0"
            )
        if max_samples < 1 or max_samples > 18:
            raise ValueError("maxSamples must be between 1 and 18")
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/local-episode/visual-context"
            ),
            {
                "relativePath": relative_path,
                "startTimeSeconds": start_time,
                "endTimeSeconds": end_time,
                "maxSamples": max_samples,
            },
        )

    if action == "local-media.shot-analysis":
        relative_path = required_text(
            args,
            "relativePath",
        )
        scenes = args.get("scenes")
        if not isinstance(scenes, list) or not scenes:
            raise ValueError(
                "local-media.shot-analysis requires args.scenes"
            )
        if len(scenes) > 30:
            raise ValueError(
                "local-media.shot-analysis supports at most 30 scenes"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/local-episode/shot-analysis"
            ),
            {
                "relativePath": relative_path,
                "scenes": scenes,
            },
        )

    if action == "review.artifacts":
        artifact_type = required_review_artifact_type(args)
        limit = args.get("limit", 100)
        try:
            limit = int(limit)
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "review.artifacts limit must be an integer"
            ) from exception
        if limit < 1 or limit > 500:
            raise ValueError(
                "review.artifacts limit must be between 1 and 500"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/artifacts"
            ),
            {
                "artifactType": artifact_type,
                "limit": limit,
            },
        )

    if action == "media.final-short.promote-source87-episode2-highlights":
        if args:
            raise ValueError("Pinned source87 final export takes no paths or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote-source87-episode2-highlights",
            {},
        )

    if action == "media.final-short.promote-source119-reviewed":
        # A direct repo-based v5 render has a real GitHub control receipt,
        # not a DB mediaJobId. The server independently pins source+SHA.
        fields = (
            "sourceContentId", "candidateIndex", "renderControlIssueNumber",
            "renderRepoFile", "sourceFileName", "expectedSha256",
            "qaEvidencePath", "qaStatus", "overallScore", "hookScore",
            "pacingScore", "criticalDefects",
        )
        for field in fields:
            if field not in args:
                raise ValueError(f"Direct source119 final approval requires {field}")
        if args.get("qaStatus") != "PASS" or args.get("criticalDefects") is not False:
            raise ValueError("Source119 final requires explicit QA PASS/no critical defects")
        payload = {key: args[key] for key in fields}
        existing = args.get("expectedExistingSha256")
        if existing is not None:
            payload["expectedExistingSha256"] = str(existing)
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote-source119-reviewed",
            payload,
        )


    if action == "media.final-short.promote-source119-v57":
        fields = (
            "sourceContentId", "candidateIndex", "renderControlIssueNumber",
            "renderRepoFile", "sourceFileName", "expectedSha256",
            "qaEvidencePath", "qaStatus", "overallScore", "hookScore",
            "pacingScore", "criticalDefects",
        )
        for field in fields:
            if field not in args:
                raise ValueError("Source119 v5.7 final approval requires " + field)
        if args.get("qaStatus") != "PASS" or args.get("criticalDefects") is not False:
            raise ValueError("Source119 v5.7 requires QA PASS and zero critical defects")
        payload = {key: args[key] for key in fields}
        existing = args.get("expectedExistingSha256")
        if existing is not None:
            payload["expectedExistingSha256"] = str(existing)
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote-source119-v57",
            payload,
        )

    if action == "media.final-short.promote-source119-uro-v1":
        fields = (
            "sourceContentId", "candidateIndex", "renderControlIssueNumber",
            "renderRepoFile", "sourceFileName", "expectedSha256",
            "qaEvidencePath", "qaStatus", "overallScore", "hookScore",
            "pacingScore", "criticalDefects",
        )
        for field in fields:
            if field not in args:
                raise ValueError("Source119 Uro v1 final approval requires " + field)
        if args.get("qaStatus") != "PASS" or args.get("criticalDefects") is not False:
            raise ValueError("Source119 Uro v1 requires QA PASS and zero critical defects")
        payload = {key: args[key] for key in fields}
        existing = args.get("expectedExistingSha256")
        if existing is not None:
            payload["expectedExistingSha256"] = str(existing)
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote-source119-uro-v1",
            payload,
        )

    if action == "media.final-short.promote-source119-uro-v3":
        fields = (
            "sourceContentId", "candidateIndex", "renderControlIssueNumber",
            "renderRepoFile", "sourceFileName", "expectedSha256",
            "qaEvidencePath", "qaStatus", "overallScore", "hookScore",
            "pacingScore", "criticalDefects",
        )
        for field in fields:
            if field not in args:
                raise ValueError("Source119 Uro v3 final approval requires " + field)
        if args.get("qaStatus") != "PASS" or args.get("criticalDefects") is not False:
            raise ValueError("Source119 Uro v3 requires QA PASS and zero critical defects")
        payload = {key: args[key] for key in fields}
        existing = args.get("expectedExistingSha256")
        if existing is not None:
            payload["expectedExistingSha256"] = str(existing)
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote-source119-uro-v3",
            payload,
        )

    if action == "media.final-short.promote-source119-uro-v4":
        fields = (
            "sourceContentId", "candidateIndex", "renderControlIssueNumber",
            "renderRepoFile", "sourceFileName", "expectedSha256",
            "qaEvidencePath", "qaStatus", "overallScore", "hookScore",
            "pacingScore", "criticalDefects",
        )
        for field in fields:
            if field not in args:
                raise ValueError("Source119 Uro v4 final approval requires " + field)
        if args.get("qaStatus") != "PASS" or args.get("criticalDefects") is not False:
            raise ValueError("Source119 Uro v4 requires QA PASS and zero critical defects")
        payload = {key: args[key] for key in fields}
        existing = args.get("expectedExistingSha256")
        if existing is not None:
            payload["expectedExistingSha256"] = str(existing)
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote-source119-uro-v4",
            payload,
        )

    if action == "media.final-short.promote":
        # Pure local export into generated/final after model-led QA signoff.
        # No YouTube/publication API mutation is triggered by this action.
        source_content_id = required_int(args, "sourceContentId")
        media_job_id = required_int(args, "mediaJobId")
        candidate_index = args.get("candidateIndex")
        if type(candidate_index) is not int or candidate_index < 0:
            raise ValueError("candidateIndex must be a nonnegative integer")
        source_file = required_text(args, "sourceFileName")
        expected_sha = required_text(args, "expectedSha256")
        qa_evidence = required_text(args, "qaEvidencePath")
        if args.get("qaStatus") != "PASS":
            raise ValueError("media.final-short.promote requires qaStatus PASS")
        if args.get("criticalDefects") is not False:
            raise ValueError("media.final-short.promote requires criticalDefects false")
        payload = {
            "sourceContentId": source_content_id,
            "candidateIndex": candidate_index,
            "mediaJobId": media_job_id,
            "sourceFileName": source_file,
            "expectedSha256": expected_sha,
            "qaStatus": "PASS",
            "criticalDefects": False,
            "qaEvidencePath": qa_evidence,
            "overallScore": args.get("overallScore"),
            "hookScore": args.get("hookScore"),
            "pacingScore": args.get("pacingScore"),
        }
        if args.get("expectedExistingSha256") is not None:
            payload["expectedExistingSha256"] = required_text(
                args, "expectedExistingSha256"
            )
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/final-short/promote",
            payload,
        )

    if action == "review.asr-runtime-diagnostics":
        if args:
            raise ValueError("ASR runtime diagnostics accepts no file or command args")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/review/asr-runtime-diagnostics",
            None,
        )

    if action == "review.metadata":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/metadata"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
            },
        )

    if action == "review.audio-packet-timing":
        artifact_type = required_review_artifact_type(args)
        if artifact_type != "GENERATED_VIDEO":
            raise ValueError(
                "review.audio-packet-timing requires artifactType=GENERATED_VIDEO"
            )
        artifact_id = required_text(args, "artifactId")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/review/audio-packet-timing",
            {"artifactType": artifact_type, "artifactId": artifact_id},
        )

    if action == "review.loudness":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/loudness"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
            },
        )

    if action == "review.mastering-preview":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        if artifact_type != "GENERATED_VIDEO":
            raise ValueError(
                "review.mastering-preview requires artifactType=GENERATED_VIDEO"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/mastering-preview"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
            },
        )

    if action == "review.frames":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        try:
            start_time = float(args.get("startTimeSeconds"))
            end_time = float(args.get("endTimeSeconds"))
            max_samples = int(args.get("maxSamples", 8))
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "review.frames requires numeric start/end and integer maxSamples"
            ) from exception
        if start_time < 0 or end_time <= start_time:
            raise ValueError(
                "review.frames requires endTimeSeconds > startTimeSeconds >= 0"
            )
        if max_samples < 1 or max_samples > 60:
            raise ValueError(
                "review.frames maxSamples must be between 1 and 60"
            )
        max_width = args.get("maxWidth")
        if max_width is not None:
            if type(max_width) is not int or not (240 <= max_width <= 720):
                raise ValueError(
                    "review.frames maxWidth must be an integer 240..720"
                )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/frames"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
                "startTimeSeconds": start_time,
                "endTimeSeconds": end_time,
                "maxSamples": max_samples,
                **({"maxWidth": max_width} if max_width is not None else {}),
            },
        )

    if action == "review.audio":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        if artifact_type != "ANALYSIS_PROXY":
            raise ValueError(
                "review.audio requires artifactType=ANALYSIS_PROXY"
            )
        try:
            start_time = float(args.get("startTimeSeconds"))
            end_time = float(args.get("endTimeSeconds"))
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "review.audio requires numeric start/end"
            ) from exception
        if start_time < 0 or end_time <= start_time:
            raise ValueError(
                "review.audio requires endTimeSeconds > startTimeSeconds >= 0"
            )
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/review/audio",
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
                "startTimeSeconds": start_time,
                "endTimeSeconds": end_time,
            },
        )

    if action == "review.audio-transcript-full":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        if artifact_type != "ANALYSIS_PROXY":
            raise ValueError(
                "review.audio-transcript-full requires artifactType=ANALYSIS_PROXY"
            )
        verification_model = str(
            args.get("verificationModel") or "large-v3"
        ).strip()
        language = str(args.get("language") or "en").strip()
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/audio-transcript-full"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
                "language": language,
                "verificationModel": verification_model,
            },
        )

    if action == "review.audio-transcript":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        if artifact_type != "ANALYSIS_PROXY":
            raise ValueError(
                "review.audio-transcript requires artifactType=ANALYSIS_PROXY"
            )
        try:
            start_time = float(args.get("startTimeSeconds"))
            end_time = float(args.get("endTimeSeconds"))
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "review.audio-transcript requires numeric start/end"
            ) from exception
        if start_time < 0 or end_time <= start_time:
            raise ValueError(
                "review.audio-transcript requires endTimeSeconds > startTimeSeconds >= 0"
            )
        if end_time - start_time > 45.0:
            raise ValueError(
                "review.audio-transcript window must be <= 45 seconds"
            )
        verification_model = str(
            args.get("verificationModel") or "large-v3"
        ).strip()
        language = str(args.get("language") or "en").strip()
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/audio-transcript"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
                "startTimeSeconds": start_time,
                "endTimeSeconds": end_time,
                "language": language,
                "verificationModel": verification_model,
            },
        )

    if action == "review.shots":
        artifact_type = required_review_artifact_type(args)
        artifact_id = required_text(args, "artifactId")
        scenes = args.get("scenes")
        if not isinstance(scenes, list) or not scenes:
            raise ValueError(
                "review.shots requires args.scenes"
            )
        if len(scenes) > 30:
            raise ValueError(
                "review.shots supports at most 30 scenes"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/review/shots"
            ),
            {
                "artifactType": artifact_type,
                "artifactId": artifact_id,
                "scenes": scenes,
            },
        )

    if action == "episode.ingest":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "episode.ingest requires args.payload"
            )
        return HttpCall(
            "POST",
            f"{SPRING_BASE_URL}/api/v1/anime-episodes/ingest",
            payload,
        )

    if action == "source.segments":
        source_content_id = required_int(
            args,
            "sourceContentId",
        )
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}"
                f"/api/v1/source-content/{source_content_id}/segments"
            ),
        )

    if action == "episode.preprocess-batch":
        source_content_ids = args.get("sourceContentIds")
        if not isinstance(source_content_ids, list) or not source_content_ids:
            raise ValueError(
                "episode.preprocess-batch requires args.sourceContentIds"
            )
        if len(source_content_ids) > 100:
            raise ValueError(
                "episode.preprocess-batch supports at most 100 episodes"
            )
        normalized_ids = []
        for value in source_content_ids:
            try:
                source_content_id = int(value)
            except (TypeError, ValueError) as exception:
                raise ValueError(
                    "sourceContentIds must contain only positive integers"
                ) from exception
            if source_content_id <= 0:
                raise ValueError(
                    "sourceContentIds must contain only positive integers"
                )
            if source_content_id not in normalized_ids:
                normalized_ids.append(source_content_id)
        return HttpCall(
            "POST",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/anime-source-content/preprocess-batch"
            ),
            normalized_ids,
        )

    source_base = None
    if action.startswith(("episode.", "moment.", "recap.")):
        source_content_id = required_int(
            args,
            "sourceContentId",
        )
        source_base = (
            f"{SPRING_BASE_URL}"
            f"/api/v1/anime-source-content"
            f"/{source_content_id}"
        )

    if action == "episode.preprocess":
        return HttpCall("POST", f"{source_base}/preprocess")
    if action == "episode.transcript-window-cache":
        # An existing Spring endpoint performs an idempotent, localized
        # transcription-window cache/repair. The caller is responsible for
        # verifying the returned engine is WHISPER_X before using it as
        # caption timing authority; the configured worker may use Groq.
        try:
            start_time = float(args.get("startTimeSeconds"))
            end_time = float(args.get("endTimeSeconds"))
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "episode.transcript-window-cache requires numeric "
                "startTimeSeconds and endTimeSeconds"
            ) from exception
        if (
            not math.isfinite(start_time)
            or not math.isfinite(end_time)
            or start_time < 0
            or end_time <= start_time
            or end_time - start_time > 180.0
        ):
            raise ValueError(
                "transcript-window-cache requires a finite positive "
                "window of at most 180 seconds"
            )
        return HttpCall(
            "POST",
            (
                f"{source_base}/dub-transcript/cache?"
                + urlencode(
                    {
                        "startTimeSeconds": start_time,
                        "endTimeSeconds": end_time,
                    }
                )
            ),
        )
    if action == "episode.transcript-preprocess":
        payload = {}
        if args.get("chunkSeconds") is not None:
            payload["chunkSeconds"] = float(args["chunkSeconds"])
        if args.get("overlapSeconds") is not None:
            payload["overlapSeconds"] = float(args["overlapSeconds"])
        return HttpCall(
            "POST",
            f"{source_base}/dub-transcript/preprocess",
            payload,
        )
    if action == "episode.transcript-verification-context":
        return HttpCall(
            "GET",
            f"{source_base}/dub-transcript/verification-context",
        )
    if action == "episode.transcript-verification":
        return HttpCall(
            "GET",
            f"{source_base}/dub-transcript/verification",
        )
    if action == "episode.transcript-verification.submit":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            repo_path = args.get("repoFile")
            if repo_path:
                payload = repo_file_json(
                    str(repo_path),
                    args.get("ref"),
                )
        if not isinstance(payload, dict):
            raise ValueError(
                "episode.transcript-verification.submit requires "
                "args.payload or args.repoFile"
            )
        return HttpCall(
            "POST",
            f"{source_base}/dub-transcript/verification",
            payload,
        )
    if action == "recap.series.register":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            repo_path = args.get("repoFile")
            if repo_path:
                repo_path = str(repo_path).strip()
                # No arbitrary file reads or remote URLs: persisted editor-authored JSON only.
                if (not repo_path.startswith("docs/short-production-runs/")
                        or not repo_path.endswith(".json")
                        or ".." in repo_path or "\\" in repo_path):
                    raise ValueError("recap.series.register requires an allowlisted run JSON")
                payload = repo_file_json(repo_path, args.get("ref"))
        if not isinstance(payload, dict):
            raise ValueError("recap.series.register requires args.payload or args.repoFile")
        if not isinstance(payload.get("parts"), list):
            raise ValueError("recap.series.register requires a parts array")
        if len(payload["parts"]) < 2 or len(payload["parts"]) > 12:
            raise ValueError("recap.series.register requires 2-12 parts")
        return HttpCall("POST", f"{source_base}/recap-series", payload)

    if action == "recap.series.get":
        revision = required_text(args, "seriesRevision")
        if len(revision) > 64 or not all(
                letter.isascii() and (letter.isalnum() or letter in "._-")
                for letter in revision):
            raise ValueError("recap.series.get requires a safe seriesRevision")
        return HttpCall(
            "GET",
            f"{source_base}/recap-series/{quote(revision, safe='')}",
        )

    if action == "episode.status":
        return HttpCall("GET", f"{source_base}/process")
    if action == "episode.editorial-context":
        return HttpCall(
            "GET",
            f"{source_base}/editorial-context",
        )
    if action == "episode.analysis-proxy":
        return HttpCall(
            "POST",
            f"{source_base}/analysis-proxy",
        )
    if action == "episode.intelligence.submit":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "episode.intelligence.submit requires args.payload"
            )
        return HttpCall(
            "POST",
            f"{source_base}/episode-intelligence",
            payload,
        )
    if action == "episode.creative":
        return HttpCall("POST", f"{source_base}/creative")

    if action == "moment.editorial-package.get":
        return HttpCall(
            "GET",
            f"{source_base}/moment-hook-candidates",
        )
    if action == "moment.editorial-package.submit":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            repo_path = args.get("repoFile")
            if repo_path:
                payload = repo_file_json(
                    str(repo_path),
                    args.get("ref"),
                )
        if not isinstance(payload, dict):
            raise ValueError(
                "moment.editorial-package.submit requires "
                "args.payload or args.repoFile"
            )
        return HttpCall(
            "POST",
            f"{source_base}/moment-hook-candidates",
            payload,
        )
    if action == "moment.editorial-script.get":
        candidate_key = quote(
            required_text(args, "candidateKey"),
            safe="",
        )
        return HttpCall(
            "GET",
            (
                f"{source_base}"
                "/moment-hook-scripts/"
                f"{candidate_key}"
            ),
        )
    if action == "moment.editorial-script.submit":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            repo_path = args.get("repoFile")
            if repo_path:
                payload = repo_file_json(
                    str(repo_path),
                    args.get("ref"),
                )
        if not isinstance(payload, dict):
            raise ValueError(
                "moment.editorial-script.submit requires "
                "args.payload or args.repoFile"
            )
        return HttpCall(
            "POST",
            f"{source_base}/moment-hook-scripts",
            payload,
        )
    if action == "moment.plan":
        return HttpCall(
            "POST",
            f"{source_base}/moment-hook/plan",
        )
    if action == "moment.materialized-candidates":
        return HttpCall(
            "GET",
            f"{source_base}/moment-hook/materialized-candidates",
        )
    if action == "moment.jobs":
        status = args.get("status")
        query = ""
        if status is not None:
            status_text = str(status).strip()
            if status_text:
                query = "?" + urlencode(
                    {"status": status_text}
                )
        return HttpCall(
            "GET",
            f"{source_base}/moment-hook/jobs{query}",
        )
    if action == "moment.queue":
        candidate_key = quote(
            required_text(args, "candidateKey"),
            safe="",
        )
        force_replan = bool(args.get("forceReplan", False))
        query = urlencode(
            {
                "forceReplan": str(force_replan).lower(),
            }
        )
        return HttpCall(
            "POST",
            (
                f"{source_base}/moment-hook/queue/"
                f"{candidate_key}?{query}"
            ),
        )
    if action == "moment.retry":
        media_job_id = required_int(args, "mediaJobId")
        if media_job_id <= 0:
            raise ValueError("moment.retry requires a positive mediaJobId")
        return HttpCall(
            "POST",
            f"{source_base}/moment-hook/jobs/{media_job_id}/retry",
        )
    if action == "moment.queue-all":
        return HttpCall(
            "POST",
            f"{source_base}/moment-hook/queue-all",
        )
    if action == "moment.final-plan.get":
        candidate_key = quote(
            required_text(args, "candidateKey"),
            safe="",
        )
        return HttpCall(
            "GET",
            (
                f"{source_base}"
                "/moment-hook-final-editorial-plans/"
                f"{candidate_key}"
            ),
        )
    if action == "moment.final-plan.preview":
        candidate_key = quote(
            required_text(args, "candidateKey"),
            safe="",
        )
        return HttpCall(
            "GET",
            (
                f"{source_base}"
                "/moment-hook/final-editorial-plan-preview/"
                f"{candidate_key}"
            ),
        )
    if action == "moment.final-plan.submit":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            repo_path = args.get("repoFile")
            if repo_path:
                payload = repo_file_json(
                    str(repo_path),
                    args.get("ref"),
                )
        if not isinstance(payload, dict):
            raise ValueError(
                "moment.final-plan.submit requires "
                "args.payload or args.repoFile"
            )
        return HttpCall(
            "POST",
            (
                f"{source_base}"
                "/moment-hook-final-editorial-plans"
            ),
            payload,
        )

    if action == "notification.status":
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/notifications/status"
            ),
        )

    if action == "notification.event":
        event_id = required_int(args, "eventId")
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/notifications/events/"
                f"{event_id}"
            ),
        )

    if action == "notification.send":
        kind = required_text(
            args,
            "kind",
        ).upper()
        if kind not in {
            "INFO",
            "APPROVAL_REQUIRED",
            "ACTION_REQUIRED",
        }:
            raise ValueError(
                "notification.send kind must be "
                "INFO, APPROVAL_REQUIRED, or ACTION_REQUIRED"
            )

        title = required_text(args, "title")
        message = args.get("message")
        if message is not None:
            message = str(message).strip() or None

        action_label = args.get("actionLabel")
        if action_label is not None:
            action_label = str(action_label).strip() or None

        action_url = args.get("actionUrl")
        if action_url is not None:
            action_url = str(action_url).strip() or None

        return HttpCall(
            "POST",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/notifications/events"
            ),
            {
                "notificationKind": kind,
                "sourceSystem": "chatgpt-control-agent",
                "title": title,
                "message": message,
                "actionLabel": action_label,
                "actionUrl": action_url,
                "metadata": {},
            },
        )

    if action == "media.jobs":
        query_values: dict[str, Any] = {}
        status = args.get("status")
        if status is not None and str(status).strip():
            query_values["status"] = str(status).strip().upper()
        source_content_id = args.get("sourceContentId")
        if source_content_id is not None:
            query_values["sourceContentId"] = required_int(
                args,
                "sourceContentId",
            )
        query = (
            "?" + urlencode(query_values)
            if query_values
            else ""
        )
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/admin/anime/media-jobs"
                f"{query}"
            ),
        )

    if action == "media.job":
        media_job_id = required_int(
            args,
            "mediaJobId",
        )
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/admin/anime/media-jobs/"
                f"{media_job_id}"
            ),
        )

    if action in {
        "episode.analysis-proxy-remote-access",
        "episode.analysis-proxy-remote-ensure",
        "episode.analysis-proxy-remote-delete",
    }:
        source_content_id = required_int(args, "sourceContentId")
        url = (
            f"{SPRING_BASE_URL}/api/v1/anime-source-content/"
            f"{source_content_id}/analysis-proxy/remote-access"
        )
        if action == "episode.analysis-proxy-remote-ensure":
            return HttpCall("POST", url, {})
        if action == "episode.analysis-proxy-remote-delete":
            return HttpCall("DELETE", url)
        return HttpCall("GET", url)

    if action == "media.generated-video-access-ensure":
        output_file_name = required_text(
            args,
            "outputFileName",
        )
        payload = {
            "outputFileName": output_file_name,
        }
        if args.get("durationSeconds") is not None:
            payload["durationSeconds"] = required_int(
                args,
                "durationSeconds",
            )
        return HttpCall(
            "POST",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/admin/anime/generated-videos/rendered-access"
            ),
            payload,
        )

    if action == "media.rendered-access":
        media_job_id = required_int(
            args,
            "mediaJobId",
        )
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/admin/anime/media-jobs/"
                f"{media_job_id}/rendered-access"
            ),
        )

    if action == "media.rendered-access-ensure":
        media_job_id = required_int(
            args,
            "mediaJobId",
        )
        return HttpCall(
            "POST",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/admin/anime/media-jobs/"
                f"{media_job_id}/rendered-access"
            ),
            {},
        )

    if action == "media.notification-test":
        media_job_id = required_int(
            args,
            "mediaJobId",
        )
        return HttpCall(
            "POST",
            (
                f"{SPRING_BASE_URL}"
                "/api/v1/admin/anime/media-jobs/"
                f"{media_job_id}/notifications/test"
            ),
            {},
        )

    if action == "media.render":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "media.render requires args.payload"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/render-creative"
            ),
            payload,
        )

    if action == "media.visual-finish-benchmark":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "media.visual-finish-benchmark requires args.payload"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/visual-finish-benchmark"
            ),
            payload,
        )

    if action == "media.stickman-hero-art.render":
        if args:
            raise ValueError("Original stickman hero still renderer accepts no arbitrary options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-hero-art/render",
            {},
        )

    if action == "media.stickman-hero-art.inspect":
        if args:
            raise ValueError("Original stickman hero inspection requires empty args")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-hero-art/inspect",
        )

    if action in {
        "media.stickman-hero-art.preview-run",
        "media.stickman-hero-art.preview-throw",
        "media.stickman-hero-art.preview-bus",
        "media.stickman-hero-art.preview-sheet",
    }:
        if args:
            raise ValueError("Original stickman hero static preview accepts no path or options")
        kind = action.rsplit("preview-", 1)[-1]
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-hero-art/preview-{kind}",
        )

    if action == "media.stickman-run-reference.render":
        if args:
            raise ValueError("Stickman RUN still accepts no script, path, URL or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-run-reference/render",
            {},
        )

    if action == "media.stickman-run-reference.inspect":
        if args:
            raise ValueError("Stickman still inspection accepts no options")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-run-reference/inspect",
        )

    if action == "media.stickman-run-reference.preview":
        if args:
            raise ValueError("Stickman still preview accepts no options")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-run-reference/preview",
        )

    if action in {
        "media.stickman-film01.premium-reference-still-v2.render",
        "media.stickman-film01.premium-reference-still-v2.inspect",
        "media.stickman-film01.premium-reference-still-v2.preview",
    }:
        if args:
            raise ValueError("Film01 premium V2 art POC takes no paths, scripts or options")
        operation=action.rsplit(".",1)[-1]
        method="POST" if operation=="render" else "GET"
        return HttpCall(
            method,
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-film01/premium-reference-still-v2/{operation}",
            {} if operation=="render" else None,
        )

    if action in {
        "media.stickman-film01.premium-reference-still-v1.render",
        "media.stickman-film01.premium-reference-still-v1.inspect",
        "media.stickman-film01.premium-reference-still-v1.preview",
    }:
        if args:
            raise ValueError("Film01 premium art POC takes no paths, scripts or options")
        operation = action.rsplit(".", 1)[-1]
        method = "POST" if operation == "render" else "GET"
        return HttpCall(
            method,
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-film01/premium-reference-still-v1/{operation}",
            {} if operation == "render" else None,
        )

    if action == "media.stickman-film01.premium-v1.render":
        if args:
            raise ValueError("Premium Film01 POC takes no external paths/options")
        return HttpCall("POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-film01/premium-v1/render", {})

    if action == "media.stickman-film01.premium-v1.preview":
        if args:
            raise ValueError("Premium Film01 POC preview takes no options")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-film01/premium-v1/preview")

    if action == "media.stickman-film01.mirror-acting-v1.render":
        if args:
            raise ValueError("Film01 original SVG acting benchmark accepts no external inputs")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-film01/mirror-acting-v1/render",
            {},
        )

    if action == "media.stickman-film01.mirror-acting-v1.preview":
        if args:
            raise ValueError("Film01 SVG acting preview accepts no options")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-film01/mirror-acting-v1/preview",
        )

    if action == "media.ep03.remotion-preview30-v3.render":
        if args:
            raise ValueError("EP003 v3 motion-graphics/SFX render accepts no options")
        return HttpCall(
            "POST",
            f"{STICKMAN_RENDERER_BASE_URL}/api/v1/ep03/remotion-preview30-v3/render",
            {},
        )

    if action == "media.ep03.remotion-preview30.render":
        if args:
            raise ValueError("EP003 Remotion preview takes no options")
        return HttpCall(
            "POST",
            f"{STICKMAN_RENDERER_BASE_URL}/api/v1/ep03/remotion-preview30/render",
            {},
        )

    if action == "media.stickman-svg-motion-v1.render":
        if args:
            raise ValueError("Vector-motion render takes no script, path, URLs or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-svg-motion-v1/render",
            {},
        )

    if action == "media.stickman-svg-motion-v1.preview":
        if args:
            raise ValueError("Vector-motion preview takes no options")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-svg-motion-v1/preview",
        )

    if action == "media.forest-png-compare-v2.render":
        if args:
            raise ValueError("Forest alpha-registered comparison takes no arguments")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-png-svg-compare-v2/render",
            {})

    if action in ("media.forest-png-compare-v2.inspect-png",
                  "media.forest-png-compare-v2.inspect-svg"):
        if args:
            raise ValueError("Forest V2 inspection takes no arguments")
        suffix = "png" if action.endswith("-png") else "svg"
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-png-svg-compare-v2/inspect/{suffix}")

    if action == "media.forest-png-compare.render":
        if args:
            raise ValueError("Forest fair static compare accepts no caller-supplied paths or data")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-png-svg-compare-v1/render",
            {})

    if action in ("media.forest-png-compare.inspect-png",
                  "media.forest-png-compare.inspect-svg"):
        if args:
            raise ValueError("Forest compare inspection takes no arguments")
        suffix = "png" if action.endswith("-png") else "svg"
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-png-svg-compare-v1/inspect/{suffix}")

    if action == "media.forest-v2-reference.frame-zero-extract-left-tree":
        if args:
            raise ValueError("Reference-pixel original left tree has no free source options")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/frame-zero-extract-original-left-tree", {})

    if action == "media.forest-v2-reference.frame-zero-inspect-left-tree":
        if args:
            raise ValueError("Fixed original source tree readback takes no parameters")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/frame-zero-original-left-tree-inspect")

    if action == "media.multiplane.connected-worlds.render":
        if set(args)!={"flightId","worlds","connections","flight"}:
            raise ValueError("Connected-world render requires flightId, worlds, connections, flight")
        fid=args.get("flightId")
        if not isinstance(fid,str) or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",fid):
            raise ValueError("Invalid connected-world flight ID")
        worlds=args.get("worlds")
        edges=args.get("connections")
        if (not isinstance(worlds,list) or not 2<=len(worlds)<=8
            or not isinstance(edges,list) or len(edges)!=len(worlds)-1):
            raise ValueError("Bounded sequential connected-world graph required")
        if any(not isinstance(w,dict) or set(w)!={"id","scene"} for w in worlds):
            raise ValueError("Every connected-world node requires ID and source-pinned scene")
        if any(not isinstance(edge,dict) or set(edge)!={
            "fromWorld","toWorld","openingHostLayerId","sourceEllipse",
            "behindOpeningLayerIds","behindOpeningGapZ","rearClearanceSlope",
            "entryOrientationDegrees","entryScale"} for edge in edges):
            raise ValueError("Each connection requires fully described geometry")
        flight=args.get("flight")
        if not isinstance(flight,dict) or set(flight)!={
            "durationSeconds","fps","outputSize","keyframes"}:
            raise ValueError("Expected bounded connected-world camera timeline")
        if flight.get("outputSize") not in ([1920,1080],[1600,900],[1280,720],[960,540]):
            raise ValueError("Invalid connected-world output resolution")
        duration=flight.get("durationSeconds")
        fps=flight.get("fps")
        if (type(duration) not in (int,float) or not math.isfinite(duration)
            or not 2<=duration<=18 or type(fps) is not int
            or not 8<=fps<=24 or duration*fps>288):
            raise ValueError("Invalid connected-world duration or frame count")
        keys=flight.get("keyframes")
        if not isinstance(keys,list) or not 2<=len(keys)<=24:
            raise ValueError("Connected-world camera needs 2-24 keyframes")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-connected-worlds/render",args)

    if action in ("media.multiplane.connected-worlds.inspect","media.multiplane.connected-worlds.verify"):
        required={"flightId","which"} if action.endswith(".inspect") else {"flightId"}
        if set(args)!=required or not isinstance(args.get("flightId"),str) or not re.fullmatch(
            r"flight-[a-z0-9][a-z0-9-]{1,54}",args["flightId"]):
            raise ValueError("Invalid connected-world flight readback")
        if action.endswith(".inspect"):
            if type(args["which"]) is not int or not 0<=args["which"]<=5:
                raise ValueError("Connected-world sample index must be 0..5")
            return HttpCall("GET",
                f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-connected-worlds/inspect/{args['flightId']}/{args['which']}")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-connected-worlds/verify/{args['flightId']}")

    if action == "media.multiplane.physical-corridor.render":
        if set(args)!={"flightId","portalScene","destinationFull","flight"}:
            raise ValueError("Expected physical-corridor flightId and two source-locked worlds")
        fid=args.get("flightId")
        if not isinstance(fid,str) or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",fid):
            raise ValueError("Invalid corridor flightId")
        if not isinstance(args["portalScene"],dict) or not isinstance(args["destinationFull"],dict):
            raise ValueError("Physical corridor requires valid source-backed scene objects")
        f=args["flight"]
        if (not isinstance(f,dict) or set(f)!={"durationSeconds","fps","outputSize","endZ",
              "pastoralBaseZ","pastoralDepthSpread","rearClearanceSlope"}):
            raise ValueError("Expected exact physically static corridor settings")
        if f["outputSize"] not in ([1920,1080],[1600,900],[1280,720]):
            raise ValueError("Unsupported native resolution")
        if type(f["fps"]) is not int or not 12 <= f["fps"] <= 24:
            raise ValueError("Invalid FPS")
        for name,lo,hi in (("durationSeconds",6,13),("endZ",36,347),
                           ("pastoralBaseZ",110,350),("pastoralDepthSpread",.001,.5),
                           ("rearClearanceSlope",.22,1.2)):
            value=f[name]
            if type(value) not in (int,float) or not math.isfinite(value) or not lo<=value<=hi:
                raise ValueError("Physical corridor setting must be finite and bounded")
        if f["fps"]*f["durationSeconds"]>240:
            raise ValueError("Too many HD corridor frames")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-physical-corridor/render",args)

    if action in ("media.multiplane.physical-corridor.inspect","media.multiplane.physical-corridor.verify"):
        expected={"flightId","which"} if action.endswith(".inspect") else {"flightId"}
        if (set(args)!=expected or not isinstance(args.get("flightId"),str)
            or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",args["flightId"])):
            raise ValueError("Invalid physical corridor inspect/verify parameters")
        suffix="inspect" if action.endswith(".inspect") else "verify"
        if suffix=="inspect":
            if type(args["which"]) is not int or not 0<=args["which"]<=5:
                raise ValueError("Expected six-sample index")
            return HttpCall("GET",
                f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-physical-corridor/inspect/{args['flightId']}/{args['which']}")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-physical-corridor/verify/{args['flightId']}")

    if action == "media.multiplane.portal-flight.render":
        if set(args) != {"flightId","portalScene","destinationFull","flight"}:
            raise ValueError("HD portal flight requires flightId, portalScene, destinationFull, flight")
        if not isinstance(args["flightId"],str) or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",args["flightId"]):
            raise ValueError("Unsafe immutable HD flight ID")
        for name in ("portalScene","destinationFull"):
            value=args[name]
            if not isinstance(value,dict):
                raise ValueError("Expected SHA-pinned input scenes")
        settings=args["flight"]
        if (not isinstance(settings,dict) or set(settings)!={
                "durationSeconds","fps","outputSize","approachEndXYZ",
                "portalExpandStartSeconds","portalExpandEndSeconds","destinationEndXYZ"}):
            raise ValueError("Invalid HD portal flight settings")
        if settings["outputSize"] not in ([1920,1080],[1600,900],[1280,720]):
            raise ValueError("Only approved HD frame sizes allowed")
        fps=settings["fps"]
        if type(fps) is not int or not 12<=fps<=24:
            raise ValueError("Unsafe HD FPS")
        for key,low,high in (
                ("durationSeconds",5,12),
                ("portalExpandStartSeconds",2,12),
                ("portalExpandEndSeconds",2,12)):
            val=settings[key]
            if type(val) not in (int,float) or not math.isfinite(val) or not low<=val<=high:
                raise ValueError("Invalid numeric HD flight parameter")
        if settings["durationSeconds"]*fps>240:
            raise ValueError("Too many Windows HD frames")
        for key in ("approachEndXYZ","destinationEndXYZ"):
            v=settings[key]
            if (not isinstance(v,list) or len(v)!=3 or
                    any(type(x) not in (int,float) or not math.isfinite(x)
                        or not -20<=x<=20 for x in v)):
                raise ValueError("Invalid bounded HD XYZ")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-portal-flight/render",args)

    if action in ("media.multiplane.portal-flight.inspect","media.multiplane.portal-flight.verify"):
        if (set(args) != ({"flightId","which"} if action.endswith(".inspect") else {"flightId"})
            or not isinstance(args.get("flightId"),str)
            or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",args["flightId"])):
            raise ValueError("Expected safe HD flight ID")
        if action.endswith(".inspect"):
            if type(args["which"]) is not int or not 0<=args["which"]<=5:
                raise ValueError("HD preview index 0..5 required")
            return HttpCall("GET",
                f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-portal-flight/inspect/{args['flightId']}/{args['which']}")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-portal-flight/verify/{args['flightId']}")

    if action == "media.multiplane.portal-scene.render":
        if set(args) != {"revision","scene","destination","portal"}:
            raise ValueError("Portal scene requires revision, scene, destination and portal")
        if not isinstance(args.get("revision"),str) or not re.fullmatch(r"scene-[a-z0-9][a-z0-9-]{1,54}",args["revision"]):
            raise ValueError("Unsafe portal revision")
        for scene_key in ("scene","destination"):
            scene = args[scene_key]
            if (not isinstance(scene,dict)
                    or set(scene) not in ({"revision","canvas","layers"},{"revision","canvas","layers","background"})
                    or not isinstance(scene.get("layers"),list)
                    or not 1<=len(scene["layers"])<=48):
                raise ValueError("Expected a bounded SHA-pinned scene")
        portal=args["portal"]
        if (not isinstance(portal,dict) or set(portal)!={"hostLayerId","sourceEllipse"}
                or not isinstance(portal.get("hostLayerId"),str)
                or not isinstance(portal.get("sourceEllipse"),dict)
                or set(portal["sourceEllipse"])!={"centerX","centerY","radiusX","radiusY"}):
            raise ValueError("Unsafe portal host/aperture shape")
        for value in portal["sourceEllipse"].values():
            if type(value) not in (int,float) or not math.isfinite(value):
                raise ValueError("Finite portal ellipse geometry required")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-portal-scene/render",args)

    if action in ("media.multiplane.portal-scene.inspect","media.multiplane.portal-scene.verify"):
        if (set(args)!={"revision"} or not isinstance(args["revision"],str)
                or not re.fullmatch(r"scene-[a-z0-9][a-z0-9-]{1,54}",args["revision"])):
            raise ValueError("Safe portal revision required")
        suffix = "inspect" if action.endswith(".inspect") else "verify"
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-portal-scene/{suffix}/{args['revision']}")

    if action == "media.multiplane.world-transition.render":
        if set(args) != {"filmId", "clips", "fadeFrames"}:
            raise ValueError("Expected filmId, clips and fadeFrames")
        if not isinstance(args["filmId"], str) or not re.fullmatch(r"film-[a-z0-9][a-z0-9-]{1,54}", args["filmId"]):
            raise ValueError("Invalid film ID")
        if type(args["fadeFrames"]) is not int or not 3 <= args["fadeFrames"] <= 15:
            raise ValueError("Fade frames must be an integer 3..15")
        clips=args["clips"]
        if not isinstance(clips,list) or not 2<=len(clips)<=6:
            raise ValueError("Two to six source clips required")
        for clip in clips:
            if not isinstance(clip,dict) or set(clip) != {"flightId","startFrame","frameCount"}:
                raise ValueError("Invalid source flight clip shape")
            if (not isinstance(clip["flightId"],str)
                    or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",clip["flightId"])
                    or type(clip["startFrame"]) is not int or clip["startFrame"]<0
                    or type(clip["frameCount"]) is not int or clip["frameCount"]<12):
                raise ValueError("Invalid bounded source clip")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-world-transition/render", args)

    if action == "media.multiplane.world-transition.inspect":
        if (set(args) != {"filmId","which"} or type(args["which"]) is not int
                or not 0<=args["which"]<=5
                or not isinstance(args["filmId"],str)
                or not re.fullmatch(r"film-[a-z0-9][a-z0-9-]{1,54}",args["filmId"])):
            raise ValueError("Expected safe filmId and preview index 0..5")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-world-transition/inspect/{args['filmId']}/{args['which']}")

    if action == "media.multiplane.world-transition.verify":
        if (set(args) != {"filmId"} or not isinstance(args["filmId"],str)
                or not re.fullmatch(r"film-[a-z0-9][a-z0-9-]{1,54}",args["filmId"])):
            raise ValueError("Expected a safe filmId")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-world-transition/verify/{args['filmId']}")

    if action == "media.multiplane-scene.camera-flight.render":
        if set(args) != {"flightId", "scene", "flight"} or not isinstance(args.get("scene"), dict) or not isinstance(args.get("flight"), dict):
            raise ValueError("Expected flightId, generic source-pinned scene and camera settings")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-scene/camera-flight/render", args)

    if action == "media.multiplane-scene.camera-flight.inspect":
        if set(args) != {"flightId", "which"} or type(args["which"]) is not int or not 0<=args["which"]<=5:
            raise ValueError("Expected flightId and preview image index 0..5")
        if not isinstance(args["flightId"], str) or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",args["flightId"]):
            raise ValueError("Unsafe flight id")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-scene/camera-flight/inspect/{args['flightId']}/{args['which']}")

    if action == "media.multiplane-scene.camera-flight.verify":
        if set(args) != {"flightId"} or not isinstance(args["flightId"],str) or not re.fullmatch(r"flight-[a-z0-9][a-z0-9-]{1,54}",args["flightId"]):
            raise ValueError("Expected safe flightId only")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-scene/camera-flight/verify/{args['flightId']}")

    if action == "media.multiplane-scene.prepare-from-reference":
        if (set(args) != {"packId", "source", "layers"}
                or not isinstance(args.get("layers"), list)
                or not 2 <= len(args["layers"]) <= 32
                or not isinstance(args.get("source"), dict)):
            raise ValueError("Expected safe art pack ID, source and 2..32 mask layers")
        if not re.fullmatch(r"pack-[a-z0-9][a-z0-9-]{2,54}", str(args["packId"])):
            raise ValueError("Invalid immutable art-pack ID")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-scene/prepare-from-reference", args)

    if action == "media.multiplane-scene.render":
        if (set(args) not in ({"revision", "canvas", "layers"},
                              {"revision", "canvas", "layers", "background"})
                or not isinstance(args.get("layers"), list)
                or not isinstance(args.get("canvas"), list)):
            raise ValueError("Generic scene requires revision, canvas, layers, optional background")
        if len(args["layers"]) < 1 or len(args["layers"]) > 48:
            raise ValueError("Generic scene expects 1..48 cutout layers")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-scene/render", args)

    if action in ("media.multiplane-scene.inspect", "media.multiplane-scene.verify"):
        if set(args) != {"revision"} or not isinstance(args["revision"], str):
            raise ValueError("Generic scene readback requires revision only")
        if not re.fullmatch(r"scene-[a-z0-9][a-z0-9-]{1,54}", args["revision"]):
            raise ValueError("Invalid scene revision slug")
        end = "inspect" if action.endswith(".inspect") else "verify"
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-scene/{end}/{args['revision']}")

    if action == "media.forest-v8.rock-poses.render":
        if set(args) != {"revision", "rocks"} or not isinstance(args.get("rocks"), list):
            raise ValueError("V8 rock pose render requires revision and two rock records")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/v8-rock-poses/render", args)

    if action in ("media.forest-v8.rock-poses.inspect", "media.forest-v8.rock-poses.verify"):
        if set(args) != {"revision"} or not isinstance(args["revision"], str):
            raise ValueError("V8 rock inspect/replay requires a revision slug only")
        if not re.fullmatch(r"r4-[a-z0-9-]{1,38}", args["revision"]):
            raise ValueError("Invalid V8 rock pose revision")
        endpoint = "inspect" if action.endswith(".inspect") else "verify"
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/v8-rock-poses/{endpoint}/{args['revision']}")

    if action == "media.forest-v2-reference.scenery-only-render":
        if args:
            raise ValueError("Fixed five-source scenery render accepts no arbitrary paths or poses")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-render", {})

    if action == "media.forest-v2-reference.scenery-only-inspect":
        if set(args) != {"view"} or args.get("view") not in {"opening","comparison","source-mask"}:
            raise ValueError("Only a fixed scenery-only opening, comparison or mask image may be read")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-inspect/{args['view']}")

    if action == "media.forest-v2-reference.scenery-only-verify":
        if args:
            raise ValueError("Scenery-only replay does not accept user parameters")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-verify")

    if action == "media.forest-v2-reference.frame-zero-next":
        if args:
            raise ValueError("Frame-zero step accepts no user coordinates, camera changes or paths")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/frame-zero-next-layer", {})

    if action == "media.forest-v2-reference.frame-zero-replay-verify":
        if args:
            raise ValueError("Frame-zero replay accepts no parameters")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/frame-zero-replay-verify")

    if action == "media.forest-v2-reference.frame-zero-inspect":
        if set(args) != {"step", "mode"} or type(args["step"]) is not int or not (0 <= args["step"] <= 12) or args["mode"] not in ("full","crop"):
            raise ValueError("Exactly one fixed index 0..12 and mode full/crop are permitted")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/frame-zero-inspect/{args['step']}/{args['mode']}")

    if action == "media.forest-v2-reference.visual-fit-camera-qa":
        if args:
            raise ValueError("Fixed-world scenic camera previews do not accept user paths or pose overrides")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/visual-fit-camera-qa", {})

    if action == "media.forest-v2-reference.visual-fit-camera-replay-verify":
        if args:
            raise ValueError("Camera preflight replay accepts no caller data")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/visual-fit-camera-replay-verify")

    if action == "media.forest-v2-reference.inspect-visual-fit-camera":
        if set(args) != {"label"} or args.get("label") not in {"opening", "near", "middle", "late"}:
            raise ValueError("Only four fixed camera pose labels are permitted")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/visual-fit-camera-inspect/{args['label']}")

    if action == "media.forest-v2-reference.visual-fit-propose":
        if args:
            raise ValueError("Pinned visual-fit experiments accept no caller coordinates or paths")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/visual-fit-propose", {})

    if action == "media.forest-v2-reference.visual-fit-replay-verify":
        if args:
            raise ValueError("Visual-fit replay does not accept caller data")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/visual-fit-replay-verify")

    if action == "media.forest-v2-reference.inspect-visual-fit":
        if set(args) != {"variant"} or args.get("variant") not in {"tree-gentle", "tree-wide", "tree-rock"}:
            raise ValueError("Expected one fixed visual-fit variant")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/visual-fit-inspect/{args['variant']}")

    if action == "media.forest-v2-reference.gold-replay-verify":
        if args:
            raise ValueError("Frozen scene replay takes no paths, edits or overwrite options")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/gold-reference-replay-verify")

    if action == "media.forest-v2-reference.gold-candidate":
        if args:
            raise ValueError("Source-faithful golden tree candidate takes no user paths or mutable poses")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/gold-reference-candidate", {})
    if action in ("media.forest-v2-reference.inspect-gold-candidate",
                  "media.forest-v2-reference.inspect-gold-half-blend"):
        if args:
            raise ValueError("Golden source comparison accepts no arbitrary options")
        label = action.removeprefix("media.forest-v2-reference.inspect-gold-")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/gold-reference-inspect/{label}")

    if action == "media.forest-v2-reference.inspect-object":
        allowed = {
            "walking_boy", "mountain_group", "mid_forest_group",
            "olive_left_mid", "olive_right_mid", "pine_left_mid",
            "pine_right_frame", "olive_left_frame",
            "rock_cluster_left", "rock_cluster_right",
        }
        if set(args) != {"objectId"} or not isinstance(args.get("objectId"), str) or args["objectId"] not in allowed:
            raise ValueError("Reference object image inspection requires one valid fixed objectId")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/reference-object-inspect/{args['objectId']}")

    if action == "media.forest-v2-reference.fit-candidate":
        if args:
            raise ValueError("Reference alignment candidate accepts no caller paths, shifts or approval flag")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/reference-fit-candidate", {})
    if action in ("media.forest-v2-reference.inspect-fit-candidate",
                  "media.forest-v2-reference.inspect-fit-half-blend"):
        if args:
            raise ValueError("Reference alignment preview accepts no caller paths")
        name=action.removeprefix("media.forest-v2-reference.inspect-")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/reference-fit-inspect/{name}")

    if action in ("media.forest-v2-reference.discover",
                  "media.forest-v2-reference.calibrate",
                  "media.forest-v2-reference.status",
                  "media.forest-v2-reference.replay-verify"):
        if args:
            raise ValueError("V2 reference alignment accepts no caller-supplied paths, scene coordinates or options")
        suffix = {
            "media.forest-v2-reference.discover": "/reference-discover",
            "media.forest-v2-reference.calibrate": "/reference-calibrate",
            "media.forest-v2-reference.status": "/reference-status",
            "media.forest-v2-reference.replay-verify": "/reference-replay-verify",
        }[action]
        method = "POST" if action == "media.forest-v2-reference.calibrate" else "GET"
        return HttpCall(method,
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2{suffix}",
            {} if method == "POST" else None)
    if action in ("media.forest-v2-reference.inspect-reference",
                  "media.forest-v2-reference.inspect-projected",
                  "media.forest-v2-reference.inspect-reference-vs-projected",
                  "media.forest-v2-reference.inspect-half-blend",
                  "media.forest-v2-reference.inspect-difference-3x"):
        if args:
            raise ValueError("V2 reference preview accepts no caller options")
        name = action.removeprefix("media.forest-v2-reference.inspect-")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/reference-inspect/{name}")

    if action == "media.forest-v2-scene.preview":
        if args:
            raise ValueError("V2 forest static scene preview accepts no caller options")
        return HttpCall("POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/scenic-preview-render", {})
    if action in ("media.forest-v2-scene.inspect-opening",
                  "media.forest-v2-scene.inspect-near",
                  "media.forest-v2-scene.inspect-middle",
                  "media.forest-v2-scene.inspect-late"):
        if args:
            raise ValueError("V2 forest static image QA accepts no caller paths")
        label = action.rsplit("-",1)[-1]
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2/scenic-preview-inspect/{label}")

    if action in ("media.forest-v2-source.discover",
                  "media.forest-v2-source.status",
                  "media.forest-v2-source.install"):
        if args:
            raise ValueError("V2 owner-generated art actions accept no paths or options")
        suffix = {
            "media.forest-v2-source.discover": "/source-discover",
            "media.forest-v2-source.status": "/source-status",
            "media.forest-v2-source.install": "/source-install",
        }[action]
        method = "POST" if action == "media.forest-v2-source.install" else "GET"
        return HttpCall(method,
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-v2{suffix}",
            {} if method == "POST" else None)

    if action in ("media.forest-png-source.inventory",
                  "media.forest-png-source.discover",
                  "media.forest-png-source.install",
                  "media.forest-png-source.status"):
        if args:
            raise ValueError("Forest PNG source actions take no user-supplied paths or arguments")
        suffix = {
            "media.forest-png-source.inventory": "/inventory",
            "media.forest-png-source.discover": "/discover",
            "media.forest-png-source.install": "/install",
            "media.forest-png-source.status": "/status",
        }[action]
        method = "POST" if action == "media.forest-png-source.install" else "GET"
        return HttpCall(method,
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/forest-approach-b-png-v1{suffix}",
            {} if method=="POST" else None)

    if action == "media.forest-static-scene.render":
        if args:
            raise ValueError("Fixed SVG forest static preview accepts no caller inputs")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/scene-packs/forest-approach-b-static-v1/render",
            {},
        )

    if action == "media.forest-static-scene.inspect":
        if args:
            raise ValueError("Fixed SVG forest inspection accepts no caller inputs")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/scene-packs/forest-approach-b-static-v1/inspect",
        )

    if action == "media.forest-svg-kit.install":
        if args:
            raise ValueError("Fixed forest SVG kit installation accepts no caller arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/install",
            {},
        )

    if action == "media.forest-svg-kit.status":
        if args:
            raise ValueError("Forest SVG kit status accepts no caller arguments")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/status",
        )

    if action == "media.asset-library.organize":
        if args:
            raise ValueError("Asset library organization accepts no caller paths/arguments")
        return HttpCall("POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/asset-library/organize", {})

    if action == "media.asset-library.catalog":
        if args:
            raise ValueError("Asset library catalog accepts no caller paths/arguments")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/asset-library/catalog")

    if action == "media.multiplane-depth-travel.forest-approach-b-camera-v1.render":
        if args:
            raise ValueError("Forest Approach B camera-only v1 accepts no paths or animation overrides")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/forest-approach-b-camera-v1/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r8.render":
        if args:
            raise ValueError("Corrected reference forest r8 is immutable and accepts no args")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r8/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r7.render":
        if args:
            raise ValueError("Reference-matched forest r7 is an immutable no-args render")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r7/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cartoon-forest-word-camera-r6.render":
        if args:
            raise ValueError("Fixed word-camera forest r6 accepts no custom args")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cartoon-forest-word-camera-r6/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cartoon-forest-coherent-world-r5.render":
        if args:
            raise ValueError("Fixed coherent-world forest r5 takes no caller arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cartoon-forest-coherent-world-r5/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cartoon-forest-forward-z-r4.render":
        if args:
            raise ValueError("Fixed Windows forward-Z forest r4 render accepts no custom arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cartoon-forest-forward-z-r4/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cartoon-forest-walk-r1.render":
        if args:
            raise ValueError("Cartoon forest walk render accepts no custom arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cartoon-forest-walk-r1/render",
            {},
        )

    if action == "media.multiplane-depth-travel.lanka-premium-arrow-volley-r3.render":
        if args:
            raise ValueError("Lanka arrow r3 uses fixed no-arguments render")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r3/render",
            {},
        )

    if action == "media.multiplane-depth-travel.lanka-premium-arrow-volley-r2.render":
        if args:
            raise ValueError("Premium arrow volley r2 uses a fixed no-arguments render")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r2/render",
            {},
        )

    if action == "media.multiplane-depth-travel.lanka-premium-arrow-volley-r1.render":
        if args:
            raise ValueError("Premium arrow volley r1 accepts no custom args")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r1/render",
            {},
        )

    if action == "media.multiplane-depth-travel.lanka-foreground-r2.render":
        if args:
            raise ValueError("Lanka dense r2 has a fixed no-arguments render")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/lanka-foreground-r2/render",
            {},
        )

    if action == "media.multiplane-depth-travel.lanka-foreground-r1.render":
        if args:
            raise ValueError("Lanka landscape L1 has a fixed no-arguments render")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/lanka-foreground-r1/render",
            {},
        )

    if action == "media.multiplane-depth-travel.words.r5.render":
        if args:
            raise ValueError("The full-XY drone r5 preview takes no arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/words/r5/render",
            {},
        )

    if action == "media.multiplane-depth-travel.words.r4.render":
        if args:
            raise ValueError("Continuous drone r4 preview accepts no arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/words/r4/render",
            {},
        )

    if action == "media.multiplane-depth-travel.words.r3.render":
        if args:
            raise ValueError("Fixed r3 real-negative-space camera render accepts no parameters")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/words/r3/render",
            {},
        )

    if action == "media.multiplane-depth-travel.words.r2.render":
        if args:
            raise ValueError("Fixed seven-word r2 depth fly-through accepts no parameters")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/words/r2/render",
            {},
        )

    if action == "media.multiplane-depth-travel.words.render":
        if args:
            raise ValueError("Fixed seven-word depth fly-through accepts no parameters")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/words/render",
            {},
        )

    if action == "media.multiplane-depth-travel.cinematic-gothic.render":
        if args:
            raise ValueError("Owner-approved cinematic seven-layer render accepts no arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/cinematic-gothic/render",
            {},
        )

    if action == "media.ancient-runes.assets.page":
        if set(args) != {"page"} or type(args["page"]) is not int or not 0 <= args["page"] < 20:
            raise ValueError("Ancient Runes read-only inspection accepts only page integer 0..19")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/ancient-runes/assets/page/{args['page']}",
        )

    if action == "media.world-assets.page":
        if (set(args) != {"world", "page"} or not isinstance(args.get("world"), str)
                or not re.fullmatch(r"[a-z][a-z0-9-]{1,50}", args["world"])
                or type(args["page"]) is not int or not 0 <= args["page"] < 20):
            raise ValueError("World image inspection requires safe world slug + page 0..19")
        return HttpCall("GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/world-assets/{args['world']}/page/{args['page']}")

    if action == "media.night-city.assets.page":
        if set(args) != {"page"} or type(args["page"]) is not int or not 0 <= args["page"] < 20:
            raise ValueError("Night City read-only inspection accepts only page integer 0..19")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/night-city/assets/page/{args['page']}",
        )

    if action == "media.multiplane-depth-travel.image-inventory":
        if args:
            raise ValueError("Cinematic image inventory does not accept paths or arguments")
        return HttpCall(
            "GET",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/poc/image-inventory",
        )

    if action == "media.multiplane-depth-travel.poc":
        # Fixed seven-plane synthetic demo, no paths, source videos, GPU or
        # user-controlled HTTP destinations. A versioned immutable MP4 on host.
        # Only the approved immutable next revision may be selected.
        if args not in ({}, {"revision": "r2"}):
            raise ValueError("Multiplane POC allows only revision=r2 or no arguments")
        output_name = (
            "multiplane-seven-portals-vertical-r2.mp4"
            if args.get("revision") == "r2"
            else "multiplane-seven-portals-vertical-r1.mp4"
        )
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/multiplane-depth-travel/poc",
            {
                "formatType": "MULTIPLANE_DEPTH_TRAVEL_POC_V1",
                "outputName": output_name,
                "demo": True,
                "durationSeconds": 6.0,
                "fps": 24,
                "renderSize": "PORTRAIT_1080",
                "driftX": 0.012,
                "driftY": -0.006,
            },
        )

    if action == "media.stickman-motion-test-v1.render":
        if args:
            raise ValueError("Fixed stickman motion benchmark accepts no options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-motion-test-v1/render",
            {},
        )

    if action == "media.stickman-comic-v4.render":
        if args:
            raise ValueError("Stickman comic V4 accepts no script, URLs, paths or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-comic-v4/render",
            {},
        )

    if action == "media.stickman-comic-v3.render":
        if args:
            raise ValueError("Stickman comic V3 accepts no script, paths, URLs, files or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-comic-v3/render",
            {},
        )

    if action == "media.stickman-zombie-v2.master-audio":
        if args:
            raise ValueError("Zombie V2 audio master accepts no paths or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-zombie-v2/master-audio",
            {},
        )

    if action == "media.stickman-zombie-v1.render":
        if args:
            raise ValueError("Zombie preview accepts no script, paths, URLs or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-zombie-v1/render",
            {},
        )

    if action == "media.stickman-v0.render":
        if args:
            raise ValueError("Stickman V0 render accepts no paths, commands, or options")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/stickman-v0/render",
            {},
        )

    if action == "media.episode-recap-archive":
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Archive accepts only an allowlisted repo manifest JSON")
        payload = repo_file_json(repo_path, args.get("ref"))
        if not isinstance(payload, dict) or not isinstance(payload.get("files"), list):
            raise ValueError("Archive requires a fixed verified episode recap manifest")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/episode-recap/archive",
            payload,
        )


    if action == "media.episode-highlight-archive":
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("Highlight archive accepts only repoFile and ref")
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Highlight archive accepts only a repository production manifest")
        payload = repo_file_json(repo_path, args.get("ref"))
        required_archive = {
            "animeTitle", "season", "episode", "sourceContentId",
            "collectionRevision", "files"
        }
        if (not isinstance(payload, dict)
                or set(payload) not in (required_archive,
                                        required_archive | {"reconcileExactSelection"})
                or not isinstance(payload.get("files"), list)):
            raise ValueError("Highlight archive requires exact vetted collection manifest")
        if "reconcileExactSelection" in payload:
            if (payload["reconcileExactSelection"] is not True
                    or payload.get("animeTitle") != "JJK"
                    or payload.get("season") != 2
                    or payload.get("episode") != 4
                    or payload.get("sourceContentId") != 89
                    or [x.get("highlightNumber") for x in payload["files"]
                        if isinstance(x, dict)] != [1, 2, 3, 4]):
                raise ValueError("Exact reconciliation requires owner-selected Episode04 all four")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/episode-highlight/archive",
            payload,
        )

    if action == "media.meme-archive":
        # Narrow scope: a committed production manifest, no arbitrary paths or
        # shell, preserving identical reviewed bytes and a provenance sidecar.
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("Meme archive accepts only repoFile and ref")
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Meme archive accepts only committed production manifest JSON")
        payload = repo_file_json(repo_path, args.get("ref"))
        required = {
            "formatType", "memeType", "memeId", "familyId",
            "collectionRevision", "sourceFileName", "expectedSha256",
            "renderPlanRepoFile", "ownerApproved",
        }
        if (not isinstance(payload, dict) or set(payload) not in (required, required | {"batchName"})
                or payload["formatType"] != "ANIME_MEME_ARCHIVE"
                or payload["ownerApproved"] is not True):
            raise ValueError("Meme archive needs exact owner-approved manifest")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/meme/archive",
            {key: value for key, value in payload.items() if key != "formatType"},
        )

    if action == "media.sendai-recap-series-archive":
        if args:
            raise ValueError("Archive has no caller-supplied options, paths or filters")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/sendai-recap-series-archive",
            {},
        )

    if action == "media.sendai-recap-white-brand-finish":
        part = required_int(args, "partNumber")
        if part not in {1, 2, 3}:
            raise ValueError("partNumber must be 1, 2 or 3")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/sendai-recap-white-brand-finish",
            {"partNumber": part},
        )

    if action == "media.sendai-recap-retention-fix":
        part = required_int(args, "partNumber")
        if part not in {1, 2, 3}:
            raise ValueError("partNumber must be 1, 2 or 3")
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/sendai-recap-retention-fix"
            ),
            {"partNumber": part},
        )

    if action == "media.visual-finish-master":
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "media.visual-finish-master requires args.payload"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/visual-finish-master"
            ),
            payload,
        )

    if action == "media.meme-batch-flat-replace":
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("Flat meme batch replacement accepts only repoFile/ref")
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Unsafe flat meme batch manifest path")
        payload = repo_file_json(repo_path, args.get("ref"))
        if (not isinstance(payload, dict)
                or set(payload) != {"formatType", "batchName", "ownerApproved", "files"}
                or payload["formatType"] != "ANIME_MEME_BATCH_FLAT_V1"
                or payload["batchName"] != "Batch One"
                or payload["ownerApproved"] is not True
                or not isinstance(payload["files"], list)
                or len(payload["files"]) != 10):
            raise ValueError("Flat Batch One replacement requires exact owner-approved 10-video manifest")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/meme/batch-flat-replace",
            payload,
        )

    if action == "media.highlight-h05-original-r2-fully-silent-review":
        if args:
            raise ValueError("Original H05 r2 fully silent review accepts no arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/h05-original-r2-fully-silent-review",
        )

    if action == "media.highlight-h05-original-r2-dialogue-only-review":
        if args:
            raise ValueError("Original H05 r2 dialogue-only review accepts no arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/h05-original-r2-dialogue-only-review",
        )

    if action == "media.highlight-h05-original-r2-native-score-quiet-gap-cleanup":
        if args:
            raise ValueError("Original H05 r2 score-pause cleanup accepts no arguments")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/h05-original-r2-native-score-quiet-gap-cleanup",
        )

    if action == "media.highlight-cosmetic-finish-preview":
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("Cosmetic video finish accepts only repoFile/ref")
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Unsafe visual preview repo manifest path")
        payload = repo_file_json(repo_path, args.get("ref"))
        required = {
            "formatType", "sourceFileName", "sourceSha256",
            "outputFileName", "outputFps", "grainOpacity", "audioMode",
        }
        if (not isinstance(payload, dict) or set(payload) != required
                or payload.get("formatType") != "SOURCE89_H01_CORNER_GRAIN_FINISH_V1"):
            raise ValueError("Visual finish requires exact safe GitHub manifest")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/cosmetic-finish-preview",
            payload,
        )

    if action == "media.highlight-phonk-assets":
        if args:
            raise ValueError("Phonk audio/video inventory takes no arguments")
        return HttpCall(
            "GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/phonk-assets"
        )

    if action == "media.highlight-phonk-overlay-preview":
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("Phonk overlay preview accepts only repoFile/ref")
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Unsafe phonk overlay manifest path")
        payload = repo_file_json(repo_path, args.get("ref"))
        required = {
            "formatType", "sourceFileName", "sourceSha256",
            "phonkFileName", "phonkSha256", "outputFileName",
            "startSeconds", "fightStartSeconds", "fightEndSeconds",
        }
        if (not isinstance(payload, dict)
                or set(payload) not in (required, required | {"mixProfile"})
                or payload.get("formatType") != "AMV_PHONK_OVERLAY_PREVIEW_V1"
                or payload.get("mixProfile", "BALANCED_R1") not in
                    ("BALANCED_R1", "DIALOGUE_75_PERCENT")):
            raise ValueError("Phonk overlay requires exact SHA-pinned manifest and supported mix profile")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/phonk-overlay-preview",
            payload,
        )

    if action == "media.highlight-phonk-video-list":
        if args:
            raise ValueError("Phonk source inspection accepts no arbitrary path or arguments")
        return HttpCall(
            "GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/phonk-videos"
        )

    if action == "media.highlight-phonk-preview":
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("H05 phonk preview only accepts repoFile/ref")
        path = required_text(args, "repoFile")
        if (not path.startswith("docs/short-production-runs/")
                or not path.endswith(".json") or ".." in path or "\\" in path):
            raise ValueError("Unsafe H05 phonk preview manifest path")
        payload = repo_file_json(path, args.get("ref"))
        if (not isinstance(payload, dict)
                or set(payload) != {"formatType", "audioVideoFileName",
                                   "audioVideoSha256", "startSeconds"}
                or payload.get("formatType") != "H05_PHONK_VIDEO_AUDIO_REVIEW_V1"):
            raise ValueError("Invalid H05 hash-pinned phonk review manifest")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/highlight/phonk-preview",
            payload,
        )

    if action == "media.meme-audio-list":
        if args:
            raise ValueError("Meme audio inventory takes no path or other arguments")
        return HttpCall(
            "GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/meme/audio-list",
        )

    if action == "media.meme-sound-preview":
        if set(args) - {"repoFile", "ref"}:
            raise ValueError("Meme soundtrack pilot accepts only repoFile/ref")
        repo_path = required_text(args, "repoFile")
        if (not repo_path.startswith("docs/short-production-runs/")
                or not repo_path.endswith(".json")
                or ".." in repo_path or "\\" in repo_path):
            raise ValueError("Unsafe meme sound pilot repo path")
        payload = repo_file_json(repo_path, args.get("ref"))
        required = {
            "formatType", "sourceFileName", "sourceSha256", "audioFileName",
            "audioSha256", "outputFileName", "startSeconds",
        }
        if (not isinstance(payload, dict) or set(payload) not in (required, required | {"alignmentMode"})
                or payload["formatType"] != "ANIME_MEME_SOUND_PREVIEW"):
            raise ValueError("Sound pilot requires exact vetted repo JSON")
        if ("alignmentMode" in payload
                and payload["alignmentMode"] not in ("MANUAL_START", "END_ALIGNED")):
            raise ValueError("Unsupported soundtrack alignment mode")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/meme/sound-preview",
            payload,
        )

    if action == "media.aml-neon-brush-previews.render":
        if args:
            raise ValueError("Neon Brush preview render takes no caller-controlled inputs")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/aml-neon-brush-previews/render",
        )

    if action == "media.aml-watermark-previews.render":
        if args:
            raise ValueError("AML preview render takes no user-controlled inputs")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/aml-watermark-previews/render",
        )

    if action == "media.render-meme-repo-file":
        # Same safe GitHub source-of-truth JSON loader as creative renders;
        # a different, narrowly scoped worker route avoids source-voice changes.
        repo_path = required_text(args, "repoFile")
        payload = repo_file_json(repo_path, args.get("ref"))
        if not isinstance(payload, dict) or payload.get("formatType") != "ANIME_MEME":
            raise ValueError("Meme repo file must declare formatType=ANIME_MEME")
        if not str(payload.get("outputName", "")).startswith("meme-"):
            raise ValueError("Meme outputName must start meme-")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/render-meme-short",
            payload,
        )




    if action == "media.fishing-hooks.list":
        if args:
            raise ValueError("Fishing hook inventory takes no arguments")
        return HttpCall("GET", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/fishing/hooks")

    if action == "media.fishing-hooks.preview":
        if set(args) - {"hookId", "timestampsSeconds"}:
            raise ValueError("Fishing hook preview unknown argument")
        hook_id = required_text(args, "hookId")
        if not re.fullmatch(r"[0-9a-f]{20}", hook_id):
            raise ValueError("Fishing hookId must be the exact inventory token")
        times = args.get("timestampsSeconds")
        if not isinstance(times, list) or not (1 <= len(times) <= 6):
            raise ValueError("Fishing preview expects 1–6 frame timestamps")
        for t in times:
            if type(t) not in (float, int) or not math.isfinite(float(t)) or not 0 <= t <= 3600:
                raise ValueError("Fishing frame times must be bounded numeric seconds")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/fishing/hooks/preview",
            {"hookId": hook_id, "timestampsSeconds": times},
        )

    if action == "media.fishing-action-pickups.export":
        # Owner-approved supplemental action/impact scene bank, not a generic
        # filesystem command, not a finished Fishing Short or YouTube action.
        if set(args) - {"repoFile", "ref", "episode"}:
            raise ValueError("Fishing action bank accepts only repoFile/ref/episode")
        repo_path = required_text(args, "repoFile")
        if repo_path != (
            "docs/short-production-runs/"
            "2026-10-23-fishing-impact-damage-action-pickup-supplement-v2.json"
        ):
            raise ValueError("Fishing action bank requires exact committed manifest")
        episode = required_int(args, "episode")
        if episode not in {1, 2, 3, 4}:
            raise ValueError("Action-focused Fishing supplement supports E01–E04 only")
        payload = repo_file_json(repo_path, args.get("ref"))
        if (not isinstance(payload, dict)
                or payload.get("schema") != "FISHING_ACTION_PICKUP_SUPPLEMENT_V2"):
            raise ValueError("Fishing action bank schema mismatch")
        return HttpCall(
            "POST", f"{MEDIA_WORKER_BASE_URL}/api/v1/media/fishing/action-pickups",
            {**payload, "episode": episode},
        )

    if action == "media.fishing-scene-bank.export":
        # Exact pinned versioned manifest, not a generic filesystem/FFmpeg endpoint.
        if set(args) - {"repoFile", "ref", "episode"}:
            raise ValueError("Fishing export accepts only repoFile, ref, episode")
        repo_path = required_text(args, "repoFile")
        if repo_path != (
            "docs/short-production-runs/"
            "2026-10-23-fishing-jjk-s02e01-e05-after-hook-scene-bank-v1.json"
        ):
            raise ValueError("Fishing export needs exact committed v1 manifest")
        episode = required_int(args, "episode")
        if episode not in {1, 2, 3, 4, 5}:
            raise ValueError("Fishing episode must be in 1..5")
        payload = repo_file_json(repo_path, args.get("ref"))
        if not isinstance(payload, dict) or payload.get("schema") != "FISHING_POST_HOOK_SCENE_BANK_V1":
            raise ValueError("Fishing v1 manifest schema mismatch")
        return HttpCall(
            "POST",
            f"{MEDIA_WORKER_BASE_URL}/api/v1/media/fishing/scene-bank",
            {**payload, "episode": episode},
        )

    if action == "media.render-repo-file":
        repo_path = required_text(args, "repoFile")
        payload = repo_file_json(
            repo_path,
            args.get("ref"),
        )
        if not isinstance(payload, dict):
            raise ValueError(
                "Repository render file must contain "
                "one JSON object"
            )
        return HttpCall(
            "POST",
            (
                f"{MEDIA_WORKER_BASE_URL}"
                "/api/v1/media/render-creative"
            ),
            payload,
        )

    if action == "youtube.auth-test":
        return HttpCall(
            "GET",
            f"{SPRING_BASE_URL}/api/v1/youtube/auth/test",
        )

    if action == "youtube.auth-scopes":
        return HttpCall(
            "GET",
            f"{SPRING_BASE_URL}/api/v1/youtube/oauth/granted-scopes",
        )

    if action == "youtube.channels":
        return HttpCall(
            "GET",
            f"{SPRING_BASE_URL}/api/v1/youtube/channels",
        )

    if action == "youtube.auth-url":
        publication = args.get("publication", False)
        if not isinstance(publication, bool):
            raise ValueError(
                "youtube.auth-url publication must be boolean"
            )
        return HttpCall(
            "GET",
            (
                f"{SPRING_BASE_URL}/api/v1/youtube/oauth/start"
                + ("?publication=true" if publication else "")
            ),
        )

    if action == "youtube.auth-revoke":
        return HttpCall(
            "POST",
            f"{SPRING_BASE_URL}/api/v1/youtube/oauth/revoke",
            {},
        )

    youtube_analytics_base = (
        f"{SPRING_BASE_URL}/api/v1/youtube/analytics"
    )

    if action == "youtube.analytics.live-preflight":
        trigger = required_text(args, "trigger")
        if trigger not in {"NEXT_SHORT_START", "SCHEDULE_RECOMMENDATION"}:
            raise ValueError(
                "youtube.analytics.live-preflight trigger must be "
                "NEXT_SHORT_START or SCHEDULE_RECOMMENDATION"
            )
        days = required_int(args, "days") if "days" in args else 28
        if days < 7 or days > 90:
            raise ValueError(
                "youtube.analytics.live-preflight requires days 7-90"
            )
        return HttpCall(
            "GET",
            f"{youtube_analytics_base}/live-preflight"
            f"?trigger={trigger}&days={days}",
        )

    if action == "youtube.analytics.status":
        return HttpCall(
            "GET",
            f"{youtube_analytics_base}/status",
        )

    if action == "youtube.analytics.sync":
        backfill = args.get("backfill", False)
        if not isinstance(backfill, bool):
            raise ValueError(
                "youtube.analytics.sync backfill must be boolean"
            )
        return HttpCall(
            "POST",
            (
                f"{youtube_analytics_base}/sync"
                f"?backfill={'true' if backfill else 'false'}"
            ),
            {},
        )

    if action in {
        "youtube.analytics.channel",
        "youtube.analytics.videos",
    }:
        days_value = args.get("days", 30)
        if isinstance(days_value, bool):
            raise ValueError("days must be an integer")
        try:
            days = int(days_value)
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "days must be an integer"
            ) from exception
        if days <= 0 or days > 3650:
            raise ValueError(
                "days must be between 1 and 3650"
            )

        suffix = (
            "/channel"
            if action == "youtube.analytics.channel"
            else "/videos"
        )

        return HttpCall(
            "GET",
            f"{youtube_analytics_base}{suffix}?days={days}",
        )

    if action in {
        "youtube.analytics.video",
        "youtube.analytics.retention",
        "youtube.analytics.traffic-sources",
        "youtube.analytics.reach",
    }:
        video_id = required_text(args, "videoId")
        encoded_video_id = quote(video_id, safe="")

        if action == "youtube.analytics.retention":
            suffix = f"/videos/{encoded_video_id}/retention"
            return HttpCall(
                "GET",
                f"{youtube_analytics_base}{suffix}",
            )

        if action == "youtube.analytics.traffic-sources":
            suffix = (
                f"/videos/{encoded_video_id}/traffic-sources"
            )
            return HttpCall(
                "GET",
                f"{youtube_analytics_base}{suffix}",
            )

        if action == "youtube.analytics.reach":
            days_value = args.get("days", 30)
            if isinstance(days_value, bool):
                raise ValueError("days must be an integer")
            try:
                days = int(days_value)
            except (TypeError, ValueError) as exception:
                raise ValueError(
                    "days must be an integer"
                ) from exception
            if days <= 0 or days > 3650:
                raise ValueError(
                    "days must be between 1 and 3650"
                )
            suffix = (
                f"/videos/{encoded_video_id}/reach"
                f"?days={days}"
            )
            return HttpCall(
                "GET",
                f"{youtube_analytics_base}{suffix}",
            )

        days_value = args.get("days", 30)
        if isinstance(days_value, bool):
            raise ValueError("days must be an integer")
        try:
            days = int(days_value)
        except (TypeError, ValueError) as exception:
            raise ValueError(
                "days must be an integer"
            ) from exception
        if days <= 0 or days > 3650:
            raise ValueError(
                "days must be between 1 and 3650"
            )

        return HttpCall(
            "GET",
            (
                f"{youtube_analytics_base}/videos/"
                f"{encoded_video_id}?days={days}"
            ),
        )

    publication_base = f"{SPRING_BASE_URL}/api/v1/publications"

    if action == "publication.scheduling-recommendations":
        days = required_int(args, "days") if "days" in args else 28
        count = required_int(args, "count") if "count" in args else 3
        if days < 7 or days > 90 or count < 1 or count > 3:
            raise ValueError(
                "publication.scheduling-recommendations requires days 7-90 "
                "and count 1-3"
            )
        return HttpCall(
            "GET",
            f"{publication_base}/scheduling/recommendations"
            f"?days={days}&count={count}",
        )

    if action == "publication.queue":
        return HttpCall(
            "GET",
            f"{publication_base}/queue/unlisted",
        )

    if action == "publication.get":
        publication_id = required_int(
            args,
            "publicationId",
        )
        return HttpCall(
            "GET",
            f"{publication_base}/{publication_id}",
        )

    if action == "publication.prepare":
        publication_id = required_int(
            args,
            "publicationId",
        )
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "publication.prepare requires args.payload"
            )
        return HttpCall(
            "POST",
            (
                f"{publication_base}/{publication_id}"
                "/prepare"
            ),
            payload,
        )

    if action == "publication.review-metadata":
        publication_id = required_int(args, "publicationId")
        payload = args.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                "publication.review-metadata requires args.payload"
            )
        if payload.get("publishAt") is not None:
            raise ValueError(
                "publication.review-metadata cannot set publishAt"
            )
        return HttpCall(
            "POST",
            f"{publication_base}/{publication_id}/review-metadata",
            payload,
        )

    if action == "publication.schedule-review":
        publication_id = required_int(args, "publicationId")
        media_job_id = required_int(args, "mediaJobId")
        youtube_video_id = required_text(args, "youtubeVideoId")
        publish_at = required_text(args, "publishAt")
        return HttpCall(
            "POST",
            f"{publication_base}/{publication_id}/schedule-review",
            {
                "mediaJobId": media_job_id,
                "youtubeVideoId": youtube_video_id,
                "publishAt": publish_at,
            },
        )

    if action == "publication.youtube-schedule":
        publication_id = required_int(args, "publicationId")
        return HttpCall(
            "GET",
            f"{publication_base}/{publication_id}/youtube-schedule",
        )

    if action == "publication.approve":
        publication_id = required_int(
            args,
            "publicationId",
        )
        return HttpCall(
            "POST",
            (
                f"{publication_base}/{publication_id}"
                "/approve"
            ),
        )

    if action == "publication.retry":
        publication_id = required_int(
            args,
            "publicationId",
        )
        return HttpCall(
            "POST",
            (
                f"{publication_base}/{publication_id}"
                "/retry"
            ),
        )

    if action == "publication.create-media-job":
        media_job_id = required_int(
            args,
            "mediaJobId",
        )
        return HttpCall(
            "POST",
            (
                f"{publication_base}/media-jobs/"
                f"{media_job_id}"
            ),
        )

    raise ValueError(f"Unsupported action: {action}")


def init_state() -> sqlite3.Connection:
    STATE_DB.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    connection = sqlite3.connect(STATE_DB)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS command_state (
            idempotency_key TEXT PRIMARY KEY,
            issue_number INTEGER NOT NULL,
            action TEXT NOT NULL,
            status TEXT NOT NULL,
            result_json TEXT,
            updated_at_epoch REAL NOT NULL
        )
        """
    )
    connection.commit()
    return connection


def state_for_key(
    connection: sqlite3.Connection,
    idempotency_key: str,
) -> tuple[str, dict[str, Any] | None] | None:
    row = connection.execute(
        """
        SELECT status, result_json
        FROM command_state
        WHERE idempotency_key = ?
        """,
        (idempotency_key,),
    ).fetchone()
    if not row:
        return None

    status, result_json = row
    payload = (
        json.loads(result_json)
        if result_json
        else None
    )
    return status, payload


def cached_result(
    connection: sqlite3.Connection,
    idempotency_key: str,
) -> dict[str, Any] | None:
    state = state_for_key(
        connection,
        idempotency_key,
    )
    if not state:
        return None
    status, payload = state
    if status != "COMPLETED":
        return None
    return payload


def save_state(
    connection: sqlite3.Connection,
    idempotency_key: str,
    issue_number: int,
    action: str,
    status: str,
    result: Any | None,
) -> None:
    connection.execute(
        """
        INSERT INTO command_state (
            idempotency_key,
            issue_number,
            action,
            status,
            result_json,
            updated_at_epoch
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(idempotency_key) DO UPDATE SET
            issue_number = excluded.issue_number,
            action = excluded.action,
            status = excluded.status,
            result_json = excluded.result_json,
            updated_at_epoch = excluded.updated_at_epoch
        """,
        (
            idempotency_key,
            issue_number,
            action,
            status,
            (
                json.dumps(result, ensure_ascii=False)
                if result is not None
                else None
            ),
            time.time(),
        ),
    )
    connection.commit()


def parse_command(body: str | None) -> dict[str, Any]:
    text = (body or "").strip()
    if not text:
        raise ValueError("Control issue body is empty")

    fence = chr(96) * 3
    if fence in text:
        blocks = text.split(fence)
        candidates = []
        for index in range(1, len(blocks), 2):
            block = blocks[index].strip()
            if block.startswith("json"):
                block = block[4:].lstrip()
            candidates.append(block)
        for candidate in candidates:
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                continue

    parsed = json.loads(text)
    if not isinstance(parsed, dict):
        raise ValueError(
            "Control command must be a JSON object"
        )
    return parsed


def control_issue_action(
    issue: dict[str, Any],
) -> str | None:
    try:
        command = parse_command(issue.get("body"))
        return required_text(command, "action")
    except Exception:
        return None


def list_control_issues() -> list[dict[str, Any]]:
    issues = github_request(
        "GET",
        f"/repos/{GITHUB_REPOSITORY}/issues",
        query={
            "state": "open",
            "sort": "created",
            "direction": "asc",
            "per_page": 100,
        },
    )
    return [
        issue
        for issue in issues
        if (
            "pull_request" not in issue
            and str(issue.get("title") or "").startswith(
                TITLE_PREFIX
            )
        )
    ]


def post_issue_comment(
    issue_number: int,
    message: str,
) -> None:
    github_request(
        "POST",
        (
            f"/repos/{GITHUB_REPOSITORY}"
            f"/issues/{issue_number}/comments"
        ),
        {"body": message},
    )


def close_issue(issue_number: int) -> None:
    github_request(
        "PATCH",
        (
            f"/repos/{GITHUB_REPOSITORY}"
            f"/issues/{issue_number}"
        ),
        {"state": "closed"},
    )


def format_result_comments(
    heading: str,
    payload: Any,
) -> list[str]:
    rendered = json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
    )
    max_chunk_chars = 50000
    chunks = [
        rendered[index : index + max_chunk_chars]
        for index in range(
            0,
            len(rendered),
            max_chunk_chars,
        )
    ] or [""]

    fence = chr(96) * 3
    total = len(chunks)
    comments = []
    for index, chunk in enumerate(chunks, start=1):
        part = (
            f" part {index}/{total}"
            if total > 1
            else ""
        )
        comments.append(
            f"### {heading}{part}\n\n"
            f"{fence}json\n"
            f"{chunk}\n"
            f"{fence}"
        )
    return comments


def post_result_comments(
    issue_number: int,
    heading: str,
    payload: Any,
) -> None:
    for comment in format_result_comments(
        heading,
        payload,
    ):
        post_issue_comment(
            issue_number,
            comment,
        )


def execute_issue(
    connection: sqlite3.Connection,
    issue: dict[str, Any],
) -> None:
    issue_number = int(issue["number"])
    try:
        command = parse_command(issue.get("body"))
        version = command.get("version", 1)
        if version != 1:
            raise ValueError(
                f"Unsupported command version: {version}"
            )

        action = required_text(command, "action")
        args = command.get("args") or {}
        if not isinstance(args, dict):
            raise ValueError(
                "args must be a JSON object"
            )

        idempotency_key = str(
            command.get("idempotencyKey") or ""
        ).strip()
        if (
            action in MUTATING_ACTIONS
            and not idempotency_key
        ):
            raise ValueError(
                f"{action} requires idempotencyKey"
            )

        if idempotency_key:
            prior_state = state_for_key(
                connection,
                idempotency_key,
            )
            if prior_state is not None:
                prior_status, prior_result = prior_state
                if (
                    prior_status == "COMPLETED"
                    and prior_result is not None
                ):
                    post_result_comments(
                        issue_number,
                        "CONTENT CONTROL CACHED RESULT",
                        prior_result,
                    )
                    close_issue(issue_number)
                    return
                if prior_status == "PROCESSING":
                    uncertain = {
                        "version": 1,
                        "status": "UNCERTAIN_PREVIOUS_ATTEMPT",
                        "idempotencyKey": idempotency_key,
                        "message": (
                            "A previous attempt started but did not record a "
                            "completion result. The control agent will not "
                            "replay this mutating command automatically."
                        ),
                    }
                    post_result_comments(
                        issue_number,
                        "CONTENT CONTROL NOT REPLAYED",
                        uncertain,
                    )
                    close_issue(issue_number)
                    return

        post_issue_comment(
            issue_number,
            (
                "### CONTENT CONTROL PROCESSING\n\n"
                f"Action: {action}"
            ),
        )

        if idempotency_key:
            save_state(
                connection,
                idempotency_key,
                issue_number,
                action,
                "PROCESSING",
                None,
            )

        task_notify = (
            action.startswith("gridshare.")
            and action in MUTATING_ACTIONS
        )
        task_started_at = time.monotonic()
        task_notification_id = (
            idempotency_key
            or f"issue-{issue_number}-{action}"
        )

        if task_notify:
            post_control_task_notification(
                action,
                task_notification_id,
                "STARTED",
            )

        execute_args = dict(args)
        if action in ASYNC_GRIDSHARE_ACTIONS:
            execute_args["_taskNotificationId"] = (
                task_notification_id
            )

        try:
            endpoint_result = execute_action(
                action,
                execute_args,
            )
        except Exception as exception:
            if task_notify:
                post_control_task_notification(
                    action,
                    task_notification_id,
                    "FAILED",
                    round(
                        time.monotonic() - task_started_at,
                        3,
                    ),
                    str(exception)[:180],
                )
            raise

        if task_notify and action not in ASYNC_GRIDSHARE_ACTIONS:
            post_control_task_notification(
                action,
                task_notification_id,
                "COMPLETED",
                round(
                    time.monotonic() - task_started_at,
                    3,
                ),
            )

        log(
            f"issue={issue_number} action={action} executed"
        )

        result = {
            "version": 1,
            "action": action,
            "idempotencyKey": (
                idempotency_key or None
            ),
            "result": endpoint_result,
        }

        if idempotency_key:
            save_state(
                connection,
                idempotency_key,
                issue_number,
                action,
                "COMPLETED",
                result,
            )

        post_result_comments(
            issue_number,
            "CONTENT CONTROL RESULT",
            result,
        )
        close_issue(issue_number)
        log(
            f"issue={issue_number} action={action} completed"
        )
    except Exception as exception:
        error_payload = {
            "version": 1,
            "status": "FAILED",
            "errorType": type(exception).__name__,
            "error": str(exception),
        }
        try:
            post_result_comments(
                issue_number,
                "CONTENT CONTROL FAILED",
                error_payload,
            )
            close_issue(issue_number)
        except Exception:
            traceback.print_exc()
        log(
            f"issue={issue_number} failed: {exception}"
        )
        traceback.print_exc()


def priority_side_channel_loop() -> None:
    connection = init_state()
    log("priority control side channel started")
    while True:
        try:
            issues = list_control_issues()
            for issue in issues:
                action = control_issue_action(issue)
                if action in PRIORITY_SIDE_CHANNEL_ACTIONS:
                    execute_issue(connection, issue)
        except Exception as exception:
            log(
                "priority side-channel poll failed: "
                f"{exception}"
            )
            traceback.print_exc()
        time.sleep(min(POLL_SECONDS, 2.0))


def main() -> None:
    require_configuration()
    connection = init_state()

    threading.Thread(
        target=priority_side_channel_loop,
        name="control-priority-side-channel",
        daemon=True,
    ).start()

    log(
        f"started repo={GITHUB_REPOSITORY} "
        f"ref={GITHUB_REF} pollSeconds={POLL_SECONDS} "
        f"spring={SPRING_BASE_URL} "
        f"mediaWorker={MEDIA_WORKER_BASE_URL}"
    )

    while True:
        try:
            issues = list_control_issues()
            for issue in issues:
                action = control_issue_action(issue)
                if action in PRIORITY_SIDE_CHANNEL_ACTIONS:
                    continue
                execute_issue(connection, issue)
        except KeyboardInterrupt:
            raise
        except Exception as exception:
            log(f"poll failed: {exception}")
            traceback.print_exc()

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("stopped")
        sys.exit(0)
