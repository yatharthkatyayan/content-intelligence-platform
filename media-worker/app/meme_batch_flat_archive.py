"""Owner-approved atomic Batch One replacement: ten audio MP4s, no type subfolders.

This has no arbitrary source/destination path inputs. A pinned GitHub manifest
controls exact source and legacy collection hashes. Preserve original previews
and silent masters in generated/videos; remove only the validated legacy
Batch One type folders after a complete, verified flat-directory swap.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

from .meme_collection_archive import file_sha256

_SHA = re.compile(r"[a-f0-9]{64}\Z")
_OLD_NAME = re.compile(r"meme-jjk-s02e[0-9]{2}-[a-z0-9-]+-square-sdr-bold-r[1-9]\.mp4\Z")
_NEW_NAME = re.compile(r"meme-jjk-s02e[0-9]{2}-[a-z0-9-]+-square-sdr-bold-r[1-9]-soundtest-r2\.mp4\Z")
_RELEASE_NAME = re.compile(r"(?:0[1-9]|10)-meme-jjk-s02e[0-9]{2}-[a-z0-9-]+-square-sdr-bold-r[1-9]-audio\.mp4\Z")
_TYPE = re.compile(r"[A-Z][A-Za-z0-9]*(?:[ -][A-Za-z0-9]+)*\Z")
_AUDIO = re.compile(r"[A-Za-z0-9][A-Za-z0-9._ ()-]{0,160}\.m4a\Z")
_EXPECTED = {"sequence", "memeType", "memeId", "legacyFileName",
             "legacySha256", "legacyManifestSha256", "audioPreviewFileName",
             "audioPreviewSha256", "audioFileName", "audioSha256", "releaseFileName"}


def _valid_file(path: Path) -> bool:
    return path.is_file() and not path.is_symlink()


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


def _list_no_symlinks(directory: Path) -> list[Path]:
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Batch directory must be a regular directory")
    files = list(directory.iterdir())
    if any(f.is_symlink() for f in files):
        raise ValueError("Batch directory contains a forbidden symlink")
    return files


def _validate_spec(files: list[dict]) -> None:
    if not isinstance(files, list) or len(files) != 10:
        raise ValueError("Batch One requires exactly ten selected audio entries")
    ids, old_names, preview_names, release_names, types = set(), set(), set(), set(), set()
    for entry in files:
        if not isinstance(entry, dict) or set(entry) != _EXPECTED:
            raise ValueError("Invalid flat batch file entry schema")
        n = entry["sequence"]
        if not isinstance(n, int) or isinstance(n, bool) or n not in range(1, 11):
            raise ValueError("Sequence must be an integer from 1 to 10")
        ids.add(n)
        for key in ("legacySha256", "legacyManifestSha256", "audioPreviewSha256",
                    "audioSha256"):
            if not _valid_sha(entry[key]):
                raise ValueError(f"Invalid {key}")
        if (not isinstance(entry["legacyFileName"], str)
                or not _OLD_NAME.fullmatch(entry["legacyFileName"])
                or not isinstance(entry["audioPreviewFileName"], str)
                or not _NEW_NAME.fullmatch(entry["audioPreviewFileName"])
                or entry["audioPreviewFileName"] !=
                entry["legacyFileName"][:-4] + "-soundtest-r2.mp4"):
            raise ValueError("Invalid or mismatched source audio preview naming")
        if (not isinstance(entry["releaseFileName"], str)
                or not _RELEASE_NAME.fullmatch(entry["releaseFileName"])
                or entry["releaseFileName"] !=
                f"{n:02d}-" + entry["legacyFileName"][:-4] + "-audio.mp4"):
            raise ValueError("Unsafe or noncanonical audio release filename")
        if (not isinstance(entry["audioFileName"], str)
                or not _AUDIO.fullmatch(entry["audioFileName"])
                or not isinstance(entry["memeType"], str)
                or not _TYPE.fullmatch(entry["memeType"])
                or entry["memeType"] in {"Batch One", "CON", "NUL"}
                or not isinstance(entry["memeId"], str)
                or not re.fullmatch(r"M-POT-20261021-[0-9]{2}", entry["memeId"])
                or not entry["memeId"].endswith(f"{n:02d}")):
            raise ValueError("Invalid name or meme identity")
        old_names.add(entry["legacyFileName"])
        preview_names.add(entry["audioPreviewFileName"])
        release_names.add(entry["releaseFileName"])
        types.add(entry["memeType"])
    if (ids != set(range(1, 11)) or len(old_names) != 10
            or len(preview_names) != 10 or len(release_names) != 10
            or len(types) != 10):
        raise ValueError("Duplicate/missing batch members")


def _validate_old_batch(batch: Path, files: list[dict]) -> None:
    expected_types = {entry["memeType"] for entry in files}
    if {p.name for p in _list_no_symlinks(batch)} != expected_types:
        raise ValueError("Old Batch One contains unexpected or missing category folders")
    for entry in files:
        folder = batch / entry["memeType"]
        name = entry["legacyFileName"]
        expected_files = {name, name[:-4] + ".manifest.json"}
        if {p.name for p in _list_no_symlinks(folder)} != expected_files:
            raise ValueError(f"Old Batch One category has unexpected files: {entry['memeType']}")
        if (not _valid_file(folder / name)
                or file_sha256(folder / name) != entry["legacySha256"]
                or not _valid_file(folder / (name[:-4] + ".manifest.json"))
                or file_sha256(folder / (name[:-4] + ".manifest.json"))
                != entry["legacyManifestSha256"]):
            raise ValueError(f"Old Batch One checksum mismatch: {entry['sequence']}")


def _validate_preview(video_root: Path, audio_root: Path, entry: dict) -> Path:
    source = video_root / entry["audioPreviewFileName"]
    if not _valid_file(source) or file_sha256(source) != entry["audioPreviewSha256"]:
        raise ValueError(f"Missing/mismatched audio MP4 #{entry['sequence']}")
    provenance_path = video_root / (entry["audioPreviewFileName"][:-4] + ".soundtest.json")
    if not _valid_file(provenance_path):
        raise ValueError("Missing soundtest provenance")
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    if (provenance.get("previewSha256") != entry["audioPreviewSha256"]
            or provenance.get("sourceSha256") != entry["legacySha256"]
            or provenance.get("audioSha256") != entry["audioSha256"]
            or provenance.get("alignmentMode") != "END_ALIGNED"
            or provenance.get("videoCodecCopied") is not True
            or provenance.get("audioEndedWithVideo") is not True
            or provenance.get("youtubeUploaded") is not False):
        raise ValueError("Audio preview provenance mismatch")
    if (provenance.get("sourceRelativePath")
            != f"generated/videos/{entry['legacyFileName']}"
            or provenance.get("audioRelativePath")
            != f"generated/audio/meme/{entry['audioFileName']}"
            or provenance.get("previewRelativePath")
            != f"generated/videos/{entry['audioPreviewFileName']}"):
        raise ValueError("Audio preview provenance points outside pin")
    # Sound itself is a separate, immutable source; never rewrite/re-encode it.
    sound = audio_root / entry["audioFileName"]
    if not _valid_file(sound) or file_sha256(sound) != entry["audioSha256"]:
        raise ValueError("Selected source audio missing or hash mismatch")
    return source


def replace_batch_one_flat_audio(generated_root: Path, *,
                                 batch_name: str,
                                 owner_approved: bool,
                                 files: list[dict]) -> dict:
    if batch_name != "Batch One" or owner_approved is not True:
        raise ValueError("Only explicit owner-approved Batch One may be replaced")
    _validate_spec(files)
    root = Path(generated_root)
    video_root, audio_root = root / "videos", root / "audio" / "meme"
    meme_root, batch = root / "memes", root / "memes" / "Batch One"
    for path in (root, video_root, root / "audio", audio_root, meme_root):
        if path.is_symlink() or not path.is_dir():
            raise ValueError("Missing or symlinked canonical generated directory")
    if batch.is_symlink() or not batch.is_dir():
        raise ValueError("Existing Batch One directory missing or unsafe")
    files = sorted(files, key=lambda x: x["sequence"])
    target_names = {entry["releaseFileName"] for entry in files}
    out_records = [{
        "sequence": x["sequence"], "memeId": x["memeId"],
        "memeType": x["memeType"], "releaseFileName": x["releaseFileName"],
        "releaseRelativePath": f"generated/memes/Batch One/{x['releaseFileName']}",
        "sha256": x["audioPreviewSha256"],
        "audioFileName": x["audioFileName"],
        "audioSha256": x["audioSha256"],
        "sourceSha256": x["legacySha256"],
        "previewSourceRelativePath": f"generated/videos/{x['audioPreviewFileName']}",
    } for x in files]
    manifest = {
        "formatType": "ANIME_MEME_BATCH_FLAT",
        "batchName": "Batch One", "ownerApproved": True, "published": False,
        "rightsStatus": "LOCAL_AUDIO_RIGHTS_UNVERIFIED_CHECK_BEFORE_UPLOAD",
        "releaseCount": 10, "orderedFiles": out_records,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    # Retry is strictly idempotent if the completed batch already exists.
    if (batch / "batch-one-manifest.json").is_file():
        if {p.name for p in _list_no_symlinks(batch)} != (
                target_names | {"batch-one-manifest.json"}):
            raise ValueError("Existing flat batch has unexpected content")
        if file_sha256(batch / "batch-one-manifest.json") != manifest_sha:
            raise ValueError("Existing flat batch manifest hash conflict")
        for entry in files:
            if file_sha256(batch / entry["releaseFileName"]) != entry["audioPreviewSha256"]:
                raise ValueError("Existing flat batch MP4 hash conflict")
        return {
            "batchName": "Batch One", "reusedExisting": True,
            "releaseRelativeDirectory": "generated/memes/Batch One",
            "releasedCount": 10, "audioPresent": True,
            "oldTypeFoldersRemoved": True, "manifestSha256": manifest_sha,
            "files": out_records, "sourcePreserved": True, "youtubeUploaded": False,
        }
    _validate_old_batch(batch, files)
    sources = [_validate_preview(video_root, audio_root, e) for e in files]
    # Only one pending migration is allowed and there may not be unfamiliar
    # batch-specific scratch/backup material to accidentally delete.
    existing_scratch = [p for p in meme_root.iterdir()
                        if p.name.startswith(".Batch-One-stage-")
                        or p.name.startswith(".Batch-One-backup-")]
    if existing_scratch:
        raise ValueError("Previous pending batch migration exists; recover it safely")
    stage = Path(tempfile.mkdtemp(prefix=".Batch-One-stage-", dir=meme_root))
    backup = meme_root / (".Batch-One-backup-" + manifest_sha[:16])
    swapped = False
    old_moved = False
    try:
        for entry, source in zip(files, sources):
            target = stage / entry["releaseFileName"]
            with source.open("rb") as infile, target.open("xb") as outfile:
                shutil.copyfileobj(infile, outfile, length=4 * 1024 * 1024)
                outfile.flush()
                os.fsync(outfile.fileno())
            if file_sha256(target) != entry["audioPreviewSha256"]:
                raise ValueError("Staged audio video hash mismatch")
        with (stage / "batch-one-manifest.json").open("xb") as outfile:
            outfile.write(manifest_bytes)
            outfile.flush()
            os.fsync(outfile.fileno())
        if {p.name for p in _list_no_symlinks(stage)} != target_names | {"batch-one-manifest.json"}:
            raise ValueError("Staged flat batch mismatch")
        if file_sha256(stage / "batch-one-manifest.json") != manifest_sha:
            raise ValueError("Staged release manifest SHA mismatch")
        batch.rename(backup)
        old_moved = True
        try:
            stage.rename(batch)
            swapped = True
        except Exception:
            backup.rename(batch)
            old_moved = False
            raise
        # Verify permanent readback before any legacy deletion.
        if file_sha256(batch / "batch-one-manifest.json") != manifest_sha:
            raise ValueError("Final batch manifest mismatch")
        for entry in files:
            if file_sha256(batch / entry["releaseFileName"]) != entry["audioPreviewSha256"]:
                raise ValueError("Final batch MP4 readback mismatch")
        shutil.rmtree(backup)
        old_moved = False
        return {
            "batchName": "Batch One", "reusedExisting": False,
            "releaseRelativeDirectory": "generated/memes/Batch One",
            "releasedCount": 10, "audioPresent": True,
            "oldTypeFoldersRemoved": not backup.exists(),
            "manifestSha256": manifest_sha,
            "files": out_records, "sourcePreserved": all(s.is_file() for s in sources),
            "youtubeUploaded": False,
        }
    except Exception:
        if old_moved and backup.exists():
            if swapped and batch.exists():
                # This is the exact newly staged batch, not any user file tree.
                quarantine = meme_root / (".Batch-One-stage-rollback-" + manifest_sha[:16])
                batch.rename(quarantine)
                backup.rename(batch)
                shutil.rmtree(quarantine)
            elif not batch.exists():
                backup.rename(batch)
        raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
