"""Pinned, no-reencode local final export for five owner-accepted JJK S02E02 AMV Highlights.

Direct media.render-repo-file renders have GitHub-control provenance, not a DB
mediaJobId. Never fabricate one or pass these assets through the queue-only
media.final-short.promote endpoint. Fail closed on identity and byte mismatch.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from .episode_collection_paths import episode_folder_name

_SOURCE_ID = 87
_FOLDER = episode_folder_name("JJK", 2, 2)
_FINAL_MANIFEST = "source87-jjk-s02e02-highlights-final-manifest.json"
_COLLECTION_MANIFEST = "highlight-series-manifest.json"
_QA_LEDGER = "docs/short-production-runs/2026-10-20-source87-episode2-all-amv-highlights-and-corner-identity-run.md"
_HIGHLIGHTS = (
    ("01", "source87-jjk-s02e02-highlight-01-toji-strategy-amv-corner-r1.mp4",
     "8310d61c01aa6ed12d5899b2882cca65629d8017fa16119e49a79ee5820677da", 14467615, 5513, 5518, 40.456),
    ("02", "source87-jjk-s02e02-highlight-02-riko-school-choice-amv-corner-r1.mp4",
     "a0a5dd7ec2f5226f71f459f0f10c3a1fa16b93e8582f608e3cbfd7f597213dac", 22855274, 5514, 5519, 58.016),
    ("03", "source87-jjk-s02e02-highlight-03-geto-shikigami-amv-corner-v9.mp4",
     "45de9b08269fb38b2317f957c349d3a5f2ea302218762fb500a2062b7ad8ffd6", 20099625, 5515, 5520, 42.041),
    ("04", "source87-jjk-s02e02-highlight-04-gojo-school-extraction-amv-corner-r1.mp4",
     "52157ad734ad6a84f37e6ef3c303b777c561e8cf3e08740f9a51d01fe480fb13", 21786546, 5516, 5521, 35.326),
    ("05", "source87-jjk-s02e02-highlight-05-gojo-clones-blue-kuroi-amv-corner-r1.mp4",
     "acab6c349292b04b0987079ca2dd8ac7358eff9bb7c839dbb0df1467e94988dc", 27313075, 5517, 5522, 48.423),
)


def _hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_folder(path: Path) -> Path:
    if path.is_symlink():
        raise ValueError("Export target directory may not be symlinked")
    path.mkdir(parents=True, exist_ok=True)
    if path.resolve() != path:
        raise ValueError("Export target must be a canonical mounted directory")
    return path


def _checked_source(root: Path, name: str, sha: str, size: int) -> Path:
    source = root / name
    if source.is_symlink() or not source.is_file():
        raise FileNotFoundError(f"Missing source87 reviewed Highlight {name}")
    if source.stat().st_size != size or _hash(source) != sha:
        raise ValueError(f"Source87 reviewed Highlight bytes/hash mismatch: {name}")
    return source


def _copy_checked(source: Path, target: Path, sha: str, size: int) -> bool:
    if target.exists() or target.is_symlink():
        if target.is_symlink() or not target.is_file():
            raise ValueError(f"Unsafe existing final: {target.name}")
        if target.stat().st_size != size or _hash(target) != sha:
            raise ValueError(f"Conflicting existing final: {target.name}")
        return True
    staged = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=target.parent, prefix=".verified-source87-",
            suffix=".tmp", delete=False,
        ) as destination:
            staged = Path(destination.name)
            with source.open("rb") as origin:
                shutil.copyfileobj(origin, destination, length=1024 * 1024)
            destination.flush()
            os.fsync(destination.fileno())
        if staged.stat().st_size != size or _hash(staged) != sha:
            raise ValueError(f"Copied Highlight hash mismatch: {target.name}")
        if target.exists() or target.is_symlink():
            raise ValueError(f"Concurrent final path creation: {target.name}")
        os.rename(staged, target)
        staged = None
        return False
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def _write_manifest(path: Path, payload: dict) -> str:
    body = (json.dumps(payload, sort_keys=True, indent=2) + "\n").encode("utf-8")
    sha = hashlib.sha256(body).hexdigest()
    if path.exists() or path.is_symlink():
        if path.is_symlink() or not path.is_file() or path.read_bytes() != body:
            raise ValueError(f"Conflicting final manifest: {path.name}")
        return sha
    staged = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=path.parent, prefix=".source87-manifest-",
            suffix=".tmp", delete=False,
        ) as out:
            staged = Path(out.name)
            out.write(body)
            out.flush()
            os.fsync(out.fileno())
        if path.exists() or path.is_symlink():
            raise ValueError("Concurrent final manifest creation")
        os.rename(staged, path)
        staged = None
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
    if _hash(path) != sha:
        raise ValueError("Final manifest verification failed")
    return sha


def promote_source87_episode2_highlights(
    video_root: Path,
    generated_root: Path,
) -> dict:
    """Export ONLY five fixed, full-SHA-verified MP4s after explicit owner acceptance.

    Keeps original generated/videos masters. Copies bit-identical artifacts to
    generated/final AND the separate human-readable generated/highlights folder.
    This action is not a copyright, complete AV perception, or Studio approval.
    """
    generated_root = Path(generated_root).resolve()
    if Path(video_root).resolve() != generated_root / "videos":
        raise ValueError("Expected canonical generated/videos mount")
    if Path(video_root).is_symlink() or not Path(video_root).is_dir():
        raise ValueError("Source directory missing or symlinked")

    # Verify all source assets and all existing destinations BEFORE copying.
    final = generated_root / "final"
    collection = generated_root / "highlights" / _FOLDER
    for folder in (final, generated_root / "highlights", collection):
        if folder.is_symlink():
            raise ValueError("Export destination cannot be a symlink")
    sources = []
    for number, name, digest, size, render_issue, metadata_issue, duration in _HIGHLIGHTS:
        source = _checked_source(Path(video_root), name, digest, size)
        sources.append((number, name, digest, size, render_issue, metadata_issue, duration, source))
        for dest in (final, collection):
            target = dest / name
            if target.exists() or target.is_symlink():
                if target.is_symlink() or not target.is_file():
                    raise ValueError(f"Unsafe existing output: {name}")
                if target.stat().st_size != size or _hash(target) != digest:
                    raise ValueError(f"Existing output changed: {name}")

    rows = []
    final = _safe_folder(final)
    _safe_folder(generated_root / "highlights")
    collection = _safe_folder(collection)
    for number, name, digest, size, render_issue, metadata_issue, duration, source in sources:
        existing_final = _copy_checked(source, final / name, digest, size)
        existing_collection = _copy_checked(source, collection / name, digest, size)
        if (_hash(final / name) != digest or _hash(collection / name) != digest
                or _hash(source) != digest):
            raise ValueError(f"Final tri-copy verification failed: {name}")
        rows.append({
            "highlightNumber": number,
            "sourceFilePath": f"generated/videos/{name}",
            "finalPath": f"generated/final/{name}",
            "collectionPath": f"generated/highlights/{_FOLDER}/{name}",
            "sha256": digest,
            "sizeBytes": size,
            "durationSeconds": duration,
            "renderControlIssue": render_issue,
            "metadataControlIssue": metadata_issue,
            "mediaJobId": None,
            "alreadyPresentFinal": existing_final,
            "alreadyPresentCollection": existing_collection,
        })

    manifest = {
        "sourceContentId": _SOURCE_ID,
        "animeTitle": "JJK",
        "season": 2, "episode": 2,
        "status": "OWNER_ACCEPTED_AND_TECHNICALLY_VERIFIED_FINAL_COPY",
        "ownerAcceptance": "2026-10-20 five generated Shorts look good; requested final folder",
        "qaEvidencePath": _QA_LEDGER,
        "qaNote": "Metadata, decoded AAC continuity and loudness verified; no claim of full uninterrupted model AV listening or copyright clearance",
        "sourceFingerprint": "942952424ae41b064a24a0c0f6a3a6ce27f97b67b010beb60c8c3c1b39035ae5",
        "originalsPreserved": True, "reencoded": False,
        "youtubeUploaded": False, "rightsApproved": False,
        "files": [{key: val for key, val in row.items()
                   if not key.startswith("alreadyPresent")} for row in rows],
    }
    final_manifest_sha = _write_manifest(final / _FINAL_MANIFEST, manifest)
    collection_manifest_sha = _write_manifest(collection / _COLLECTION_MANIFEST, manifest)
    return {
        "status": "PROMOTED_VERIFIED_SOURCE87_HIGHLIGHTS",
        "count": len(rows),
        "finalDirectory": "generated/final",
        "collectionDirectory": f"generated/highlights/{_FOLDER}",
        "finalManifest": f"generated/final/{_FINAL_MANIFEST}",
        "finalManifestSha256": final_manifest_sha,
        "collectionManifest": f"generated/highlights/{_FOLDER}/{_COLLECTION_MANIFEST}",
        "collectionManifestSha256": collection_manifest_sha,
        "files": rows,
        "originalsPreserved": True, "reencoded": False, "youtubeUploaded": False,
    }
