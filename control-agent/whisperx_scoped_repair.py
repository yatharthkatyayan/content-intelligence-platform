"""Audit-first, immutable full-episode WhisperX repair overlay.

Stages already-observed local WHISPER_X window evidence separately from the
52 immutable whole-episode checkpoints. A preview proposes an explicit
source-time selection against the authoritative Spring baseline. Commit is
disabled until all selected regions have been independently reviewed.
Original aligned words, timestamps, source fingerprints and imported
baseline are never mutated by this module.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any, Callable

from whisperx_recovery import (
    _atomic_json, _directory, _number, _read, _settings,
    _source_check, _validate_window,
)

MAX_SELECTIONS = 24
VERSION = "source-whisperx-audited-scoped-repair-v1"
EPSILON = 0.012


def _repair_folder(root: Path, settings: tuple[int, str, str, str]) -> Path:
    sid, _, fingerprint, model = settings
    return root / "scoped-whisperx-repair" / f"source-{sid}" / fingerprint / model


def _key(start: float, end: float) -> str:
    return f"{round(start * 1000):010d}-{round(end * 1000):010d}"


def _window_path(folder: Path, start: float, end: float) -> Path:
    return folder / "windows" / (_key(start, end) + ".json")


def stage_window_result(
    args: dict[str, Any], root: Path, media_url: str,
    request: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    settings = _settings(args)
    sid, relative_path, fingerprint, model = settings
    data = args.get("windowResult")
    if not isinstance(data, dict):
        raise ValueError("windowResult must be the original local WhisperX JSON")
    start = round(_number(data.get("windowStartTimeSeconds"), "start"), 3)
    end = round(_number(data.get("windowEndTimeSeconds"), "end"), 3)
    if start < 0 or not 0 < end - start <= 30:
        raise ValueError("Only bounded local WhisperX windows of <=30s may be staged")
    _validate_window(data, relative_path, fingerprint, model, start, end)
    if not data["words"]:
        raise ValueError("Empty diagnostic cannot repair missing dialogue")
    evidence = args.get("controlEvidenceIssue")
    if type(evidence) is not int or evidence <= 0:
        raise ValueError("Provide original successful controlEvidenceIssue number")
    _source_check(request, media_url, relative_path, fingerprint)
    folder = _repair_folder(root, settings)
    path = _window_path(folder, start, end)
    saved = {"window": data, "controlEvidenceIssue": evidence}
    if path.is_file():
        existing = _read(path)
        if existing != saved:
            raise ValueError("A different repair window already exists; no overwrite")
        status = "CACHED"
    else:
        _atomic_json(path, saved)
        status = "STAGED"
    return {"status": status, "sourceContentId": sid,
            "window": [start, end], "words": len(data["words"]),
            "engine": data["engine"], "model": model,
            "evidenceIssue": evidence,
            "nonMutating": True}


def _reference_context(
    args: dict[str, Any], spring_url: str,
    request: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    sid, _, fingerprint, model = _settings(args)
    result = request(
        "GET",
        f"{spring_url}/api/v1/anime-source-content/{sid}/dub-transcript/verification-context",
        None,
    )
    if result.get("httpStatus") != 200:
        raise ValueError("Cannot access current full-episode verification context")
    ctx = result.get("body")
    if not isinstance(ctx, dict):
        raise ValueError("Verification context must be a JSON object")
    if (ctx.get("sourceFingerprint") != fingerprint
            or ctx.get("engine") != "WHISPER_X"
            or ctx.get("modelName") != model
            or ctx.get("sourceContentId") != sid):
        raise ValueError("Current full-episode WhisperX source or model changed")
    fingerprint_expected = args.get("expectedRawTranscriptFingerprint")
    if (not isinstance(fingerprint_expected, str)
            or len(fingerprint_expected) != 64
            or ctx.get("rawTranscriptFingerprint") != fingerprint_expected):
        raise ValueError("Raw full-episode transcript fingerprint changed; restart audit")
    words = ctx.get("words")
    if not isinstance(words, list) or not words:
        raise ValueError("Current full-episode transcript omitted word records")
    if len(words) != ctx.get("wordCount"):
        raise ValueError("Current full-episode word count mismatch")
    for i, word in enumerate(words):
        if word.get("wordIndex") != i:
            raise ValueError("Current full-episode raw index discontinuity")
    return ctx


def _word_center(word: dict[str, Any]) -> float:
    a = _number(word.get("startTimeSeconds"), "word start")
    b = _number(word.get("endTimeSeconds"), "word end")
    if a >= b or a < 0:
        raise ValueError("Word has invalid timing")
    return (a + b) / 2


def prepare_preview(
    args: dict[str, Any], root: Path, spring_url: str,
    request: Callable[..., dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    settings = _settings(args)
    ctx = _reference_context(args, spring_url, request)
    selections = args.get("replacements")
    if not isinstance(selections, list) or not 1 <= len(selections) <= MAX_SELECTIONS:
        raise ValueError("Require 1..24 explicit audited source-time replacements")
    duration = _number(ctx["episodeDurationSeconds"], "episode duration")
    folder = _repair_folder(root, settings)
    entries = []
    last_end = -1.0
    if any(not isinstance(item, dict) for item in selections):
        raise ValueError("Each replacement must be an object")
    for selection in sorted(selections, key=lambda z: z.get("replaceStartTimeSeconds", -1)):
        start = round(_number(selection.get("replaceStartTimeSeconds"), "replace start"), 3)
        end = round(_number(selection.get("replaceEndTimeSeconds"), "replace end"), 3)
        ws = round(_number(selection.get("windowStartTimeSeconds"), "window start"), 3)
        we = round(_number(selection.get("windowEndTimeSeconds"), "window end"), 3)
        if (start < 0 or start < last_end + EPSILON
                or end <= start or end > duration + EPSILON
                or start < ws or end > we or we - ws > 30.0):
            raise ValueError("Replacement ranges overlap, exceed diagnostic or episode bounds")
        path = _window_path(folder, ws, we)
        if not path.is_file():
            raise ValueError(f"No staged authenticated local WhisperX evidence for {ws}..{we}")
        saved = _read(path)
        window = saved["window"]
        _validate_window(window, settings[1], settings[2], settings[3], ws, we)
        selected = [dict(w) for w in window["words"]
                    if start <= _word_center(w) < end]
        if not selected:
            raise ValueError("Selected replacement has no freshly aligned words")
        entries.append({"range": [start, end], "window": [ws, we],
                        "words": selected, "evidenceIssue": saved["controlEvidenceIssue"]})
        last_end = end
    original = ctx["words"]
    # A replacement cannot silently split an existing word at its exact edges.
    for word in original:
        ws = _number(word["startTimeSeconds"], "old word start")
        we = _number(word["endTimeSeconds"], "old word end")
        for patch in entries:
            s, e = patch["range"]
            if ((ws < s < we and _word_center(word) >= s)
                    or (ws < e < we and _word_center(word) < e)):
                raise ValueError("Replacement boundary cuts an existing aligned word")
    remaining = [dict(w) for w in original
                 if not any(p["range"][0] <= _word_center(w) < p["range"][1]
                            for p in entries)]
    removed_count = len(original) - len(remaining)
    patched = [{"text": w["originalText"],
                "startTimeSeconds": w["startTimeSeconds"],
                "endTimeSeconds": w["endTimeSeconds"],
                "confidence": w.get("whisperConfidence"),
                "origin": "original"} for w in remaining]
    for entry in entries:
        for w in entry["words"]:
            patched.append({"text": w["text"],
                            "startTimeSeconds": w["startTimeSeconds"],
                            "endTimeSeconds": w["endTimeSeconds"],
                            "confidence": w.get("confidence"),
                            "origin": "repair"})
    patched.sort(key=lambda w: (w["startTimeSeconds"], w["endTimeSeconds"],
                               0 if w["origin"] == "original" else 1))
    for i, w in enumerate(patched):
        w["wordIndex"] = i
        if i and w["startTimeSeconds"] + EPSILON < patched[i-1]["startTimeSeconds"]:
            raise ValueError("Patched alignment has reversed word ordering")
    fingerprint_text = json.dumps(
        {"version": VERSION, "baseline": ctx["rawTranscriptFingerprint"],
         "source": settings[2], "patches": entries,
         "words": patched}, sort_keys=True, separators=(",", ":"),
    )
    digest = hashlib.sha256(fingerprint_text.encode("utf-8")).hexdigest()
    config = hashlib.sha256(
        (VERSION + "|" + ctx["configFingerprint"] + "|" + digest).encode()
    ).hexdigest()
    preview = {
        "status": "PREVIEW_ONLY_NOT_IMPORTED", "sourceContentId": settings[0],
        "baseRawFingerprint": ctx["rawTranscriptFingerprint"],
        "baseConfigFingerprint": ctx["configFingerprint"],
        "proposedConfigFingerprint": config,
        "previewFingerprint": digest,
        "originalWordCount": len(original), "removedOldWords": removed_count,
        "addedAlignedWords": sum(len(e["words"]) for e in entries),
        "proposedWordCount": len(patched),
        "selections": [{"range": e["range"], "window": e["window"],
                        "addedWords": len(e["words"]),
                        "evidenceIssue": e["evidenceIssue"],
                        "rawText": " ".join(w["text"] for w in e["words"])}
                       for e in entries],
        "captionVerificationReady": False,
    }
    return preview, {"context": ctx, "patched": patched, "config": config}


def preview_repair(
    args: dict[str, Any], root: Path, spring_url: str,
    request: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    preview, _ = prepare_preview(args, root, spring_url, request)
    return preview


def import_repair(
    args: dict[str, Any], root: Path, spring_url: str,
    request: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    if args.get("approvedPreviewFingerprint") is None:
        raise ValueError("Explicit approvedPreviewFingerprint is required")
    preview, body = prepare_preview(args, root, spring_url, request)
    if args["approvedPreviewFingerprint"] != preview["previewFingerprint"]:
        raise ValueError("Approved preview is stale or differs from current evidence")
    # Every region's lexical/content QA belongs to an explicit external
    # review. Never infer approval from the fact that WhisperX returned words.
    approved = args.get("approvedEvidenceIssues")
    actual = {e["evidenceIssue"] for e in preview["selections"]}
    if not isinstance(approved, list) or set(approved) != actual:
        raise ValueError("Each staged diagnostic evidence issue must be explicitly approved")
    ctx = body["context"]
    words = [{k: w[k] for k in ("wordIndex", "text", "startTimeSeconds",
                                "endTimeSeconds", "confidence")}
             for w in body["patched"]]
    response = request(
        "POST",
        spring_url + f"/api/v1/anime-source-content/{args['sourceContentId']}/dub-transcript/import",
        {"sourceFingerprint": ctx["sourceFingerprint"],
         "transcriptionConfigFingerprint": body["config"],
         "windowStartTimeSeconds": None, "windowEndTimeSeconds": None,
         "audioStreamIndex": ctx["audioStreamIndex"],
         "language": ctx["language"], "engine": "WHISPER_X",
         "model": ctx["modelName"], "text": " ".join(w["text"] for w in words),
         "words": words},
    )
    if response.get("httpStatus") != 200:
        raise RuntimeError("Scoped full-episode revision import was rejected")
    result = response.get("body") or {}
    if (result.get("configFingerprint") != body["config"]
            or result.get("wordCount") != len(words)
            or result.get("engine") != "WHISPER_X"):
        raise RuntimeError("Spring scoped revision readback did not match approved preview")
    return {"status": "REVISED_TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW",
            "sourceContentId": args["sourceContentId"],
            "previewFingerprint": preview["previewFingerprint"],
            "configFingerprint": body["config"],
            "wordCount": len(words),
            "originalBaselinePreserved": True,
            "captionVerificationReady": False}
