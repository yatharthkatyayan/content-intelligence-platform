"""Supplemental Fishing action/damage pickup library — append-only original-source exports.

Only source-timed raw actor/action material, never a complete Fishing short.
Cannot overwrite or reinterpret any of the 41 prior source-bank assets.
"""
from __future__ import annotations

import json
import subprocess
import uuid
from pathlib import Path
from typing import Any

from .fishing_scene_bank import FOLDER, PINNED, _probe, _safe_source, _sha

SCHEMA = "FISHING_ACTION_PICKUP_SUPPLEMENT_V2"
REVISION = "jjk-s02e01-e05-impact-pickup-v2-20261023"
COUNTS = {1: 3, 2: 4, 3: 7, 4: 10, 5: 0}
MANIFEST_PATH = "docs/short-production-runs/2026-10-23-fishing-impact-damage-action-pickup-supplement-v2.json"
_INDEX = "fishing-action-impact-index-v2.json"


def _check_clip(record: dict[str, Any], episode: int, duration: float) -> dict[str, Any]:
    identifier = record.get("id")
    if not isinstance(identifier, str) or not identifier.startswith(f"e0{episode}-"):
        raise ValueError("Action pickup ID/episode mismatch")
    # Whitelist the exact v2 prefix. The initial v1 bank contains no '-action-v2'.
    # Ensure filenames are only simple alphanumeric, dash and underscore.
    if not all(c.isascii() and (c.islower() or c.isdigit() or c == "-") for c in identifier):
        raise ValueError("Invalid action pickup ID")
    if record.get("episode") != episode or record.get("sourceContentId") != PINNED[episode][0]:
        raise ValueError("Action pickup source or episode mismatch")
    if record.get("role") != "PICKUP_ACTION_MATERIAL_NOT_FULL_PAYOFF":
        raise ValueError("Action pickup role mismatch")
    if record.get("status") != "PROVISIONAL_NEEDS_FRAME_AND_CUT_REVIEW":
        raise ValueError("Action pickup review state mismatch")
    if record.get("style") != "RAW_1X_ORIGINAL_AUDIO_VIDEO_NO_EXTRA_EFFECTS":
        raise ValueError("Action pickup must preserve original video/audio")
    for key in ("startSeconds", "endSeconds"):
        if type(record.get(key)) not in (float, int):
            raise ValueError("Action pickup time must be numeric")
    start, end = float(record["startSeconds"]), float(record["endSeconds"])
    if not (0 <= start < end <= duration - 0.05 and 2 <= end - start <= 25):
        raise ValueError("Action pickup must be a bounded 2–25sec original-source window")
    kinds = record.get("eventKinds")
    if not isinstance(kinds, list) or not kinds or any(not isinstance(k, str) for k in kinds):
        raise ValueError("Action pickup must describe its source action")
    return {
        "id": identifier, "episode": episode,
        "sourceContentId": PINNED[episode][0],
        "startSeconds": start, "endSeconds": end,
        "eventKinds": kinds, "pickupFunction": record.get("pickupFunction"),
        "evidenceStatus": record.get("evidenceStatus"),
        "evidencePath": record.get("evidencePath"),
        "role": record["role"],
        "style": record["style"],
        "status": "EXTRACTED_PREVIEW_NOT_CREATIVE_APPROVED",
    }


def export_action_episode(
    generated_root: Path, local_media_root: Path, manifest: dict[str, Any], episode: int
) -> dict[str, Any]:
    if type(episode) is not int or episode not in (1, 2, 3, 4):
        raise ValueError("Action pickup v2 exports only E01–E04; no verified E05 hit yet")
    if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
        raise ValueError("Wrong action pickup manifest schema")
    if manifest.get("collectionName") != FOLDER or manifest.get("outputRoot") != "generated/" + FOLDER:
        raise ValueError("Wrong target collection")
    if manifest.get("collectionRevision") != REVISION:
        raise ValueError("Unrecognized action bank revision")
    if manifest.get("preservePreviouslyDeliveredClips") != 41:
        raise ValueError("Must preserve the old 41 Fishing assets")
    rows = manifest.get("clips")
    if not isinstance(rows, list) or len(rows) != 24 or manifest.get("clipCount") != 24:
        raise ValueError("Expected exactly 24 supplemental action pickup candidates")
    if {e: len([c for c in rows if c.get("episode") == e]) for e in COUNTS} != COUNTS:
        raise ValueError("Candidate counts across all five episodes must match")
    identifiers = [r.get("id") for r in rows]
    if len(set(identifiers)) != 24:
        raise ValueError("Duplicate action pickup ID")
    source_rows = manifest.get("sourceEpisodes")
    if not isinstance(source_rows, list) or len(source_rows) != 5:
        raise ValueError("Five original source identity rows required")
    source_matches = [s for s in source_rows if s.get("episode") == episode]
    if len(source_matches) != 1:
        raise ValueError("Unique source episode identity required")
    source_rec = source_matches[0]
    if source_rec.get("sourceContentId") != PINNED[episode][0]:
        raise ValueError("Unpinned source content")
    fingerprint = source_rec.get("sourceFingerprint")
    if not isinstance(fingerprint, str) or len(fingerprint) != 64:
        raise ValueError("Source fingerprint claim required")
    media_root = Path(local_media_root).resolve()
    original = _safe_source(media_root, source_rec.get("sourceFileName"), episode)
    duration = _probe(original)["durationSeconds"]
    selected = [_check_clip(c, episode, duration) for c in rows if c["episode"] == episode]
    if len(selected) != COUNTS[episode]:
        raise ValueError("Selected episode candidate count mismatch")

    genroot = Path(generated_root)
    root = genroot / FOLDER
    folder = root / f"JJK - Season 02 - Episode 0{episode}"
    if genroot.is_symlink() or root.is_symlink() or folder.is_symlink():
        raise ValueError("Symlinked generated/asset folders disallowed")
    folder.mkdir(parents=True, exist_ok=True)
    if folder.resolve().parent != root.resolve():
        raise ValueError("Path escaped generated root")

    receipts: list[dict[str, Any]] = []
    for row in selected:
        dest = folder / (row["id"] + ".mp4")
        sidecar = folder / (row["id"] + ".json")
        identity = {**row, "sourceFileName": original.name,
                    "sourceFingerprintClaimFromProject": fingerprint,
                    "collectionRevision": REVISION}
        if dest.is_symlink() or sidecar.is_symlink():
            raise ValueError("No action pickup file symlinks")
        if dest.exists() or sidecar.exists():
            if not dest.is_file() or not sidecar.is_file():
                raise ValueError(f"Partial pickup asset: {row['id']}")
            existing = json.loads(sidecar.read_text(encoding="utf8"))
            if any(existing.get(k) != value for k, value in identity.items()):
                raise ValueError(f"Existing conflicting action pickup: {row['id']}")
            if existing.get("sha256") != _sha(dest):
                raise ValueError(f"Action pickup hash changed: {row['id']}")
            receipts.append(existing)
            continue
        temp = folder / (".fishing-action-" + uuid.uuid4().hex + ".mp4")
        try:
            subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
                "-ss", f"{row['startSeconds']:.3f}", "-i", str(original),
                "-t", f"{row['endSeconds']-row['startSeconds']:.3f}",
                "-map", "0:v:0", "-map", "0:a:0",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", "-sn", "-dn", "-y", str(temp)
            ], capture_output=True, text=True, check=True, timeout=240)
            actual = _probe(temp)
            if abs(actual["durationSeconds"] - (row["endSeconds"] - row["startSeconds"])) > 1.0:
                raise ValueError(f"Action pickup wrong video duration: {row['id']}")
            if dest.exists():
                raise ValueError(f"Concurrent write on action pickup {row['id']}")
            temp.rename(dest)
            receipt = {
                **identity, **actual, "sha256": _sha(dest),
                "relativePath": f"generated/{FOLDER}/JJK - Season 02 - Episode 0{episode}/{dest.name}",
                "byteSize": dest.stat().st_size,
                "originalAudioRetainedAtOneX": True,
                "musicAdded": False, "finalFishingEditApproved": False,
            }
            with sidecar.open("x", encoding="utf8") as writer:
                json.dump(receipt, writer, indent=2, ensure_ascii=False)
                writer.write("\n")
            receipts.append(receipt)
        finally:
            temp.unlink(missing_ok=True)
    result = {
        "schema": "FISHING_ACTION_PICKUP_WINDOWS_EPISODE_RECEIPTS_V2",
        "status": "SUPPLEMENTAL_PICKUP_PREVIEWS_EXPORTED_NOT_FINAL_FISHING_VIDEO",
        "episode": episode, "sourceContentId": PINNED[episode][0],
        "source": original.name, "clipCount": len(receipts),
        "preservesV1Clips": True, "noNewMusic": True, "noYoutubeWrites": True,
        "collectionPath": f"generated/{FOLDER}/JJK - Season 02 - Episode 0{episode}",
        "entries": receipts,
    }
    index = folder / _INDEX
    if index.is_symlink():
        raise ValueError("Action pickup index symlink forbidden")
    index.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    return {
        "status": result["status"], "episode": episode,
        "clipCount": len(receipts), "preservesV1Clips": True,
        "indexPath": f"{result['collectionPath']}/{_INDEX}",
        "collectionPath": result["collectionPath"], "noYoutubeWrites": True,
        "entries": [{key: x[key] for key in ("id", "relativePath", "sha256", "durationSeconds")}
                    for x in receipts],
    }
