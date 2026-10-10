"""Explicit post-QA export into generated/final; renders stay in generated/videos.

This local file operation does NOT upload, schedule or publish anything.
Agent-approved QA scores are supplied only after the independent editorial gate.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field


class PromoteFinalShortRequest(BaseModel):
    sourceContentId: int = Field(gt=0)
    candidateIndex: int = Field(ge=0)
    mediaJobId: int = Field(gt=0)
    sourceFileName: str = Field(min_length=1, max_length=255)
    expectedSha256: str = Field(pattern=r"^[0-9a-fA-F]{64}$")
    qaStatus: Literal["PASS"]
    overallScore: float = Field(ge=8.5, le=10, allow_inf_nan=False)
    hookScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    pacingScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    criticalDefects: bool = False
    qaEvidencePath: str = Field(min_length=1, max_length=500)
    # Required if replacing a different previously exported final revision.
    expectedExistingSha256: str | None = Field(
        default=None, pattern=r"^[0-9a-fA-F]{64}$"
    )


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for piece in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(piece)
    return digest.hexdigest()


def promote_final_short(
    request: PromoteFinalShortRequest,
    video_root: Path,
    final_root: Path,
) -> dict:
    """Copy one independently QA-approved immutable revision, never auto-promote a render."""
    if request.criticalDefects:
        raise HTTPException(400, "Critical defects prohibit final promotion")
    if not re.fullmatch(r"docs/[a-zA-Z0-9_./-]+\.md", request.qaEvidencePath):
        raise HTTPException(400, "qaEvidencePath must point to a repository QA .md ledger")
    if ".." in request.qaEvidencePath:
        raise HTTPException(400, "qaEvidencePath cannot contain traversal")
    filename = request.sourceFileName
    prefix = f"content-{request.sourceContentId}-moment-hook-candidate-{request.candidateIndex}-"
    if (
        not filename.startswith(prefix)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.mp4", filename)
        or ".." in filename
        or "/" in filename
        or "\\" in filename
    ):
        raise HTTPException(400, "sourceFileName must be a flat matching candidate render MP4")

    video_root = video_root.resolve()
    source = video_root / filename
    if source.is_symlink() or not source.is_file():
        raise HTTPException(404, "Exact source render not found")
    expected = request.expectedSha256.lower()
    actual = _sha(source)
    if actual != expected:
        raise HTTPException(409, "Source render SHA-256 differs from approved QA revision")

    # A stable per-candidate filename means an older approved revision cannot
    # masquerade as the current upload-ready artifact after a later replacement.
    final_root = Path(final_root)
    if final_root.is_symlink():
        raise HTTPException(400, "Final folder cannot be a symbolic link")
    final_root.mkdir(parents=True, exist_ok=True)
    final_root = final_root.resolve()
    output_name = f"content-{request.sourceContentId}-moment-hook-candidate-{request.candidateIndex}-final.mp4"
    target = final_root / output_name
    manifest = final_root / f"{output_name}.json"
    if target.is_symlink() or manifest.is_symlink():
        raise HTTPException(400, "Final artifact cannot be a symbolic link")

    previous_sha = _sha(target) if target.exists() else None
    if previous_sha is not None and previous_sha != expected:
        if request.expectedExistingSha256 is None or request.expectedExistingSha256.lower() != previous_sha:
            raise HTTPException(
                409, "A different final master exists; explicit existing SHA is required to supersede"
            )
    # The write is idempotent and never removes/changes the source render.
    status = "ALREADY_PRESENT" if previous_sha == expected else "PROMOTED"
    if previous_sha != expected:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", dir=final_root, prefix=".final-export-", suffix=".mp4.tmp",
                delete=False
            ) as destination:
                temporary = Path(destination.name)
                with source.open("rb") as origin:
                    shutil.copyfileobj(origin, destination, length=1024 * 1024)
                destination.flush()
                os.fsync(destination.fileno())
            if _sha(temporary) != expected:
                raise HTTPException(409, "Exported bytes failed final SHA-256 verification")
            os.replace(temporary, target)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    # Track the accepted revision, scores and original QA evidence alongside
    # the publish-ready copy. No unverified copyright or platform approval implied.
    data = {
        "filePath": f"generated/final/{output_name}",
        "sourceFilePath": f"generated/videos/{filename}",
        "sha256": expected,
        "sizeBytes": target.stat().st_size,
        "sourceContentId": request.sourceContentId,
        "candidateIndex": request.candidateIndex,
        "mediaJobId": request.mediaJobId,
        "qaStatus": request.qaStatus,
        "qaScores": {
            "overall": request.overallScore,
            "hook": request.hookScore,
            "pacing": request.pacingScore,
        },
        "qaEvidencePath": request.qaEvidencePath,
        "previousFinalSha256": previous_sha if previous_sha != expected else None,
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "youtubeUploadPerformed": False,
    }
    handle = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=final_root, prefix=".final-manifest-",
            suffix=".json.tmp", delete=False
        ) as temporary_manifest:
            handle = Path(temporary_manifest.name)
            json.dump(data, temporary_manifest, indent=2, ensure_ascii=False)
            temporary_manifest.write("\n")
        os.replace(handle, manifest)
    finally:
        if handle is not None:
            handle.unlink(missing_ok=True)
    return {"status": status, **data, "manifestPath": f"generated/final/{manifest.name}"}
