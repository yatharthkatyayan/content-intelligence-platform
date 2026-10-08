"""Resumable, local-CPU-only WhisperX recovery for a dubbed episode.

Each control action transcribes at most one <=30-second window. Successful
results are stored atomically on the control-agent's durable state volume.
No Groq/paid GPU routing, direct DB mutation, or global provider change.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import tempfile
from pathlib import Path
from typing import Any, Callable


RECOVERY_VERSION = "local-whisperx-cpu-recovery-v1"
MODEL_ALLOWLIST = frozenset({"medium.en"})
MAX_WINDOW_SECONDS = 30.0
COVERAGE_TOLERANCE = 0.012


def _number(value: Any, name: str) -> float:
    try:
        result = float(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return result


def _settings(args: dict[str, Any]) -> tuple[int, str, str, str]:
    source_id = args.get("sourceContentId")
    if type(source_id) is not int or source_id <= 0:
        raise ValueError("sourceContentId must be a positive integer")
    relative_path = args.get("relativePath")
    expected = args.get("expectedSourceFingerprint")
    model = args.get("modelOverride", "medium.en")
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValueError("relativePath is required")
    if not isinstance(expected, str) or len(expected) != 64 or any(
        c not in "0123456789abcdef" for c in expected
    ):
        raise ValueError("expectedSourceFingerprint must be a lowercase SHA-256")
    if model not in MODEL_ALLOWLIST:
        raise ValueError("Recovery model is not approved; use medium.en")
    return source_id, relative_path, expected, model


def _directory(root: Path, source_id: int, expected: str, model: str) -> Path:
    # Names contain only trusted numeric IDs, validated hex digests and model tokens.
    return root / "whisperx-recovery" / f"source-{source_id}" / expected / model


def _window_path(folder: Path, start: float, end: float) -> Path:
    return folder / f"{round(start * 1000):010d}-{round(end * 1000):010d}.json"


def _verify_words(window: dict[str, Any]) -> None:
    words = window.get("words")
    if not isinstance(words, list):
        raise ValueError("WhisperX window omitted word list")
    start = _number(window.get("windowStartTimeSeconds"), "window start")
    end = _number(window.get("windowEndTimeSeconds"), "window end")
    last_start = start - COVERAGE_TOLERANCE
    for index, word in enumerate(words):
        if not isinstance(word, dict) or word.get("wordIndex") != index:
            raise ValueError("WhisperX word indexes must start at zero and be contiguous")
        ws = _number(word.get("startTimeSeconds"), "word start")
        we = _number(word.get("endTimeSeconds"), "word end")
        if not start - COVERAGE_TOLERANCE <= ws < we <= end + COVERAGE_TOLERANCE:
            raise ValueError("WhisperX word timestamp is outside requested audio")
        if ws < last_start - COVERAGE_TOLERANCE:
            raise ValueError("WhisperX word timestamps must be ordered")
        if not str(word.get("text") or "").strip():
            raise ValueError("WhisperX word text cannot be blank")
        last_start = ws


def _validate_window(
    data: dict[str, Any], relative_path: str, expected: str,
    model: str, start: float, end: float,
) -> None:
    if data.get("relativePath") != relative_path:
        raise ValueError("Recovery source path mismatch")
    if data.get("sourceFingerprint") != expected:
        raise ValueError("Source changed during local WhisperX recovery")
    if data.get("engine") != "WHISPER_X" or data.get("model") != model:
        raise ValueError("Window is not from the chosen local WhisperX model")
    if not isinstance(data.get("transcriptionConfigFingerprint"), str) or len(
        data["transcriptionConfigFingerprint"]
    ) != 64:
        raise ValueError("Missing local WhisperX configuration identity")
    if _number(data.get("windowStartTimeSeconds"), "window start") != start or (
        _number(data.get("windowEndTimeSeconds"), "window end") != end
    ):
        raise ValueError("WhisperX returned incorrect window bounds")
    if data.get("audioStreamIndex") is None or not isinstance(
        data["audioStreamIndex"], int
    ):
        raise ValueError("Missing original dub audio stream")
    if data.get("language") != "en":
        raise ValueError("Expected English dub transcript")
    _verify_words(data)


def _read(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid recovery JSON: {path.name}")
    return data


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix="window-", suffix=".tmp", delete=False,
        ) as stream:
            tmp = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False, separators=(",", ":"))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def _call_ok(request: Callable[..., dict[str, Any]], method: str,
             url: str, body: dict[str, Any]) -> dict[str, Any]:
    result = request(method, url, body)
    if int(result.get("httpStatus", 500)) >= 300:
        raise RuntimeError(f"Recovery endpoint failed: {url}, status={result.get('httpStatus')}")
    if not isinstance(result.get("body"), dict):
        raise ValueError("Recovery endpoint did not return a JSON object")
    return result["body"]


def _source_check(request: Callable[..., dict[str, Any]], media_url: str,
                  relative_path: str, expected: str) -> None:
    data = _call_ok(
        request, "POST", media_url + "/api/v1/media/local-episode/dub-transcript/cache-key",
        {"relativePath": relative_path},
    )
    if data.get("sourceFingerprint") != expected:
        raise ValueError("The local episode fingerprint changed; refusing recovery")


def recover_window(args: dict[str, Any], root: Path, media_url: str,
                   request: Callable[..., dict[str, Any]]) -> dict[str, Any]:
    source_id, relative_path, expected, model = _settings(args)
    start = round(_number(args.get("startTimeSeconds"), "startTimeSeconds"), 3)
    end = round(_number(args.get("endTimeSeconds"), "endTimeSeconds"), 3)
    if start < 0 or not (0 < end - start <= MAX_WINDOW_SECONDS):
        raise ValueError("Window must be between 0 and 30 seconds, with positive duration")
    folder = _directory(root, source_id, expected, model)
    path = _window_path(folder, start, end)
    _source_check(request, media_url, relative_path, expected)
    if path.exists():
        cached = _read(path)
        _validate_window(cached, relative_path, expected, model, start, end)
        return {"status": "CACHED", "sourceContentId": source_id,
                "window": [start, end], "wordCount": len(cached["words"]),
                "engine": "WHISPER_X", "model": model}
    data = _call_ok(
        request, "POST", media_url + "/api/v1/media/local-episode/dub-transcript/window",
        {"relativePath": relative_path, "language": "en",
         "startTimeSeconds": start, "endTimeSeconds": end,
         "localWhisperxOnly": True, "modelOverride": model},
    )
    _validate_window(data, relative_path, expected, model, start, end)
    _atomic_json(path, data)
    return {"status": "CHECKPOINTED", "sourceContentId": source_id,
            "window": [start, end], "wordCount": len(data["words"]),
            "engine": "WHISPER_X", "model": model,
            "configFingerprint": data["transcriptionConfigFingerprint"]}


def _windows(args: dict[str, Any], root: Path) -> tuple[
    int, str, str, str, float, list[dict[str, Any]],
]:
    source_id, relative_path, expected, model = _settings(args)
    duration = _number(args.get("episodeDurationSeconds"), "episodeDurationSeconds")
    if duration <= 0:
        raise ValueError("Episode duration must be positive")
    folder = _directory(root, source_id, expected, model)
    windows = []
    for path in sorted(folder.glob("*.json")):
        item = _read(path)
        start = _number(item.get("windowStartTimeSeconds"), "window start")
        end = _number(item.get("windowEndTimeSeconds"), "window end")
        _validate_window(item, relative_path, expected, model, start, end)
        if start < 0 or end > duration + COVERAGE_TOLERANCE:
            raise ValueError("Cached window exceeds episode duration")
        windows.append(item)
    windows.sort(key=lambda w: (w["windowStartTimeSeconds"], w["windowEndTimeSeconds"]))
    return source_id, relative_path, expected, model, duration, windows


def _coverage(windows: list[dict[str, Any]], duration: float) -> tuple[float, list[list[float]]]:
    covered = 0.0
    gaps: list[list[float]] = []
    for window in windows:
        start = window["windowStartTimeSeconds"]
        end = window["windowEndTimeSeconds"]
        if start > covered + COVERAGE_TOLERANCE:
            gaps.append([round(covered, 3), round(start, 3)])
        covered = max(covered, end)
    if duration > covered + COVERAGE_TOLERANCE:
        gaps.append([round(covered, 3), round(duration, 3)])
    return min(covered, duration), gaps


def recovery_status(args: dict[str, Any], root: Path) -> dict[str, Any]:
    source_id, _, _, model, duration, windows = _windows(args, root)
    covered, gaps = _coverage(windows, duration)
    return {"sourceContentId": source_id, "model": model, "engine": "WHISPER_X",
            "windowCount": len(windows), "coverageMaxEndSeconds": round(covered, 3),
            "episodeDurationSeconds": duration, "uncovered": gaps,
            "readyForImport": not gaps and bool(windows),
            "wordCountBeforeOverlapDedupe": sum(len(w["words"]) for w in windows)}


def import_recovery(args: dict[str, Any], root: Path, media_url: str,
                    spring_url: str,
                    request: Callable[..., dict[str, Any]]) -> dict[str, Any]:
    source_id, relative_path, expected, model, duration, windows = _windows(args, root)
    covered, gaps = _coverage(windows, duration)
    if not windows or gaps:
        raise ValueError(f"Full-episode WhisperX coverage is incomplete: {gaps[:8]}")
    # Every adjacent window must overlap by >=1.0 second so boundary
    # recognition can be checked rather than trusting isolated word fragments.
    for before, after in zip(windows, windows[1:]):
        if after["windowStartTimeSeconds"] > before["windowEndTimeSeconds"] - 1.0:
            raise ValueError("Adjacent WhisperX windows require >=1s overlap")
    configs = {w["transcriptionConfigFingerprint"] for w in windows}
    streams = {w["audioStreamIndex"] for w in windows}
    languages = {w["language"] for w in windows}
    if len(configs) != 1 or len(streams) != 1 or languages != {"en"}:
        raise ValueError("Mixed WhisperX configuration, language, or dub stream")
    _source_check(request, media_url, relative_path, expected)
    # Each overlapping region has a single owning window. Choose boundaries
    # at the overlap midpoints; then preserve WhisperX's absolute word times.
    # A second full-episode lexical pass must check these join boundaries.
    merged = []
    for i, window in enumerate(windows):
        lower = (windows[i - 1]["windowEndTimeSeconds"]
                 + window["windowStartTimeSeconds"]) / 2 if i else 0.0
        upper = (window["windowEndTimeSeconds"]
                 + windows[i + 1]["windowStartTimeSeconds"]) / 2 if i + 1 < len(windows) else duration
        for word in window["words"]:
            center = (word["startTimeSeconds"] + word["endTimeSeconds"]) / 2
            if lower <= center < upper or (
                i == len(windows) - 1 and center <= duration and center >= lower
            ):
                merged.append(dict(word))
    merged.sort(key=lambda w: (w["startTimeSeconds"], w["endTimeSeconds"]))
    if not merged:
        raise ValueError("Complete episode produced no aligned words")
    for i, word in enumerate(merged):
        word["wordIndex"] = i
    actual_config = next(iter(configs))
    final_config = hashlib.sha256(
        (RECOVERY_VERSION + "|" + actual_config + "|" + model).encode("utf-8")
    ).hexdigest()
    payload = {
        "sourceFingerprint": expected,
        "transcriptionConfigFingerprint": final_config,
        "windowStartTimeSeconds": None, "windowEndTimeSeconds": None,
        "audioStreamIndex": next(iter(streams)), "language": "en",
        "engine": "WHISPER_X", "model": model,
        "text": " ".join(w["text"] for w in merged), "words": merged,
    }
    result = _call_ok(
        request, "POST",
        spring_url + f"/api/v1/anime-source-content/{source_id}/dub-transcript/import",
        payload,
    )
    if result.get("engine") != "WHISPER_X":
        raise ValueError("Spring did not confirm timing-authoritative WHISPER_X import")
    return {"status": "IMPORTED_FOR_VERIFICATION", "sourceContentId": source_id,
            "coverageSeconds": round(covered, 3), "wordCount": len(merged),
            "model": model, "configFingerprint": final_config,
            "springResult": result, "captionVerificationReady": False}
