"""Owner-specific, fail-closed Episode 4 Highlight collection reconciliation.

Only the four independently SHA-verified, owner-chosen source89 Episode04
Highlights can enter this operation. Preserve all generated/videos originals
and every other episode/format. An existing E04 folder is replaced only after
all its old MP4s are verified against their immutable generated/videos copies.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

from .episode_highlight_archive import _sha, _MANIFEST


_E04_FILENAME = re.compile(
    r"source89-jjk-s02e04-highlight-(0[1-4])-[A-Za-z0-9._-]+\.mp4"
)
_ALLOWED = {
    1: ("source89-jjk-s02e04-highlight-01-toji-geto-cursed-spirit-duel-amv-corner-r1.mp4",
        "538f5d057019267cabbec697c4c3cbe59a1e6c3e26e3f06ea952d9e94ebac87d"),
    2: ("source89-jjk-s02e04-highlight-02-gojo-returns-red-vs-toji-amv-corner-r1.mp4",
        "164d6f6831437c4d646a4d18f6b32c0b916448908615f17b5031ae3d1240955e"),
    3: ("source89-jjk-s02e04-highlight-03-honored-one-hollow-purple-toji-final-amv-corner-r2-no-narration.mp4",
        "2a9e2d1b244650fd5c1fcb62bcc9b236d6ee16f9841493be627434fa0b22f4ab"),
    4: ("source89-jjk-s02e04-highlight-04-gojo-geto-morality-amv-corner-r3-no-narration-facefix.mp4",
        "9a5cc1585cb0f4390e52d16e152d1643d2200c1a353b618d94ea081b6f7cec2c"),
}


def reconcile_episode_four_exact_selection(
    video_root: Path,
    generated_root: Path,
    dest: Path,
    relative_collection: str,
    verified: list[tuple[int, str, str, Path, int]],
    manifest_content: bytes,
) -> dict:
    """Atomically expose exactly H01 r1/H02 r1/H03 r2/H04 r3, no extras.

    Refuse to prune arbitrary/unknown files. A superseded MP4 must match the
    immutable same-name file under generated/videos byte for byte before it
    can be removed from the *release collection only* by the folder swap.
    """
    if (relative_collection
            != "generated/highlights/JJK - Season 02 - Episode 04"
            or len(verified) != 4
            or [i[0] for i in verified] != [1, 2, 3, 4]):
        raise ValueError("Exact reconciliation is reserved for Episode04's four Highlights")
    if any((name, sha) != _ALLOWED[num] for num, name, sha, _, _ in verified):
        raise ValueError("Release must match all four exact owner-selected source hashes")
    if dest != generated_root / "highlights" / "JJK - Season 02 - Episode 04":
        raise ValueError("Unexpected Highlight release location")

    highlights_root = generated_root / "highlights"
    if highlights_root.is_symlink() or dest.is_symlink():
        raise ValueError("Highlight collection may not be a symlink")
    if highlights_root.exists() and not highlights_root.is_dir():
        raise ValueError("Highlight collection root is not a directory")
    if dest.exists() and not dest.is_dir():
        raise ValueError("Episode04 release path is not a directory")

    selected_names = {name for _, name, _, _, _ in verified}
    old_names: set[str] = set()
    if dest.exists():
        for p in dest.iterdir():
            if p.is_symlink() or not p.is_file():
                raise ValueError("Unknown or nonregular file in Episode04 Highlights folder")
            if p.name == _MANIFEST:
                manifest = json.loads(p.read_text(encoding="utf-8"))
                if (not isinstance(manifest, dict)
                        or manifest.get("sourceContentId") != 89
                        or manifest.get("animeTitle") != "JJK"
                        or manifest.get("season") != 2
                        or manifest.get("episode") != 4
                        or not isinstance(manifest.get("files"), list)):
                    raise ValueError("Existing Episode04 manifest has unknown provenance")
                for record in manifest["files"]:
                    if not isinstance(record, dict) or record.get("fileName") is None:
                        raise ValueError("Unrecognized Episode04 archived manifest entry")
                    filename = record["fileName"]
                    if filename not in {q.name for q in dest.iterdir()}:
                        raise ValueError("Existing manifest lists missing Highlight release")
                    if record.get("sha256") != _sha(dest / filename):
                        raise ValueError("Existing manifest's file hash mismatch")
                continue
            m = _E04_FILENAME.fullmatch(p.name)
            if not m:
                raise ValueError("Refusing to delete unrelated file from Episode04 Highlights")
            original = video_root / p.name
            if original.is_symlink() or not original.is_file() or _sha(p) != _sha(original):
                raise ValueError("Duplicate release not identical to immutable source copy")
            old_names.add(p.name)

    highlights_root.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(manifest_content).hexdigest()
    backup = highlights_root / (".e04-highlight-backup-" + digest[:16])
    if backup.exists() or backup.is_symlink():
        raise ValueError("Prior Episode04 highlight reconciliation backup exists")
    if any(p.name.startswith(".e04-highlight-stage-") for p in highlights_root.iterdir()):
        raise ValueError("Prior Episode04 highlight reconciliation stage exists")

    stage = Path(tempfile.mkdtemp(prefix=".e04-highlight-stage-", dir=highlights_root))
    old_moved = False
    stage_swapped = False
    try:
        for num, name, sha, source, size in verified:
            target = stage / name
            shutil.copyfile(source, target)
            if target.stat().st_size != size or _sha(target) != sha:
                raise ValueError(f"Staged Highlight {num} failed SHA256 verification")
        (stage / _MANIFEST).write_bytes(manifest_content)
        if ({p.name for p in stage.iterdir()}
                != selected_names | {_MANIFEST}):
            raise ValueError("Staged release has missing or unexpected filenames")
        if _sha(stage / _MANIFEST) != digest:
            raise ValueError("Staged release manifest hash mismatch")

        if dest.exists():
            dest.rename(backup)
            old_moved = True
        stage.rename(dest)
        stage_swapped = True
        if {p.name for p in dest.iterdir()} != selected_names | {_MANIFEST}:
            raise ValueError("Final Episode04 collection has duplicates or missing files")
        if _sha(dest / _MANIFEST) != digest:
            raise ValueError("Final archive manifest hash mismatch")
        for _, name, sha, source, size in verified:
            if (not (dest / name).is_file()
                    or (dest / name).stat().st_size != size
                    or _sha(dest / name) != sha or _sha(source) != sha):
                raise ValueError("Selected Highlight release SHA readback mismatch")
        # Remove only previous Episode04 release directory after positive readback,
        # never the immutable source originals under generated/videos.
        if old_moved:
            shutil.rmtree(backup)
            old_moved = False
        return {
            "status": "ARCHIVED_VERIFIED_EPISODE_HIGHLIGHTS",
            "collectionDirectory": relative_collection,
            "manifestPath": relative_collection + "/" + _MANIFEST,
            "manifestSha256": digest,
            "totalHighlights": 4,
            "files": [
                {"highlightNumber": num,
                 "collectionPath": relative_collection + "/" + name,
                 "sha256": sha, "sizeBytes": size, "reusedExisting": name in old_names}
                for num, name, sha, _, size in verified
            ],
            "supersededReleaseCopiesRemoved": sorted(old_names - selected_names),
            "oldCollectionReconciled": bool(old_names),
            "onlyFourReleaseMp4s": True,
            "originalsPreserved": True,
            "reencoded": False,
            "youtubeUploaded": False,
            "copiesInGeneratedFinal": False,
        }
    except Exception:
        if old_moved and backup.exists():
            if stage_swapped and dest.exists():
                quarantine = highlights_root / (".e04-highlight-rollback-" + digest[:16])
                if quarantine.exists():
                    raise ValueError("Previous failed reconciliation rollback exists")
                dest.rename(quarantine)
                backup.rename(dest)
                shutil.rmtree(quarantine)
            elif not dest.exists():
                backup.rename(dest)
        elif stage_swapped and dest.exists() and not old_moved:
            # There was no previous release; remove only this just-created
            # verified stage on a failed final postcondition.
            shutil.rmtree(dest)
        raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
