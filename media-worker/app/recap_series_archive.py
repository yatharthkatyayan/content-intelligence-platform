"""Source119 Sendai r2: immutable six-file user-approved recap archive.

Copies the exact already-rendered 1080x1080 MP4 bytes to a dedicated
Windows-visible generated/recaps/JJK - Season 03 - Episode 12/ folder. No FFmpeg,
re-encoding, TTS, YouTube Analytics, upload/publish or path from the caller.

This is a series organization / upload-selection folder, not a claim
of complete independent full audiovisual QA or copyright clearance.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from typing import Any

from .episode_collection_paths import episode_folder_name

SERIES_FOLDER = episode_folder_name("JJK", 3, 12)
LEGACY_SERIES_FOLDER = "source119-sendai-r2"
LEGACY_MANIFEST_SHA256 = "ff60b292ead2adc023e7e90b9feead4df365562472aa1a0c823d9c12ced2d4b1"
LEGACY_MANIFEST_BACKUP = "recap-series-manifest.legacy-source119.json"
FILES: tuple[tuple[int, str, str], ...] = (
    (1, "source119-sendai-recap-part1-white-aml-brand-v5.mp4",
     "02b16749ae87366de182122119f2ca9c537e8b35cf76677fabb5c92b2b7ac747"),
    (2, "source119-sendai-recap-part2-white-aml-brand-v3.mp4",
     "bbf12481fdeea1584aa60bb4d77faf0aec8e47f1bcad566b0b2b0b82462f64b0"),
    (3, "source119-sendai-recap-part3-white-aml-brand-v3.mp4",
     "7d20c29255260932977290f229306f94f0a3c81a165acf0ad88e4e2aeb2291b2"),
    (4, "source119-sendai-recap-part4-rika-five-minute-native-square-brand-v1.mp4",
     "722a0269d841f1a31bc033422714d4346bb9be5b55bed01f55f8d2b6aa80817a"),
    (5, "source119-sendai-recap-part5-triple-domain-collapse-native-square-brand-v1.mp4",
     "92861f273eafe9d8d1a7b89433a8508d0b833c6b3fe2b3024fd4e87e05c219de"),
    (6, "source119-sendai-recap-part6-ryu-final-dessert-native-square-brand-v1.mp4",
     "c3eadd08ad3b416fd2400385fc12a002f082ff10b49d7c1a74fff348c5c67674"),
)
MANIFEST = "recap-series-manifest.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for data in iter(lambda: source.read(4 * 1024 * 1024), b""):
            digest.update(data)
    return digest.hexdigest()


def archive_six_sendai_recaps(
    video_root: Path,
    generated_root: Path,
) -> dict[str, Any]:
    """Verify ALL six sources first, then copy exact bytes, resumably.

    Existing exact-byte copies are reused. Conflicting files are never
    overwritten, deleted or silently renamed. Prior review render files
    are kept in generated/videos.
    """
    video_root = video_root.resolve()
    generated_root = generated_root.resolve()
    if (
        not video_root.is_dir()
        or video_root != generated_root / "videos"
        or len(FILES) != 6
    ):
        raise ValueError("Expected canonical generated/videos source directory")

    checked: list[tuple[int, str, str, Path, int]] = []
    for number, filename, expected_sha in FILES:
        source = video_root / filename
        if source.is_symlink() or not source.is_file():
            raise FileNotFoundError(f"Missing verified local recap Part {number}")
        current_sha = _sha256(source)
        if current_sha != expected_sha:
            raise ValueError(f"Part {number} SHA256 is not its approved revision")
        checked.append((number, filename, expected_sha, source, source.stat().st_size))

    # Prior completed six-file archive used the internal source ID as its
    # Windows folder name. Rename that EXISTING directory on the SAME volume,
    # without touching any MP4 bytes or creating six redundant copies.
    destination = generated_root / "recaps" / SERIES_FOLDER
    legacy = generated_root / "recaps" / LEGACY_SERIES_FOLDER
    if legacy.exists() or legacy.is_symlink():
        if legacy.is_symlink() or not legacy.is_dir():
            raise ValueError("Legacy episode archive path cannot be a symlink")
        if destination.exists() or destination.is_symlink():
            raise ValueError("Both legacy and named recap folders exist; fail closed")
        legacy_manifest = legacy / MANIFEST
        if (
            legacy_manifest.is_symlink()
            or not legacy_manifest.is_file()
            or _sha256(legacy_manifest) != LEGACY_MANIFEST_SHA256
        ):
            raise ValueError("Unexpected legacy manifest; refuse folder migration")
        for part, name, expected, _, _ in checked:
            entry = legacy / name
            if entry.is_symlink() or not entry.is_file() or _sha256(entry) != expected:
                raise ValueError(
                    f"Legacy archived Part {part} is missing or modified"
                )
        if any(
            child.name not in {MANIFEST} | {item[1] for item in FILES}
            for child in legacy.iterdir()
        ):
            raise ValueError("Unexpected files in old archive; refusing rename")
        # Directory rename is atomic on this generated host mount; originals
        # in generated/videos are outside the moved folder.
        legacy.rename(destination)
        # Manifest describes the old folder; preserve previous provenance,
        # then write an updated manifest for the new human-readable name.
        (destination / MANIFEST).rename(destination / LEGACY_MANIFEST_BACKUP)
    destination.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink() or destination.resolve() != destination:
        raise ValueError("Recap archive path is not an ordinary canonical folder")

    results: list[dict[str, Any]] = []
    for part, filename, expected_sha, source, size in checked:
        target = destination / filename
        reused = False
        if target.exists() or target.is_symlink():
            if target.is_symlink() or not target.is_file() or _sha256(target) != expected_sha:
                raise ValueError(f"Conflicting archived recap Part {part}; never overwrite")
            reused = True
        else:
            # Temp on same mount so successful move is atomic to local viewers.
            with tempfile.TemporaryDirectory(prefix=".recap-import-", dir=destination) as scratch:
                staging = Path(scratch) / filename
                shutil.copyfile(source, staging)
                if _sha256(staging) != expected_sha or staging.stat().st_size != size:
                    raise ValueError(f"Part {part} archive copy verification failed")
                if target.exists():
                    raise ValueError(f"Concurrent archive target Part {part}")
                os.rename(staging, target)
        if _sha256(target) != expected_sha:
            raise ValueError(f"Part {part} archived byte fingerprint mismatch")
        results.append({
            "partNumber": part,
            "fileName": filename,
            "archivePath": f"generated/recaps/{SERIES_FOLDER}/{filename}",
            "sha256": expected_sha,
            "sizeBytes": size,
            "reusedExisting": reused,
        })

    manifest = {
        "sourceContentId": 119,
        "recapSeriesRevision": "sendai-recap-r2",
        "totalParts": 6,
        "status": "USER_ACCEPTED_REVIEW_RENDITIONS_AWAITING_PUBLICATION_STRATEGY",
        "geometry": "1080x1080",
        "youtubePublication": "USER_ONLY_MANUAL_STUDIO_NOT_SCHEDULED",
        "outputDirectory": f"generated/recaps/{SERIES_FOLDER}",
        # Do not embed per-call reusedExisting in immutable manifest; this
        # value changes between first archive and safe idempotent rechecks.
        "files": [{k: v for k, v in item.items() if k != "reusedExisting"}
                  for item in results],
    }
    manifest_path = destination / MANIFEST
    body = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if manifest_path.exists():
        if manifest_path.is_symlink() or manifest_path.read_bytes() != body:
            raise ValueError("Conflicting existing recap manifest; refusing overwrite")
    else:
        with manifest_path.open("xb") as handle:
            handle.write(body)

    return {
        "status": "ARCHIVED_SIX_VERIFIED_MP4S",
        "outputDirectory": manifest["outputDirectory"],
        "totalParts": 6,
        "manifestPath": f"generated/recaps/{SERIES_FOLDER}/{MANIFEST}",
        "manifestSha256": _sha256(manifest_path),
        "totalSizeBytes": sum(x["sizeBytes"] for x in results),
        "files": results,
        "existingVideosPreserved": True,
        "reencoded": False,
        "youtubeUploaded": False,
    }
