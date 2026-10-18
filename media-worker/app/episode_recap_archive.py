"""Reusable exact-hash recap collection; no FFmpeg, downloads or publication.

Caller supplies verified local MP4 flat names and full-file SHA-256 values;
paths, URL, scripts and overwrites are never accepted. Originals remain in
generated/videos; user-facing archives use series-season-episode labels.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from typing import Any

from .episode_collection_paths import episode_folder_name

_MP4_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{4,180}\.mp4")
_SHA256 = re.compile(r"[a-f0-9]{64}")
_REVISION = re.compile(r"[A-Za-z0-9._-]{1,64}")
_MANIFEST = "recap-series-manifest.json"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def archive_episode_recap(
    video_root: Path,
    generated_root: Path,
    *,
    anime_title: str,
    season: int,
    episode: int,
    source_content_id: int,
    series_revision: str,
    files: list[dict[str, Any]],
) -> dict[str, Any]:
    video_root = video_root.resolve()
    generated_root = generated_root.resolve()
    if not video_root.is_dir() or video_root != generated_root / "videos":
        raise ValueError("Expected generated/videos canonical mounted source")
    folder = episode_folder_name(anime_title, season, episode)
    if type(source_content_id) is not int or source_content_id < 1:
        raise ValueError("sourceContentId must be positive")
    if not isinstance(series_revision, str) or not _REVISION.fullmatch(series_revision):
        raise ValueError("Unsafe recap seriesRevision")
    if not isinstance(files, list) or not 2 <= len(files) <= 12:
        raise ValueError("Expected 2..12 reviewed recap MP4s")

    verified: list[tuple[int, str, str, Path, int]] = []
    encountered: set[str] = set()
    for i, entry in enumerate(files, start=1):
        if not isinstance(entry, dict) or set(entry) != {"partNumber", "fileName", "expectedSha256"}:
            raise ValueError("Exact reviewed file identity required for every recap part")
        n, name, digest = entry["partNumber"], entry["fileName"], entry["expectedSha256"]
        if type(n) is not int or n != i:
            raise ValueError("Parts must be in exact numbered 1..N order")
        if not isinstance(name, str) or not _MP4_FILENAME.fullmatch(name):
            raise ValueError("Unsafe flat local recap MP4 name")
        if name in encountered:
            raise ValueError("Duplicate MP4 in same series")
        encountered.add(name)
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError("Full lowercase SHA256 required for each recap MP4")
        # Prevent mismatched episodes/series and accidental incorrect part assignment.
        episode_token = f"-s{season:02d}e{episode:02d}-recap-part{i}-"
        if not name.startswith(f"source{source_content_id}-") or episode_token not in name:
            raise ValueError("Source ID, season, episode or Part number mismatch")
        path = video_root / name
        if path.is_symlink() or not path.is_file():
            raise FileNotFoundError(f"Missing immutable local recap Part {i}")
        if _sha(path) != digest:
            raise ValueError(f"Part {i} bytes differ from reviewed full SHA256")
        verified.append((i, name, digest, path, path.stat().st_size))

    dest = generated_root / "recaps" / folder
    if dest.is_symlink():
        raise ValueError("Recap collection cannot be a symlink")
    dest.mkdir(parents=True, exist_ok=True)
    if dest.resolve() != dest:
        raise ValueError("Recap collection must be a local canonical directory")

    manifest = {
        "sourceContentId": source_content_id,
        "recapSeriesRevision": series_revision,
        "animeTitle": anime_title,
        "season": season,
        "episode": episode,
        "totalParts": len(files),
        "status": "HASH_VERIFIED_LOCAL_REVIEW_COLLECTION_NOT_PUBLISH_READY",
        "outputDirectory": f"generated/recaps/{folder}",
        "youtubeUploaded": False,
        "existingVideosPreserved": True,
        "files": [
            {
                "partNumber": n,
                "fileName": name,
                "sha256": digest,
                "sizeBytes": size,
                "archivePath": f"generated/recaps/{folder}/{name}",
            }
            for n, name, digest, _, size in verified
        ],
    }
    body = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    manifest_path = dest / _MANIFEST
    if manifest_path.exists() or manifest_path.is_symlink():
        if manifest_path.is_symlink() or not manifest_path.is_file() or manifest_path.read_bytes() != body:
            raise ValueError("Conflicting immutable existing recap manifest")

    results: list[dict[str, Any]] = []
    for n, name, digest, src, size in verified:
        target = dest / name
        reused = False
        if target.exists() or target.is_symlink():
            if target.is_symlink() or not target.is_file() or _sha(target) != digest:
                raise ValueError(f"Conflicting archived recap Part {n}")
            reused = True
        else:
            with tempfile.TemporaryDirectory(prefix=".recap-verified-", dir=dest) as scratch:
                staged = Path(scratch) / name
                shutil.copyfile(src, staged)
                if staged.stat().st_size != size or _sha(staged) != digest:
                    raise ValueError(f"Archived Part {n} copy hash mismatch")
                if target.exists() or target.is_symlink():
                    raise ValueError("Concurrent archive target; no overwrite permitted")
                os.rename(staged, target)
        results.append({
            "partNumber": n,
            "archivePath": f"generated/recaps/{folder}/{name}",
            "sha256": digest,
            "sizeBytes": size,
            "reusedExisting": reused,
        })

    if not manifest_path.exists():
        with manifest_path.open("xb") as dest_file:
            dest_file.write(body)
    if _sha(manifest_path) != hashlib.sha256(body).hexdigest():
        raise ValueError("Recap manifest hash mismatch")

    return {
        "status": "ARCHIVED_VERIFIED_EPISODE_RECAP_PARTS",
        "outputDirectory": manifest["outputDirectory"],
        "manifestPath": f"generated/recaps/{folder}/{_MANIFEST}",
        "manifestSha256": _sha(manifest_path),
        "totalParts": len(files),
        "files": results,
        "originalsPreserved": True,
        "reencoded": False,
        "youtubeUploaded": False,
    }
