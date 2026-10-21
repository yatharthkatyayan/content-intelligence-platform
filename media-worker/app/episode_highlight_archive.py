"""Hash-verified source-first anime Highlight collection, without dual final-folder copies.

This is a companion to the proven recap-only exporter. Immutable source MP4s
must already exist under generated/videos and their independently reviewed
full SHA256 values must be supplied. No re-encode, YouTube call, DB job,
arbitrary local file path, overwrite, or symlink follows.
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

from .episode_collection_paths import media_collection_relative_path

_MP4_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{4,180}\.mp4")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_REVISION = re.compile(r"[A-Za-z0-9._-]{1,64}")
_MANIFEST = "highlight-series-manifest.json"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def archive_episode_highlights(
    video_root: Path,
    generated_root: Path,
    *,
    anime_title: str,
    season: int,
    episode: int,
    source_content_id: int,
    collection_revision: str,
    files: list[dict[str, Any]],
    reconcile_exact_selection: bool = False,
) -> dict[str, Any]:
    """Store independently reviewed Highlights in the one canonical episode folder.

    Supports exact owner-approved sparse Highlight numbers (e.g. 03 and 04) without
    silently archiving unrelated prior revisions. Idempotent if prior bytes match. This
    copies only the Highlights collection, not generated/final/.
    """
    original_video_root = Path(video_root)
    original_generated_root = Path(generated_root)
    if original_video_root.is_symlink() or not original_video_root.is_dir():
        raise ValueError("Original generated/videos must be a real directory")
    video_root = original_video_root.resolve()
    generated_root = original_generated_root.resolve()
    if video_root != generated_root / "videos":
        raise ValueError("Expected canonical generated/videos source root")

    relative_collection = media_collection_relative_path(
        "highlights", anime_title, season, episode,
    )
    if type(source_content_id) is not int or source_content_id < 1:
        raise ValueError("sourceContentId must be positive")
    if not isinstance(collection_revision, str) or not _REVISION.fullmatch(collection_revision):
        raise ValueError("Unsafe highlight collectionRevision")
    if not isinstance(files, list) or not 1 <= len(files) <= 12:
        raise ValueError("Expected 1..12 reviewed Highlight MP4s")

    verified: list[tuple[int, str, str, Path, int]] = []
    seen: set[str] = set()
    prior_highlight_number = 0
    for entry in files:
        if not isinstance(entry, dict) or set(entry) != {
            "highlightNumber", "fileName", "expectedSha256",
        }:
            raise ValueError("Exact highlightNumber/fileName/expectedSha256 required")
        number, name, digest = (
            entry["highlightNumber"], entry["fileName"], entry["expectedSha256"],
        )
        if (type(number) is not int or not 1 <= number <= 12
                or number <= prior_highlight_number):
            raise ValueError("Highlight numbers must be unique, ascending 1..12")
        prior_highlight_number = number
        if not isinstance(name, str) or not _MP4_NAME.fullmatch(name):
            raise ValueError("Unsafe flat MP4 filename")
        if name in seen:
            raise ValueError("Duplicate Highlight MP4 filename")
        seen.add(name)
        token = f"-s{season:02d}e{episode:02d}-highlight-{number:02d}-"
        if not name.startswith(f"source{source_content_id}-") or token not in name:
            raise ValueError("Source, season, episode or Highlight identity mismatch")
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError("Full lowercase SHA256 required")
        source = video_root / name
        if source.is_symlink() or not source.is_file():
            raise FileNotFoundError(f"Missing reviewed Highlight {number}")
        size = source.stat().st_size
        if _sha(source) != digest:
            raise ValueError(f"Reviewed Highlight {number} source SHA256 mismatch")
        verified.append((number, name, digest, source, size))

    dest = generated_root / "highlights" / relative_collection.split("/", 2)[2]
    if (generated_root / "highlights").is_symlink() or dest.is_symlink():
        raise ValueError("Highlight archive directories may not be symlinks")
    # Preflight ALL conflicts before making any destination directories or copies.
    manifest = {
        "sourceContentId": source_content_id,
        "collectionRevision": collection_revision,
        "animeTitle": anime_title,
        "season": season,
        "episode": episode,
        "totalHighlights": len(verified),
        "status": "HASH_VERIFIED_LOCAL_HIGHLIGHTS_REVIEW_COLLECTION_NOT_PUBLISHED",
        "outputDirectory": relative_collection,
        "youtubeUploaded": False,
        "rightsApproved": False,
        "originalsPreserved": True,
        "reencoded": False,
        "copiesInGeneratedFinal": False,
        "files": [
            {
                "highlightNumber": number,
                "fileName": name,
                "sha256": digest,
                "sizeBytes": size,
                "sourcePath": f"generated/videos/{name}",
                "collectionPath": f"{relative_collection}/{name}",
            }
            for number, name, digest, source, size in verified
        ],
    }
    content = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if reconcile_exact_selection:
        from .episode_highlight_reconcile import reconcile_episode_four_exact_selection
        return reconcile_episode_four_exact_selection(
            video_root, generated_root, dest, relative_collection, verified, content,
        )
    manifest_path = dest / _MANIFEST
    if manifest_path.exists() or manifest_path.is_symlink():
        if (manifest_path.is_symlink() or not manifest_path.is_file()
                or manifest_path.read_bytes() != content):
            raise ValueError("Conflicting immutable Highlight manifest")
    for number, name, digest, _, size in verified:
        target = dest / name
        if target.exists() or target.is_symlink():
            if (target.is_symlink() or not target.is_file()
                    or target.stat().st_size != size or _sha(target) != digest):
                raise ValueError(f"Conflicting archived Highlight {number}")

    (generated_root / "highlights").mkdir(parents=True, exist_ok=True)
    dest.mkdir(parents=True, exist_ok=True)
    if dest.resolve() != dest:
        raise ValueError("Highlight archive is not a canonical local directory")

    files_out: list[dict[str, Any]] = []
    for number, name, digest, source, size in verified:
        target = dest / name
        reused = target.is_file()
        if not reused:
            with tempfile.TemporaryDirectory(prefix=".verified-highlight-", dir=dest) as temp_dir:
                staged = Path(temp_dir) / name
                shutil.copyfile(source, staged)
                if staged.stat().st_size != size or _sha(staged) != digest:
                    raise ValueError(f"Archived Highlight {number} copy SHA256 mismatch")
                if target.exists() or target.is_symlink():
                    raise ValueError(f"Concurrent Highlight {number} archive creation")
                os.rename(staged, target)
        if _sha(target) != digest or _sha(source) != digest:
            raise ValueError(f"Archived Highlight {number} full-SHA recheck failed")
        files_out.append({
            "highlightNumber": number,
            "collectionPath": f"{relative_collection}/{name}",
            "sha256": digest,
            "sizeBytes": size,
            "reusedExisting": reused,
        })

    if not manifest_path.exists():
        with manifest_path.open("xb") as output:
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
    manifest_sha = hashlib.sha256(content).hexdigest()
    if _sha(manifest_path) != manifest_sha:
        raise ValueError("Highlight archive manifest SHA mismatch")

    return {
        "status": "ARCHIVED_VERIFIED_EPISODE_HIGHLIGHTS",
        "collectionDirectory": relative_collection,
        "manifestPath": f"{relative_collection}/{_MANIFEST}",
        "manifestSha256": manifest_sha,
        "totalHighlights": len(verified),
        "files": files_out,
        "originalsPreserved": True,
        "reencoded": False,
        "youtubeUploaded": False,
        "copiesInGeneratedFinal": False,
    }
