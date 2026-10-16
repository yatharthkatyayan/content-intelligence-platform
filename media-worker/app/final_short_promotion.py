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


# A direct GitHub-reviewed media-worker render is NOT a persisted media queue job.
# Keep its lineage explicit rather than manufacturing an unrelated mediaJobId.
SOURCE119_RYU_V5_NAME = (
    "source119-ryu-fight-enhanced-graded-clean-reaction-"
    "true-square-final-review-v5.mp4"
)
SOURCE119_RYU_V5_SHA256 = (
    "d0629b491922472b61aab5da8b0d13e1a74ec1f43daeba1bce8e9b9ad593623b"
)
SOURCE119_RYU_V5_ISSUE = 3962
SOURCE119_RYU_V5_RENDER_REQUEST = (
    "docs/short-production-runs/"
    "2026-10-14-source119-ryu-battle-restored-native-square-graded-v5.json"
)
SOURCE119_RYU_V5_QA = (
    "docs/short-production-runs/"
    "2026-10-15-source119-ryu-v5-P06-final-qa.md"
)
SOURCE119_RYU_V5_FINAL = "source119-ryu-commentary-true-square-final-v5.mp4"


class PromoteSource119DirectReviewRequest(BaseModel):
    """Release reviewed direct creative render; NEVER attach a false DB job."""

    sourceContentId: Literal[119]
    candidateIndex: Literal[0]
    renderControlIssueNumber: Literal[3962]
    renderRepoFile: Literal[
        "docs/short-production-runs/2026-10-14-source119-ryu-battle-restored-native-square-graded-v5.json"
    ]
    sourceFileName: Literal[
        "source119-ryu-fight-enhanced-graded-clean-reaction-true-square-final-review-v5.mp4"
    ]
    expectedSha256: Literal[
        "d0629b491922472b61aab5da8b0d13e1a74ec1f43daeba1bce8e9b9ad593623b"
    ]
    qaEvidencePath: Literal[
        "docs/short-production-runs/2026-10-15-source119-ryu-v5-P06-final-qa.md"
    ]
    qaStatus: Literal["PASS"]
    overallScore: float = Field(ge=8.5, le=10, allow_inf_nan=False)
    hookScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    pacingScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    criticalDefects: Literal[False]
    expectedExistingSha256: str | None = Field(
        default=None, pattern=r"^[0-9a-fA-F]{64}$"
    )


def promote_reviewed_source119_direct_render(
    request: PromoteSource119DirectReviewRequest,
    video_root: Path,
    final_root: Path,
) -> dict:
    """Atomic reviewed v5 copy with truthful GitHub-render control lineage."""
    source = video_root.resolve() / SOURCE119_RYU_V5_NAME
    if source.is_symlink() or not source.is_file():
        raise HTTPException(404, "Exact source119 reviewed v5 MP4 not found")
    source_sha = _sha(source)
    if source_sha != SOURCE119_RYU_V5_SHA256:
        raise HTTPException(
            409, "Source119 v5 full-content SHA does not match reviewed source"
        )

    # A P06 signoff comes from caller and the committed QA report; never turn
    # the mere existence of an MP4 or successful rendering into a QA PASS.
    final_root = Path(final_root)
    if final_root.is_symlink():
        raise HTTPException(400, "Final folder may not be a symlink")
    final_root.mkdir(parents=True, exist_ok=True)
    final_root = final_root.resolve()
    target = final_root / SOURCE119_RYU_V5_FINAL
    manifest = final_root / f"{SOURCE119_RYU_V5_FINAL}.json"
    if target.is_symlink() or manifest.is_symlink():
        raise HTTPException(400, "Final artifact may not be symlinked")
    existing = _sha(target) if target.exists() else None
    if existing and existing != source_sha and (
        request.expectedExistingSha256 is None
        or request.expectedExistingSha256.lower() != existing
    ):
        raise HTTPException(409, "Different final exists; exact overwrite SHA required")
    status = "ALREADY_PRESENT" if existing == source_sha else "PROMOTED"
    if status == "PROMOTED":
        pending = None
        try:
            with tempfile.NamedTemporaryFile(
                "wb", dir=final_root, prefix=".source119-final-",
                suffix=".tmp", delete=False
            ) as out:
                pending = Path(out.name)
                with source.open("rb") as inp:
                    shutil.copyfileobj(inp, out, length=1024 * 1024)
                out.flush()
                os.fsync(out.fileno())
            if _sha(pending) != source_sha:
                raise HTTPException(409, "Copied direct-render final SHA mismatch")
            os.replace(pending, target)
        finally:
            if pending:
                pending.unlink(missing_ok=True)
    qa_scores = {
        "overall": request.overallScore,
        "hook": request.hookScore,
        "pacing": request.pacingScore,
    }
    record = {
        "filePath": "generated/final/" + SOURCE119_RYU_V5_FINAL,
        "sourceFilePath": "generated/videos/" + SOURCE119_RYU_V5_NAME,
        "sha256": source_sha,
        "sizeBytes": target.stat().st_size,
        "sourceContentId": 119,
        "candidateIndex": 0,
        "renderProvenanceType": "GITHUB_CONTROL_REPO_CREATIVE_RENDER",
        "renderControlIssueNumber": SOURCE119_RYU_V5_ISSUE,
        "renderRepoFile": SOURCE119_RYU_V5_RENDER_REQUEST,
        "mediaJobId": None,
        "qaStatus": "PASS",
        "qaScores": qa_scores,
        "qaEvidencePath": SOURCE119_RYU_V5_QA,
        "previousFinalSha256": existing if existing != source_sha else None,
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "youtubeUploadPerformed": False,
        "rightsApprovalGuaranteed": False,
    }
    pending = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf8", dir=final_root,
            prefix=".source119-manifest-", suffix=".tmp", delete=False
        ) as out:
            pending = Path(out.name)
            json.dump(record, out, indent=2, ensure_ascii=False)
            out.write("\n")
        os.replace(pending, manifest)
    finally:
        if pending:
            pending.unlink(missing_ok=True)
    return {"status":status, **record,
            "manifestPath": "generated/final/" + manifest.name}


# v5.7 is another DIRECT GitHub-control creative render, not a database media job.
# Keep the older, SHA-pinned v5 export contract above fully intact.
SOURCE119_RYU_V57_NAME = (
    "source119-ryu-actor-first-vibrant-cinema-publish-review-v5-7.mp4"
)
SOURCE119_RYU_V57_FINAL = (
    "source119-ryu-actor-first-vibrant-cinema-final-v5-7.mp4"
)
SOURCE119_RYU_V57_ISSUE = 4238
SOURCE119_RYU_V57_RENDER_REQUEST = (
    "docs/short-production-runs/"
    "2026-10-15-source119-ryu-v57-actor-first-publish-candidate.json"
)
SOURCE119_RYU_V57_QA = (
    "docs/short-production-runs/"
    "2026-10-15-source119-ryu-v57-publish-qa-run.md"
)


class PromoteSource119V57DirectReviewRequest(BaseModel):
    """V5.7-specific receipt and QA gate, no invented persisted media job."""

    sourceContentId: Literal[119]
    candidateIndex: Literal[0]
    renderControlIssueNumber: Literal[4238]
    renderRepoFile: Literal[
        "docs/short-production-runs/2026-10-15-source119-ryu-v57-actor-first-publish-candidate.json"
    ]
    sourceFileName: Literal[
        "source119-ryu-actor-first-vibrant-cinema-publish-review-v5-7.mp4"
    ]
    expectedSha256: str = Field(pattern=r"^[0-9a-fA-F]{64}$")
    qaEvidencePath: Literal[
        "docs/short-production-runs/2026-10-15-source119-ryu-v57-publish-qa-run.md"
    ]
    qaStatus: Literal["PASS"]
    overallScore: float = Field(ge=8.5, le=10, allow_inf_nan=False)
    hookScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    pacingScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    criticalDefects: Literal[False]
    expectedExistingSha256: str | None = Field(
        default=None, pattern=r"^[0-9a-fA-F]{64}$"
    )


def promote_reviewed_source119_v57_direct_render(
    request: PromoteSource119V57DirectReviewRequest,
    video_root: Path,
    final_root: Path,
) -> dict:
    """Atomically promote ONLY the hash-matched, QA-approved v5.7 render."""
    root = Path(video_root).resolve()
    source = root / SOURCE119_RYU_V57_NAME
    if source.is_symlink() or not source.is_file():
        raise HTTPException(404, "Exact reviewed source119 v5.7 MP4 not found")
    source_sha = _sha(source)
    if source_sha.lower() != request.expectedSha256.lower():
        raise HTTPException(409, "Source119 v5.7 full-file SHA does not match QA")

    final_root = Path(final_root)
    if final_root.is_symlink():
        raise HTTPException(400, "Final folder may not be a symlink")
    final_root.mkdir(parents=True, exist_ok=True)
    final_root = final_root.resolve()
    target = final_root / SOURCE119_RYU_V57_FINAL
    manifest = final_root / f"{SOURCE119_RYU_V57_FINAL}.json"
    if target.is_symlink() or manifest.is_symlink():
        raise HTTPException(400, "Final artifact may not be symlinked")
    existing_sha = _sha(target) if target.exists() else None
    if existing_sha and existing_sha != source_sha:
        if (
            request.expectedExistingSha256 is None
            or request.expectedExistingSha256.lower() != existing_sha
        ):
            raise HTTPException(409, "Different final exists; exact overwrite SHA required")

    status = "ALREADY_PRESENT" if existing_sha == source_sha else "PROMOTED"
    if status == "PROMOTED":
        pending = None
        try:
            with tempfile.NamedTemporaryFile(
                "wb", dir=final_root, prefix=".source119-v57-final-",
                suffix=".tmp", delete=False
            ) as out:
                pending = Path(out.name)
                with source.open("rb") as inp:
                    shutil.copyfileobj(inp, out, length=1024 * 1024)
                out.flush()
                os.fsync(out.fileno())
            if _sha(pending) != source_sha:
                raise HTTPException(409, "Copied v5.7 final full-file SHA mismatch")
            os.replace(pending, target)
        finally:
            if pending is not None:
                pending.unlink(missing_ok=True)

    record = {
        "filePath": "generated/final/" + SOURCE119_RYU_V57_FINAL,
        "sourceFilePath": "generated/videos/" + SOURCE119_RYU_V57_NAME,
        "sha256": source_sha,
        "sizeBytes": target.stat().st_size,
        "sourceContentId": 119,
        "candidateIndex": 0,
        "renderProvenanceType": "GITHUB_CONTROL_REPO_CREATIVE_RENDER",
        "renderControlIssueNumber": SOURCE119_RYU_V57_ISSUE,
        "renderRepoFile": SOURCE119_RYU_V57_RENDER_REQUEST,
        "mediaJobId": None,
        "qaStatus": "PASS",
        "qaScores": {
            "overall": request.overallScore,
            "hook": request.hookScore,
            "pacing": request.pacingScore,
        },
        "qaEvidencePath": SOURCE119_RYU_V57_QA,
        "previousFinalSha256": existing_sha if existing_sha != source_sha else None,
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "youtubeUploadPerformed": False,
        "rightsApprovalGuaranteed": False,
    }
    pending = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf8", dir=final_root,
            prefix=".source119-v57-manifest-", suffix=".tmp", delete=False
        ) as out:
            pending = Path(out.name)
            json.dump(record, out, indent=2, ensure_ascii=False)
            out.write("\n")
        os.replace(pending, manifest)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return {
        "status": status,
        **record,
        "manifestPath": "generated/final/" + manifest.name,
    }

# Uro production v1 is another DIRECT GitHub-control creative render, not a database media job.
# Keep the older, SHA-pinned v5 export contract above fully intact.
SOURCE119_URO_V1_NAME = (
    "source119-uro-sky-and-grudge-production-v1.mp4"
)
SOURCE119_URO_V1_FINAL = (
    "source119-uro-sky-and-grudge-final-v1.mp4"
)
SOURCE119_URO_V1_ISSUE = 4288
SOURCE119_URO_V1_RENDER_REQUEST = (
    "docs/short-production-runs/"
    "2026-10-16-source119-uro-sky-grudge-production-v1.json"
)
SOURCE119_URO_V1_QA = (
    "docs/short-production-runs/"
    "2026-10-16-source119-uro-final-p06-qa-v1.md"
)


class PromoteSource119UroV1DirectReviewRequest(BaseModel):
    """Uro V1-specific receipt and QA gate, no invented persisted media job."""

    sourceContentId: Literal[119]
    candidateIndex: Literal[2]
    renderControlIssueNumber: Literal[4288]
    renderRepoFile: Literal[
        "docs/short-production-runs/2026-10-16-source119-uro-sky-grudge-production-v1.json"
    ]
    sourceFileName: Literal[
        "source119-uro-sky-and-grudge-production-v1.mp4"
    ]
    expectedSha256: str = Field(pattern=r"^[0-9a-fA-F]{64}$")
    qaEvidencePath: Literal[
        "docs/short-production-runs/2026-10-16-source119-uro-final-p06-qa-v1.md"
    ]
    qaStatus: Literal["PASS"]
    overallScore: float = Field(ge=8.5, le=10, allow_inf_nan=False)
    hookScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    pacingScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    criticalDefects: Literal[False]
    expectedExistingSha256: str | None = Field(
        default=None, pattern=r"^[0-9a-fA-F]{64}$"
    )


def promote_reviewed_source119_uro_v1_direct_render(
    request: PromoteSource119UroV1DirectReviewRequest,
    video_root: Path,
    final_root: Path,
) -> dict:
    """Atomically promote ONLY the hash-matched, QA-approved Uro production v1 render."""
    root = Path(video_root).resolve()
    source = root / SOURCE119_URO_V1_NAME
    if source.is_symlink() or not source.is_file():
        raise HTTPException(404, "Exact reviewed source119 Uro production v1 MP4 not found")
    source_sha = _sha(source)
    if source_sha.lower() != request.expectedSha256.lower():
        raise HTTPException(409, "Source119 Uro production v1 full-file SHA does not match QA")

    final_root = Path(final_root)
    if final_root.is_symlink():
        raise HTTPException(400, "Final folder may not be a symlink")
    final_root.mkdir(parents=True, exist_ok=True)
    final_root = final_root.resolve()
    target = final_root / SOURCE119_URO_V1_FINAL
    manifest = final_root / f"{SOURCE119_URO_V1_FINAL}.json"
    if target.is_symlink() or manifest.is_symlink():
        raise HTTPException(400, "Final artifact may not be symlinked")
    existing_sha = _sha(target) if target.exists() else None
    if existing_sha and existing_sha != source_sha:
        if (
            request.expectedExistingSha256 is None
            or request.expectedExistingSha256.lower() != existing_sha
        ):
            raise HTTPException(409, "Different final exists; exact overwrite SHA required")

    status = "ALREADY_PRESENT" if existing_sha == source_sha else "PROMOTED"
    if status == "PROMOTED":
        pending = None
        try:
            with tempfile.NamedTemporaryFile(
                "wb", dir=final_root, prefix=".source119-uro-v1-final-",
                suffix=".tmp", delete=False
            ) as out:
                pending = Path(out.name)
                with source.open("rb") as inp:
                    shutil.copyfileobj(inp, out, length=1024 * 1024)
                out.flush()
                os.fsync(out.fileno())
            if _sha(pending) != source_sha:
                raise HTTPException(409, "Copied Uro production v1 final full-file SHA mismatch")
            os.replace(pending, target)
        finally:
            if pending is not None:
                pending.unlink(missing_ok=True)

    record = {
        "filePath": "generated/final/" + SOURCE119_URO_V1_FINAL,
        "sourceFilePath": "generated/videos/" + SOURCE119_URO_V1_NAME,
        "sha256": source_sha,
        "sizeBytes": target.stat().st_size,
        "sourceContentId": 119,
        "candidateIndex": 2,
        "renderProvenanceType": "GITHUB_CONTROL_REPO_CREATIVE_RENDER",
        "renderControlIssueNumber": SOURCE119_URO_V1_ISSUE,
        "renderRepoFile": SOURCE119_URO_V1_RENDER_REQUEST,
        "mediaJobId": None,
        "qaStatus": "PASS",
        "qaScores": {
            "overall": request.overallScore,
            "hook": request.hookScore,
            "pacing": request.pacingScore,
        },
        "qaEvidencePath": SOURCE119_URO_V1_QA,
        "previousFinalSha256": existing_sha if existing_sha != source_sha else None,
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "youtubeUploadPerformed": False,
        "rightsApprovalGuaranteed": False,
    }
    pending = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf8", dir=final_root,
            prefix=".source119-uro-v1-manifest-", suffix=".tmp", delete=False
        ) as out:
            pending = Path(out.name)
            json.dump(record, out, indent=2, ensure_ascii=False)
            out.write("\n")
        os.replace(pending, manifest)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return {
        "status": status,
        **record,
        "manifestPath": "generated/final/" + manifest.name,
    }

# Uro production v3 is another DIRECT GitHub-control creative render, not a database media job.
# Keep the older, SHA-pinned v5 export contract above fully intact.
SOURCE119_URO_V3_NAME = (
    "source119-uro-ancient-grudge-cinematic-production-v3.mp4"
)
SOURCE119_URO_V3_FINAL = (
    "source119-uro-ancient-grudge-cinematic-final-v3.mp4"
)
SOURCE119_URO_V3_ISSUE = 4316
SOURCE119_URO_V3_RENDER_REQUEST = (
    "docs/short-production-runs/"
    "2026-10-16-source119-uro-ancient-grudge-production-v3.json"
)
SOURCE119_URO_V3_QA = (
    "docs/short-production-runs/"
    "2026-10-16-source119-uro-v3-production-final-qa.md"
)


class PromoteSource119UroV3DirectReviewRequest(BaseModel):
    """Uro V3-specific receipt and QA gate, no invented persisted media job."""

    sourceContentId: Literal[119]
    candidateIndex: Literal[2]
    renderControlIssueNumber: Literal[4316]
    renderRepoFile: Literal[
        "docs/short-production-runs/2026-10-16-source119-uro-ancient-grudge-production-v3.json"
    ]
    sourceFileName: Literal[
        "source119-uro-ancient-grudge-cinematic-production-v3.mp4"
    ]
    expectedSha256: str = Field(pattern=r"^[0-9a-fA-F]{64}$")
    qaEvidencePath: Literal[
        "docs/short-production-runs/2026-10-16-source119-uro-v3-production-final-qa.md"
    ]
    qaStatus: Literal["PASS"]
    overallScore: float = Field(ge=8.5, le=10, allow_inf_nan=False)
    hookScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    pacingScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    criticalDefects: Literal[False]
    expectedExistingSha256: str | None = Field(
        default=None, pattern=r"^[0-9a-fA-F]{64}$"
    )


def promote_reviewed_source119_uro_v3_direct_render(
    request: PromoteSource119UroV3DirectReviewRequest,
    video_root: Path,
    final_root: Path,
) -> dict:
    """Atomically promote ONLY the hash-matched, QA-approved Uro production v3 render."""
    root = Path(video_root).resolve()
    source = root / SOURCE119_URO_V3_NAME
    if source.is_symlink() or not source.is_file():
        raise HTTPException(404, "Exact reviewed source119 Uro production v3 MP4 not found")
    source_sha = _sha(source)
    if source_sha.lower() != request.expectedSha256.lower():
        raise HTTPException(409, "Source119 Uro production v3 full-file SHA does not match QA")

    final_root = Path(final_root)
    if final_root.is_symlink():
        raise HTTPException(400, "Final folder may not be a symlink")
    final_root.mkdir(parents=True, exist_ok=True)
    final_root = final_root.resolve()
    target = final_root / SOURCE119_URO_V3_FINAL
    manifest = final_root / f"{SOURCE119_URO_V3_FINAL}.json"
    if target.is_symlink() or manifest.is_symlink():
        raise HTTPException(400, "Final artifact may not be symlinked")
    existing_sha = _sha(target) if target.exists() else None
    if existing_sha and existing_sha != source_sha:
        if (
            request.expectedExistingSha256 is None
            or request.expectedExistingSha256.lower() != existing_sha
        ):
            raise HTTPException(409, "Different final exists; exact overwrite SHA required")

    status = "ALREADY_PRESENT" if existing_sha == source_sha else "PROMOTED"
    if status == "PROMOTED":
        pending = None
        try:
            with tempfile.NamedTemporaryFile(
                "wb", dir=final_root, prefix=".source119-uro-v3-final-",
                suffix=".tmp", delete=False
            ) as out:
                pending = Path(out.name)
                with source.open("rb") as inp:
                    shutil.copyfileobj(inp, out, length=1024 * 1024)
                out.flush()
                os.fsync(out.fileno())
            if _sha(pending) != source_sha:
                raise HTTPException(409, "Copied Uro production v3 final full-file SHA mismatch")
            os.replace(pending, target)
        finally:
            if pending is not None:
                pending.unlink(missing_ok=True)

    record = {
        "filePath": "generated/final/" + SOURCE119_URO_V3_FINAL,
        "sourceFilePath": "generated/videos/" + SOURCE119_URO_V3_NAME,
        "sha256": source_sha,
        "sizeBytes": target.stat().st_size,
        "sourceContentId": 119,
        "candidateIndex": 2,
        "renderProvenanceType": "GITHUB_CONTROL_REPO_CREATIVE_RENDER",
        "renderControlIssueNumber": SOURCE119_URO_V3_ISSUE,
        "renderRepoFile": SOURCE119_URO_V3_RENDER_REQUEST,
        "mediaJobId": None,
        "qaStatus": "PASS",
        "qaScores": {
            "overall": request.overallScore,
            "hook": request.hookScore,
            "pacing": request.pacingScore,
        },
        "qaEvidencePath": SOURCE119_URO_V3_QA,
        "previousFinalSha256": existing_sha if existing_sha != source_sha else None,
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "youtubeUploadPerformed": False,
        "rightsApprovalGuaranteed": False,
    }
    pending = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf8", dir=final_root,
            prefix=".source119-uro-v3-manifest-", suffix=".tmp", delete=False
        ) as out:
            pending = Path(out.name)
            json.dump(record, out, indent=2, ensure_ascii=False)
            out.write("\n")
        os.replace(pending, manifest)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return {
        "status": status,
        **record,
        "manifestPath": "generated/final/" + manifest.name,
    }


# Uro production v4 is another DIRECT GitHub-control creative render, not a database media job.
# Keep the older, SHA-pinned v5 export contract above fully intact.
SOURCE119_URO_V4_NAME = (
    "source119-uro-fujiwara-grudge-cinematic-final-candidate-v4.mp4"
)
SOURCE119_URO_V4_FINAL = (
    "source119-uro-fujiwara-grudge-cinematic-final-v4.mp4"
)
SOURCE119_URO_V4_ISSUE = 4340
SOURCE119_URO_V4_RENDER_REQUEST = (
    "docs/short-production-runs/"
    "2026-10-16-source119-uro-fujiwara-grudge-one-final-revision-v4.json"
)
SOURCE119_URO_V4_QA = (
    "docs/short-production-runs/"
    "2026-10-16-source119-uro-v4-one-revision-preflight-and-final-qa.md"
)


class PromoteSource119UroV4DirectReviewRequest(BaseModel):
    """Uro V4-specific receipt and QA gate, no invented persisted media job."""

    sourceContentId: Literal[119]
    candidateIndex: Literal[2]
    renderControlIssueNumber: Literal[4316]
    renderRepoFile: Literal[
        "docs/short-production-runs/2026-10-16-source119-uro-fujiwara-grudge-one-final-revision-v4.json"
    ]
    sourceFileName: Literal[
        "source119-uro-fujiwara-grudge-cinematic-final-candidate-v4.mp4"
    ]
    expectedSha256: str = Field(pattern=r"^[0-9a-fA-F]{64}$")
    qaEvidencePath: Literal[
        "docs/short-production-runs/2026-10-16-source119-uro-v4-one-revision-preflight-and-final-qa.md"
    ]
    qaStatus: Literal["PASS"]
    overallScore: float = Field(ge=8.5, le=10, allow_inf_nan=False)
    hookScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    pacingScore: float = Field(ge=8, le=10, allow_inf_nan=False)
    criticalDefects: Literal[False]
    expectedExistingSha256: str | None = Field(
        default=None, pattern=r"^[0-9a-fA-F]{64}$"
    )


def promote_reviewed_source119_uro_v4_direct_render(
    request: PromoteSource119UroV4DirectReviewRequest,
    video_root: Path,
    final_root: Path,
) -> dict:
    """Atomically promote ONLY the hash-matched, QA-approved Uro production v4 render."""
    root = Path(video_root).resolve()
    source = root / SOURCE119_URO_V4_NAME
    if source.is_symlink() or not source.is_file():
        raise HTTPException(404, "Exact reviewed source119 Uro production v4 MP4 not found")
    source_sha = _sha(source)
    if source_sha.lower() != request.expectedSha256.lower():
        raise HTTPException(409, "Source119 Uro production v4 full-file SHA does not match QA")

    final_root = Path(final_root)
    if final_root.is_symlink():
        raise HTTPException(400, "Final folder may not be a symlink")
    final_root.mkdir(parents=True, exist_ok=True)
    final_root = final_root.resolve()
    target = final_root / SOURCE119_URO_V4_FINAL
    manifest = final_root / f"{SOURCE119_URO_V4_FINAL}.json"
    if target.is_symlink() or manifest.is_symlink():
        raise HTTPException(400, "Final artifact may not be symlinked")
    existing_sha = _sha(target) if target.exists() else None
    if existing_sha and existing_sha != source_sha:
        if (
            request.expectedExistingSha256 is None
            or request.expectedExistingSha256.lower() != existing_sha
        ):
            raise HTTPException(409, "Different final exists; exact overwrite SHA required")

    status = "ALREADY_PRESENT" if existing_sha == source_sha else "PROMOTED"
    if status == "PROMOTED":
        pending = None
        try:
            with tempfile.NamedTemporaryFile(
                "wb", dir=final_root, prefix=".source119-uro-v4-final-",
                suffix=".tmp", delete=False
            ) as out:
                pending = Path(out.name)
                with source.open("rb") as inp:
                    shutil.copyfileobj(inp, out, length=1024 * 1024)
                out.flush()
                os.fsync(out.fileno())
            if _sha(pending) != source_sha:
                raise HTTPException(409, "Copied Uro production v4 final full-file SHA mismatch")
            os.replace(pending, target)
        finally:
            if pending is not None:
                pending.unlink(missing_ok=True)

    record = {
        "filePath": "generated/final/" + SOURCE119_URO_V4_FINAL,
        "sourceFilePath": "generated/videos/" + SOURCE119_URO_V4_NAME,
        "sha256": source_sha,
        "sizeBytes": target.stat().st_size,
        "sourceContentId": 119,
        "candidateIndex": 2,
        "renderProvenanceType": "GITHUB_CONTROL_REPO_CREATIVE_RENDER",
        "renderControlIssueNumber": SOURCE119_URO_V4_ISSUE,
        "renderRepoFile": SOURCE119_URO_V4_RENDER_REQUEST,
        "mediaJobId": None,
        "qaStatus": "PASS",
        "qaScores": {
            "overall": request.overallScore,
            "hook": request.hookScore,
            "pacing": request.pacingScore,
        },
        "qaEvidencePath": SOURCE119_URO_V4_QA,
        "previousFinalSha256": existing_sha if existing_sha != source_sha else None,
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "youtubeUploadPerformed": False,
        "rightsApprovalGuaranteed": False,
    }
    pending = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf8", dir=final_root,
            prefix=".source119-uro-v4-manifest-", suffix=".tmp", delete=False
        ) as out:
            pending = Path(out.name)
            json.dump(record, out, indent=2, ensure_ascii=False)
            out.write("\n")
        os.replace(pending, manifest)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return {
        "status": status,
        **record,
        "manifestPath": "generated/final/" + manifest.name,
    }
