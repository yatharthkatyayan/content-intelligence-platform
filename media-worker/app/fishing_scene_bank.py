"""Fishing source scene bank: safe, immutable 1x anime excerpts on the Windows host.

No editing, music, caption replacement, publication, generic paths or user filenames.
Discovery envelopes are NOT approved spoken-utterance cut boundaries.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import uuid
from pathlib import Path
from typing import Any

SCHEMA = "FISHING_POST_HOOK_SCENE_BANK_V1"
FOLDER = "after transition hook"
PINNED = {
    1: (86, "102AE8C4"),
    2: (87, "3A63997E"),
    3: (88, "4F28667B"),
    4: (89, "60110507"),
    5: (90, "568D98AC"),
}
ID_PATTERN = re.compile(r"^e0[1-5]-[a-z0-9]+(?:-[a-z0-9]+)*$")
SHA_PATTERN = re.compile(r"^[0-9a-f]{64}$")
REVISION = "jjk-s02-e01-e05-fishing-discovery-v1"


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as reader:
        for block in iter(lambda: reader.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _safe_source(root: Path, basename: str, episode: int) -> Path:
    _, code = PINNED[episode]
    expected = (
        f"[Yameii] Jujutsu Kaisen - S02E0{episode} "
        f"[English Dub] [CR WEB-DL 1080p] [{code}].mkv"
    )
    if basename != expected:
        raise ValueError(f"Episode {episode} source filename not pinned")
    source = root / expected
    if root.is_symlink() or source.is_symlink():
        raise ValueError("Source symlinks are forbidden")
    if not source.is_file() or source.resolve().parent != root.resolve():
        raise FileNotFoundError(f"Exact pinned episode {episode} is not locally available")
    return source


def _probe(path: Path) -> dict[str, Any]:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-show_entries", "stream=codec_type", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=45, check=True,
    )
    body = json.loads(result.stdout)
    duration = float(body["format"]["duration"])
    types = [x.get("codec_type") for x in body.get("streams", [])]
    if "video" not in types or "audio" not in types:
        raise ValueError("Fishing reusable clip must retain both video and original audio")
    return {"durationSeconds": round(duration, 3), "videoPresent": True, "audioPresent": True}


def _canonical_clip(row: dict[str, Any], episode: int, duration: float) -> dict[str, Any]:
    if not isinstance(row, dict) or row.get("episode") != episode:
        raise ValueError("Scene episode mismatch")
    identifier = row.get("id")
    if not isinstance(identifier, str) or not ID_PATTERN.fullmatch(identifier):
        raise ValueError("Invalid Fishing scene ID")
    if not identifier.startswith(f"e0{episode}-"):
        raise ValueError("Fishing ID/episode mismatch")
    if row.get("sourceContentId") != PINNED[episode][0]:
        raise ValueError("SourceContentId mismatch")
    if row.get("clipStatus") != "PLANNED_NOT_EXTRACTED":
        raise ValueError("Fishing scene bank accepts discovery candidates only")
    if row.get("clipStyle") != "RAW_NATIVE_VIDEO_AUDIO_NO_EDITS":
        raise ValueError("Unsupported Fishing clip editing mode")
    for key in ("startSeconds", "endSeconds"):
        if isinstance(row.get(key), bool) or not isinstance(row.get(key), (int, float)):
            raise ValueError(f"{key} must be numeric")
    start, end = float(row["startSeconds"]), float(row["endSeconds"])
    if not (0 <= start < end <= duration - 0.05 and 7 <= end - start <= 30):
        raise ValueError(f"{identifier}: invalid source range")
    if not isinstance(row.get("payoff"), str) or len(row["payoff"]) < 8:
        raise ValueError("Fishing candidate needs a descriptive payoff")
    if row.get("discoveryTier") not in ("A", "B", "HOLD"):
        raise ValueError("Fishing candidate needs a known discovery tier")
    return {
        "id": identifier, "episode": episode,
        "sourceContentId": PINNED[episode][0],
        "startSeconds": start, "endSeconds": end,
        "payoff": row["payoff"],
        "emotionHypotheses": row.get("emotionHypotheses", []),
        "discoveryTier": row["discoveryTier"],
        "potentialBridgeWords": row.get("potentialBridgeWords", []),
        "musicCue": "OPTIONAL_TO_BE_SELECTED_WHEN_MATCHING_HOOK",
        "sourceTimeConfidence": "PROVISIONAL_NOT_WORD_SAFE",
    }


def export_episode(
    generated_root: Path, local_media_root: Path,
    manifest: dict[str, Any], episode: int,
) -> dict[str, Any]:
    """Extract only one of the five pinned anime episodes, no arbitrary caller paths."""
    if type(episode) is not int or episode not in PINNED:
        raise ValueError("Fishing supports only JJK S02 Episodes 1..5")
    if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
        raise ValueError("Unrecognized Fishing bank manifest")
    if manifest.get("collectionName") != FOLDER or manifest.get("collectionRevision") != REVISION:
        raise ValueError("Unknown Fishing bank collection")
    if manifest.get("outputRoot") != f"generated/{FOLDER}":
        raise ValueError("Fishing output root must be fixed and local")
    sources = manifest.get("episodeSources")
    clips = manifest.get("clips")
    if not isinstance(sources, list) or not isinstance(clips, list) or len(clips) != 41:
        raise ValueError("Fishing v1 requires the complete 41-candidate source manifest")
    matches = [s for s in sources if isinstance(s, dict) and s.get("episode") == episode]
    if len(matches) != 1:
        raise ValueError("Exactly one pinned episode source is needed")
    source_row = matches[0]
    if source_row.get("sourceContentId") != PINNED[episode][0]:
        raise ValueError("Source ID mismatch")
    fp = source_row.get("sourceFingerprint")
    if not isinstance(fp, str) or not SHA_PATTERN.fullmatch(fp):
        raise ValueError("Source fingerprint must be pinned")
    root = Path(local_media_root).resolve()
    source = _safe_source(root, source_row.get("sourceFileName"), episode)
    source_duration = _probe(source)["durationSeconds"]
    selected = [_canonical_clip(c, episode, source_duration) for c in clips if isinstance(c, dict) and c.get("episode") == episode]
    if len(selected) < 5 or len(selected) > 12 or len(set(c["id"] for c in selected)) != len(selected):
        raise ValueError("Invalid episode collection count or duplicate clip IDs")

    root_generated = Path(generated_root)
    if root_generated.is_symlink():
        raise ValueError("Generated root cannot be a symlink")
    bank_root = root_generated / FOLDER
    target = bank_root / f"JJK - Season 02 - Episode 0{episode}"
    for folder in (bank_root, target):
        if folder.is_symlink():
            raise ValueError("Fishing output symlink forbidden")
    target.mkdir(parents=True, exist_ok=True)
    if target.resolve().parent != bank_root.resolve():
        raise ValueError("Fishing destination escaped generated root")

    receipts = []
    for row in selected:
        video = target / (row["id"] + ".mp4")
        sidecar = target / (row["id"] + ".json")
        planned = {**row, "sourceFileName": source.name, "sourceFingerprintClaimFromProject": fp}
        if video.is_symlink() or sidecar.is_symlink():
            raise ValueError("Fishing assets cannot be symlinks")
        if video.exists() or sidecar.exists():
            if not video.is_file() or not sidecar.is_file():
                raise ValueError(f"Incomplete existing Fishing asset: {row['id']}")
            existing = json.loads(sidecar.read_text(encoding="utf-8"))
            if any(existing.get(k) != v for k, v in planned.items()):
                raise ValueError(f"Conflicting Fishing clip identity: {row['id']}")
            if _sha(video) != existing.get("sha256"):
                raise ValueError(f"Existing Fishing clip checksum mismatch: {row['id']}")
            receipts.append(existing)
            continue

        staging = target / (".partial-" + uuid.uuid4().hex + ".mp4")
        try:
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
                 "-ss", f"{row['startSeconds']:.3f}", "-i", str(source),
                 "-t", f"{row['endSeconds'] - row['startSeconds']:.3f}",
                 "-map", "0:v:0", "-map", "0:a:0",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                 "-movflags", "+faststart", "-sn", "-dn", "-y", str(staging)],
                check=True, capture_output=True, text=True, timeout=240,
            )
            observed = _probe(staging)
            if abs(observed["durationSeconds"] - (row["endSeconds"] - row["startSeconds"])) > 1.0:
                raise ValueError(f"Fishing clip has unexpected decoded duration: {row['id']}")
            if video.exists():
                raise ValueError(f"Concurrent Fishing write conflict: {row['id']}")
            staging.rename(video)
            receipt = {**planned, **observed, "sha256": _sha(video),
                       "relativePath": f"generated/{FOLDER}/JJK - Season 02 - Episode 0{episode}/{video.name}",
                       "byteSize": video.stat().st_size,
                       "sourceAudioPreservedAtNativeOneX": True,
                       "musicAdded": False, "finalCutApproved": False}
            with sidecar.open("x", encoding="utf-8") as f:
                json.dump(receipt, f, indent=2, ensure_ascii=False)
                f.write("\n")
            receipts.append(receipt)
        finally:
            staging.unlink(missing_ok=True)

    index = {
        "schema": "FISHING_WINDOWS_HOST_EPISODE_BANK_RECEIPTS_V1",
        "status": "SOURCE_PREVIEW_BANK_EXPORTED_NOT_EDITED_OR_PUBLISHED",
        "episode": episode, "sourceContentId": PINNED[episode][0],
        "sourceFile": source.name, "expectedSourceFingerprintFromProject": fp,
        "clipCount": len(receipts), "entries": receipts,
    }
    index_path = target / "scene-bank-index.json"
    content = json.dumps(index, indent=2, ensure_ascii=False) + "\n"
    if index_path.is_symlink():
        raise ValueError("Fishing index symlink forbidden")
    # Safe repeat/export: identical index overwrites no MP4; incremental receipts may
    # change only when a full previously incomplete batch finishes.
    index_path.write_text(content, encoding="utf-8")
    return {
        "status": index["status"],
        "episode": episode, "clipCount": len(receipts),
        "collectionPath": f"generated/{FOLDER}/JJK - Season 02 - Episode 0{episode}",
        "indexPath": f"generated/{FOLDER}/JJK - Season 02 - Episode 0{episode}/scene-bank-index.json",
        "entries": [{"id": r["id"], "relativePath": r["relativePath"],
                     "sha256": r["sha256"], "durationSeconds": r["durationSeconds"]}
                    for r in receipts],
        "youtubeUploaded": False, "sourceEpisodesUnmodified": True,
    }
