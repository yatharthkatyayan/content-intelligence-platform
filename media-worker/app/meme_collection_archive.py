"""Hash-verified, no-reencode local archive of owner-approved anime meme Shorts.

Only exact locally rendered generated/videos/meme-*.mp4 bytes can enter an
owner-named meme-type collection. A per-video immutable manifest permits
multiple Shorts in the same comic-template category, and repeated dispatch is
idempotent. No YouTube, generated/final, episodic folders or renderer calls.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

_VIDEO_NAME = re.compile(r"meme-[A-Za-z0-9][A-Za-z0-9._-]{3,170}\.mp4\Z")
_MIME_TYPE = re.compile(r"[A-Z][A-Za-z0-9]*(?:[ -][A-Za-z0-9]+)*\Z")
_BATCH_NAME = re.compile(r"Batch [A-Z][a-z]{1,18}\Z")
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{2,95}\Z")
_REVISION = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{2,63}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_RENDER_PLAN = re.compile(r"docs/short-production-runs/[A-Za-z0-9][A-Za-z0-9._-]*\.json\Z")
_BLOCKED_WINDOWS_NAMES = {"CON", "PRN", "AUX", "NUL"} | {
    f"{prefix}{index}" for prefix in ("COM", "LPT") for index in range(1, 10)
}


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _is_regular_file(path: Path) -> bool:
    return path.is_file() and not path.is_symlink()


def archive_approved_meme(
    video_root: Path,
    generated_root: Path,
    *,
    meme_type: str,
    meme_id: str,
    family_id: str,
    collection_revision: str,
    source_file_name: str,
    expected_sha256: str,
    render_plan_repo_file: str,
    owner_approved: bool,
    batch_name: str | None = None,
) -> dict:
    """Store approved exact bytes under memes/Meme Type and a provenance sidecar."""
    if owner_approved is not True:
        raise ValueError("Meme archive requires explicit ownerApproved=true")
    if (not isinstance(meme_type, str) or not 3 <= len(meme_type) <= 60
            or not _MIME_TYPE.fullmatch(meme_type)
            or meme_type.upper() in _BLOCKED_WINDOWS_NAMES):
        raise ValueError("Invalid human-readable memeType")
    if batch_name is not None and (not isinstance(batch_name, str)
                                    or not _BATCH_NAME.fullmatch(batch_name)
                                    or len(batch_name) > 40):
        raise ValueError("Invalid human-readable batchName")
    for name, value in (("memeId", meme_id), ("familyId", family_id)):
        if not isinstance(value, str) or not _ID.fullmatch(value):
            raise ValueError(f"Invalid {name}")
    if not isinstance(collection_revision, str) or not _REVISION.fullmatch(collection_revision):
        raise ValueError("Invalid collectionRevision")
    if not isinstance(source_file_name, str) or not _VIDEO_NAME.fullmatch(source_file_name):
        raise ValueError("Expected a safe flat meme-*.mp4 filename")
    if not isinstance(expected_sha256, str) or not _SHA256.fullmatch(expected_sha256):
        raise ValueError("expectedSha256 must be lowercase 64-character SHA256")
    if (not isinstance(render_plan_repo_file, str)
            or not _RENDER_PLAN.fullmatch(render_plan_repo_file)):
        raise ValueError("renderPlanRepoFile must reference a vetted production JSON")

    root = Path(generated_root)
    video_path = Path(video_root)
    if root.is_symlink() or video_path.is_symlink() or not root.is_dir() or not video_path.is_dir():
        raise ValueError("Canonical local generated root and videos directory required")
    root = root.resolve()
    video_path = video_path.resolve()
    if video_path != root / "videos":
        raise ValueError("Only canonical generated/videos input is allowed")

    source = video_path / source_file_name
    if not _is_regular_file(source):
        raise FileNotFoundError(f"Missing actual immutable meme render: {source_file_name}")
    actual_sha = file_sha256(source)
    if actual_sha != expected_sha256:
        raise ValueError("Source SHA256 mismatch: refusing stale or substituted MP4")
    source_size = source.stat().st_size
    if source_size < 1:
        raise ValueError("Refusing empty MP4")

    meme_root = root / "memes"
    batch_root = meme_root / batch_name if batch_name is not None else meme_root
    destination_dir = batch_root / meme_type
    for directory in (meme_root, batch_root, destination_dir):
        if directory.is_symlink():
            raise ValueError("Meme output directory may not be a symlink")
        if directory.exists() and not directory.is_dir():
            raise ValueError("Meme output must be a directory")

    destination = destination_dir / source_file_name
    sidecar = destination_dir / f"{source_file_name[:-4]}.manifest.json"
    manifest = {
        "formatType": "ANIME_MEME",
        "memeType": meme_type,
        "memeId": meme_id,
        "familyId": family_id,
        "collectionRevision": collection_revision,
        "sourceFileName": source_file_name,
        "sourceRelativePath": f"generated/videos/{source_file_name}",
        "releaseRelativePath": (
            f"generated/memes/{batch_name}/{meme_type}/{source_file_name}"
            if batch_name is not None
            else f"generated/memes/{meme_type}/{source_file_name}"
        ),
        "sourceSha256": expected_sha256,
        "sizeBytes": source_size,
        "renderPlanRepoFile": render_plan_repo_file,
        "ownerApproved": True,
        "published": False,
    }
    if batch_name is not None:
        manifest["batchName"] = batch_name
    manifest_bytes = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode("utf-8")
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()

    if sidecar.exists():
        if not _is_regular_file(sidecar) or sidecar.read_bytes() != manifest_bytes:
            raise ValueError("Conflicting immutable meme provenance manifest")
    if destination.exists():
        if not _is_regular_file(destination) or file_sha256(destination) != expected_sha256:
            raise ValueError("Conflicting archived meme output; do not overwrite")

    destination_dir.mkdir(parents=True, exist_ok=True)
    reused = destination.exists()
    if not reused:
        fd, temporary_name = tempfile.mkstemp(prefix=".meme-archive-", suffix=".tmp", dir=destination_dir)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as target, source.open("rb") as origin:
                shutil.copyfileobj(origin, target, length=4 * 1024 * 1024)
                target.flush()
                os.fsync(target.fileno())
            if file_sha256(temporary) != expected_sha256:
                raise ValueError("Meme copy SHA256 mismatch")
            if destination.exists():
                raise ValueError("Target appeared during copy; refusing overwrite")
            # Same filesystem atomic promotion. Never encode or modify source.
            temporary.rename(destination)
        finally:
            temporary.unlink(missing_ok=True)

    if not sidecar.exists():
        fd, temporary_name = tempfile.mkstemp(prefix=".meme-provenance-", suffix=".tmp", dir=destination_dir)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as target:
                target.write(manifest_bytes)
                target.flush()
                os.fsync(target.fileno())
            if sidecar.exists():
                raise ValueError("Manifest appeared during archive; refusing overwrite")
            temporary.rename(sidecar)
        finally:
            temporary.unlink(missing_ok=True)

    # Read back the exact permanent bytes, not just the temporary candidate.
    if file_sha256(destination) != expected_sha256 or file_sha256(sidecar) != manifest_sha:
        raise ValueError("Final archive readback SHA256 mismatch")

    return {
        "memeType": meme_type,
        "memeId": meme_id,
        "batchName": batch_name,
        "collectionDirectory": str(destination_dir),
        "archivedFile": str(destination),
        "manifestFile": str(sidecar),
        "sha256": expected_sha256,
        "manifestSha256": manifest_sha,
        "sizeBytes": source_size,
        "reusedExisting": reused,
        "sourcePreserved": source.is_file(),
        "copiesInGeneratedFinal": False,
        "youtubeUploaded": False,
    }
