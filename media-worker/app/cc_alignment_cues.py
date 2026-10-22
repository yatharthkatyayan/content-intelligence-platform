"""Bounded subtitle cue selection for review-only WhisperX forced alignment."""
from __future__ import annotations
import re
import math


def clean_dub_caption(value: str) -> str:
    if not isinstance(value, str):
        return ""
    # Remove bracketed speaker tags and non-dialogue stage directions.
    value = re.sub(r"\[[^]]*\]", " ", value)
    value = re.sub(r"<[^>]*>", " ", value)
    value = re.sub(r"\([^)]*\)", " ", value)
    value = re.sub(r"(^|\s)-(?=[A-Za-z])", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value if re.search(r"[A-Za-z]", value) else ""


def select_caption_candidate_segments(
    cues: list, start: float, end: float, cue_end_slack_seconds: float = 0.0,
):
    # Source CC timestamps are search hints, not authoritative word timings.
    # Fast-spoken words may extend past the cue's displayed end boundary.
    if (not math.isfinite(float(cue_end_slack_seconds))
            or not 0 <= float(cue_end_slack_seconds) <= 1.25):
        raise ValueError("Cue-end slack must be finite and between 0 and 1.25 seconds")
    selected, skipped = [], []
    for cue in cues:
        a, b = float(cue.startTimeSeconds), float(cue.endTimeSeconds)
        if b <= start or a >= end:
            continue
        if a < start - 0.001 or b > end + 0.001:
            skipped.append({"start": a, "end": b, "reason": "partial_window_cue"})
            continue
        text = clean_dub_caption(cue.text)
        if not text:
            skipped.append({"start": a, "end": b, "reason": "non_speech"})
            continue
        selected.append({
            "start": round(a - start, 3),
            "end": round(min(end, b + float(cue_end_slack_seconds)) - start, 3),
            "text": text,
        })
    if len(selected) > 50:
        raise ValueError("At most 50 candidate captions per local audio window")
    return selected, skipped


def load_pinned_jjk_season2_cc(root, relative_path: str, expected_sha256: str) -> str:
    """Read only SHA-pinned, locally curated S02 dialogue candidates for review."""
    import hashlib
    from pathlib import Path

    if not isinstance(relative_path, str) or not re.fullmatch(r"S02/(?:0[1-9]|1[0-9]|2[0-3])\\.srt", relative_path):
        raise ValueError("Only generated/cc/jjk/S02/01.srt through 23.srt are allowed")
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise ValueError("An exact lowercase S02 CC SHA256 is required")
    base = (Path(root) / "cc" / "jjk").resolve()
    path = base / relative_path
    if path.is_symlink() or not path.is_file():
        raise ValueError("Requested local Season 2 subtitle is missing or symlinked")
    path = path.resolve()
    path.relative_to(base)
    if not path.is_file() or path.stat().st_size > 1_048_576:
        raise ValueError("CC file is missing or exceeds one MiB")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("CC file content changed: SHA256 mismatch")
    return raw.decode("utf-8-sig")


