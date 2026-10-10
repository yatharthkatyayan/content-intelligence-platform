"""Run one whole-episode local WhisperX recovery job without tying up issue polling.

The existing media-worker WhisperX window endpoint supplies aligned ASR.
The existing Spring full-episode import endpoint persists the final baseline.
Progress/checkpoints survive interruption; restarting is explicit and resumes
from the first uncovered interval, never from the beginning.
"""
from __future__ import annotations

import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from whisperx_recovery import (
    _atomic_json, _directory, _number, _read, _settings, _windows,
    import_recovery, recover_window, recovery_status,
)

OVERLAP_SECONDS = 2.0
WINDOW_SECONDS = 30.0
MIN_WINDOW_SECONDS = 10.0
_JOB_LOCK = threading.Lock()
_ACTIVE: dict[int, tuple[threading.Thread, threading.Event]] = {}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _window_duration(args: dict[str, Any]) -> float:
    """Allow a source-specific shorter CPU window after an observed crash.

    The default stays 30s for existing callers. A caller may explicitly
    select 10–30s, preserving all source-fingerprinted persisted checkpoints
    and the existing two-second overlap / authoritative word times.
    """
    value = args.get("windowDurationSeconds", WINDOW_SECONDS)
    if type(value) is bool:
        raise ValueError("windowDurationSeconds must be a number")
    seconds = _number(value, "windowDurationSeconds")
    if not MIN_WINDOW_SECONDS <= seconds <= WINDOW_SECONDS:
        raise ValueError("windowDurationSeconds must be between 10 and 30 seconds")
    return round(seconds, 3)


def _path(args: dict[str, Any], root: Path) -> Path:
    source_id, _, fingerprint, model = _settings(args)
    return _directory(root, source_id, fingerprint, model) / "job-state" / "state.json"


def _save(args: dict[str, Any], root: Path, state: dict[str, Any]) -> None:
    _atomic_json(_path(args, root), state)


def job_status(args: dict[str, Any], root: Path) -> dict[str, Any]:
    source_id, _, _, _, duration, _ = _windows(args, root)
    path = _path(args, root)
    state = _read(path) if path.is_file() else {
        "status": "NOT_STARTED",
        "startedAt": None, "updatedAt": None, "completedAt": None,
    }
    with _JOB_LOCK:
        pair = _ACTIVE.get(source_id)
        active = bool(pair and pair[0].is_alive())
    if state["status"] in {"RUNNING", "QUEUED"} and not active:
        state = {**state, "status": "INTERRUPTED_RESUMABLE"}
    coverage = recovery_status(args, root)
    return {**state, "active": active, "coverage": coverage,
            "episodeDurationSeconds": duration}


def _run(args: dict[str, Any], root: Path, media_url: str, spring_url: str,
         request: Callable[..., dict[str, Any]],
         cancel_event: threading.Event,
         terminal_callback: Callable[[dict[str, Any]], None] | None) -> None:
    source_id, _, _, _, duration, _ = _windows(args, root)
    started = time.monotonic()
    window_seconds = _window_duration(args)
    state: dict[str, Any] = {
        "status": "RUNNING", "sourceContentId": source_id,
        "windowDurationSeconds": window_seconds,
        "startedAt": _now(), "updatedAt": _now(),
        "completedAt": None, "attemptedWindows": 0,
        "lastWindow": None, "error": None,
    }
    _save(args, root, state)
    try:
        while True:
            if cancel_event.is_set():
                state["status"] = "PAUSED_RESUMABLE"
                break
            current = recovery_status(args, root)
            gaps = current["uncovered"]
            if not gaps:
                state["status"] = "IMPORTING"
                state["updatedAt"] = _now()
                _save(args, root, state)
                imported = import_recovery(
                    args, root, media_url, spring_url, request,
                )
                state["status"] = "TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW"
                state["importResult"] = imported
                break
            gap_start, gap_end = gaps[0]
            # Overlap the prior successful ASR window for safe word joins.
            start = round(max(0.0, gap_start - OVERLAP_SECONDS), 3)
            end = round(min(duration, gap_end, start + window_seconds), 3)
            if end - start <= 0.0:
                raise RuntimeError(f"Recovery cannot advance gap {gaps[0]}")
            window_args = {**args,
                "startTimeSeconds": start, "endTimeSeconds": end,
            }
            result = recover_window(window_args, root, media_url, request)
            next_status = recovery_status(args, root)
            if next_status["uncovered"] == gaps:
                raise RuntimeError(f"No progress after attempted window {start}..{end}")
            state["attemptedWindows"] += 1
            state["lastWindow"] = [start, end]
            state["coverageMaxEndSeconds"] = next_status["coverageMaxEndSeconds"]
            state["windowCount"] = next_status["windowCount"]
            state["updatedAt"] = _now()
            _save(args, root, state)
        state["elapsedSeconds"] = round(time.monotonic() - started, 3)
    except Exception as exc:
        state["status"] = "FAILED_RESUMABLE"
        state["error"] = f"{type(exc).__name__}: {exc}"[:1000]
        state["elapsedSeconds"] = round(time.monotonic() - started, 3)
    finally:
        state["updatedAt"] = _now()
        state["completedAt"] = state["updatedAt"]
        try:
            _save(args, root, state)
        finally:
            with _JOB_LOCK:
                _ACTIVE.pop(source_id, None)
        if terminal_callback is not None:
            try:
                terminal_callback(dict(state))
            except Exception:
                # Notification must never destroy a durable transcript job.
                pass


def start_episode(args: dict[str, Any], root: Path, media_url: str,
                  spring_url: str, request: Callable[..., dict[str, Any]],
                  terminal_callback: Callable[[dict[str, Any]], None] | None = None
                  ) -> dict[str, Any]:
    source_id, _, _, _, duration, _ = _windows(args, root)
    window_seconds = _window_duration(args)
    if duration > 4 * 3600:
        raise ValueError("Episode longer than 4 hours requires a separate review")
    with _JOB_LOCK:
        if any(thread.is_alive() for thread, _ in _ACTIVE.values()):
            return {"status": "BUSY_LOCAL_CPU", "sourceContentId": source_id,
                    "message": "Another local WhisperX episode job is active"}
        if _path(args, root).is_file():
            prior = _read(_path(args, root))
            if prior.get("status") == "TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW":
                return job_status_after_complete(args, root, prior)
        cancel = threading.Event()
        worker = threading.Thread(
            target=_run,
            args=(dict(args), root, media_url, spring_url, request,
                  cancel, terminal_callback),
            daemon=True, name=f"whisperx-episode-{source_id}",
        )
        # Record QUEUED before releasing control and before starting the job.
        _save(args, root, {
            "status": "QUEUED", "sourceContentId": source_id,
            "startedAt": _now(), "updatedAt": _now(), "completedAt": None,
            "attemptedWindows": 0, "error": None,
            "windowDurationSeconds": window_seconds,
        })
        _ACTIVE[source_id] = (worker, cancel)
        worker.start()
    return {"status": "STARTED", "sourceContentId": source_id,
            "engine": "WHISPER_X", "model": "medium.en",
            "episodeDurationSeconds": duration,
            "windowDurationSeconds": window_seconds,
            "message": "Whole-episode local CPU transcription launched; follow job-status"}


def job_status_after_complete(args: dict[str, Any], root: Path,
                              state: dict[str, Any]) -> dict[str, Any]:
    return {**state, "active": False, "coverage": recovery_status(args, root)}


def pause_episode(args: dict[str, Any], root: Path) -> dict[str, Any]:
    source_id, _, _, _, _, _ = _windows(args, root)
    with _JOB_LOCK:
        pair = _ACTIVE.get(source_id)
        running = bool(pair and pair[0].is_alive())
        if running:
            pair[1].set()
    if not running:
        return {"status": "NOT_RUNNING", "sourceContentId": source_id,
                "job": job_status(args, root)}
    return {"status": "PAUSE_REQUESTED", "sourceContentId": source_id,
            "message": "Current local inference window finishes before pause"}
