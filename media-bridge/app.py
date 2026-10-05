from __future__ import annotations

import base64
import os
from typing import Literal

import httpx
from mcp.server import MCPServer
from mcp.types import AudioContent, CallToolResult, ImageContent, TextContent


MEDIA_WORKER_BASE_URL = os.getenv(
    "MEDIA_BRIDGE_MEDIA_WORKER_BASE_URL",
    "http://media-worker:8090",
).rstrip("/")
REQUEST_TIMEOUT_SECONDS = float(
    os.getenv("MEDIA_BRIDGE_REQUEST_TIMEOUT_SECONDS", "90")
)

ArtifactType = Literal["ANALYSIS_PROXY", "GENERATED_VIDEO"]
ALLOWED_ARTIFACT_TYPES = frozenset(
    item.strip()
    for item in os.getenv(
        "MEDIA_BRIDGE_ALLOWED_ARTIFACT_TYPES",
        "ANALYSIS_PROXY",
    ).split(",")
    if item.strip()
)

mcp = MCPServer(
    "Content Platform Media Bridge",
    instructions=(
        "Read-only Content Platform media access. "
        "Use exact approved artifact IDs returned by the platform. "
        "Never invent artifact IDs or paths. The bridge only permits configured "
        "artifact scopes and never accepts arbitrary filesystem paths. "
        "Audio review ranges must stay within the approved artifact duration."
    ),
)


def _post_json(path: str, payload: dict) -> dict:
    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            response = client.post(
                f"{MEDIA_WORKER_BASE_URL}{path}",
                json=payload,
            )
        response.raise_for_status()
        body = response.json()
        if not isinstance(body, dict):
            raise RuntimeError("Media worker returned a non-object response")
        return body
    except httpx.HTTPStatusError as exception:
        detail = exception.response.text[:1000]
        raise RuntimeError(
            f"Media worker rejected review request: "
            f"HTTP {exception.response.status_code}: {detail}"
        ) from exception
    except httpx.HTTPError as exception:
        raise RuntimeError(
            f"Media worker review request failed: {exception}"
        ) from exception


def _require_allowed_artifact_type(artifact_type: str) -> None:
    if artifact_type not in ALLOWED_ARTIFACT_TYPES:
        raise ValueError(
            f"artifact type {artifact_type!r} is not allowed by the media bridge"
        )


def _decode_base64(value: object, label: str) -> bytes:
    if not isinstance(value, str) or not value:
        raise RuntimeError(f"{label} is missing")
    try:
        return base64.b64decode(value, validate=True)
    except Exception as exception:
        raise RuntimeError(f"{label} is not valid base64") from exception


def _audio_result(body: dict) -> CallToolResult:
    audio = _decode_base64(body.get("base64Data"), "audio base64Data")
    mime = str(body.get("mimeType") or "")
    if mime != "audio/mpeg":
        raise RuntimeError(f"Unexpected audio MIME type: {mime or 'missing'}")

    artifact_id = str(body.get("artifactId") or "")
    fingerprint = str(body.get("artifactFingerprint") or "")
    start = float(body.get("startTimeSeconds"))
    end = float(body.get("endTimeSeconds"))

    return CallToolResult(
        content=[
            TextContent(
                type="text",
                text=(
                    f"Analysis-proxy audio {artifact_id} "
                    f"{start:.3f}s-{end:.3f}s "
                    f"fingerprint={fingerprint}"
                ),
            ),
            AudioContent(
                type="audio",
                data=base64.b64encode(audio).decode("ascii"),
                mime_type="audio/mpeg",
            ),
        ]
    )


@mcp.tool()
def get_analysis_proxy_audio(
    artifact_id: str,
    start_seconds: float,
    end_seconds: float,
) -> CallToolResult:
    """Return actual English-dub analysis-proxy audio for a bounded review range.

    Use this for direct ChatGPT caption verification. The exact artifact ID must
    come from the persisted platform verification context. The range must be
    positive and remain within the approved proxy duration. There is no
    application-enforced maximum clip duration. This tool is read-only and does
    not run Whisper or any other ASR model.
    """
    _require_allowed_artifact_type("ANALYSIS_PROXY")
    _require_allowed_artifact_type(artifact_type)
    artifact_id = artifact_id.strip()
    if not artifact_id:
        raise ValueError("artifact_id is required")
    if start_seconds < 0:
        raise ValueError("start_seconds must be >= 0")
    if end_seconds <= start_seconds:
        raise ValueError("end_seconds must be greater than start_seconds")
    body = _post_json(
        "/api/v1/media/review/audio",
        {
            "artifactType": "ANALYSIS_PROXY",
            "artifactId": artifact_id,
            "startTimeSeconds": round(start_seconds, 3),
            "endTimeSeconds": round(end_seconds, 3),
        },
    )
    return _audio_result(body)


@mcp.tool()
def get_review_frames(
    artifact_type: ArtifactType,
    artifact_id: str,
    start_seconds: float,
    end_seconds: float,
    max_samples: int = 8,
) -> CallToolResult:
    """Return actual review frames from an approved proxy or generated video.

    Use ANALYSIS_PROXY for episode/editorial context and GENERATED_VIDEO for
    rendered-Short QA. The media worker enforces approved local roots and exact
    artifact IDs; arbitrary filesystem paths are not accepted.
    """
    artifact_id = artifact_id.strip()
    if not artifact_id:
        raise ValueError("artifact_id is required")
    if start_seconds < 0:
        raise ValueError("start_seconds must be >= 0")
    if end_seconds <= start_seconds:
        raise ValueError("end_seconds must be greater than start_seconds")
    if max_samples < 1 or max_samples > 18:
        raise ValueError("max_samples must be between 1 and 18")

    body = _post_json(
        "/api/v1/media/review/frames",
        {
            "artifactType": artifact_type,
            "artifactId": artifact_id,
            "startTimeSeconds": round(start_seconds, 3),
            "endTimeSeconds": round(end_seconds, 3),
            "maxSamples": max_samples,
        },
    )

    fingerprint = str(body.get("artifactFingerprint") or "")
    samples = body.get("samples")
    if not isinstance(samples, list):
        raise RuntimeError("Media worker frame response is missing samples")

    content = [
        TextContent(
            type="text",
            text=(
                f"{artifact_type} frames {artifact_id} "
                f"{start_seconds:.3f}s-{end_seconds:.3f}s "
                f"fingerprint={fingerprint}; samples={len(samples)}"
            ),
        )
    ]

    for sample in samples:
        if not isinstance(sample, dict):
            raise RuntimeError("Invalid frame sample")
        mime = str(sample.get("mimeType") or "")
        if mime not in {"image/jpeg", "image/png", "image/webp"}:
            raise RuntimeError(f"Unexpected frame MIME type: {mime or 'missing'}")
        raw = _decode_base64(sample.get("base64Data"), "frame base64Data")
        content.append(
            ImageContent(
                type="image",
                data=base64.b64encode(raw).decode("ascii"),
                mime_type=mime,
            )
        )

    return CallToolResult(content=content)


@mcp.tool()
def get_review_metadata(
    artifact_type: ArtifactType,
    artifact_id: str,
) -> str:
    """Return metadata for an approved analysis proxy or generated video."""
    _require_allowed_artifact_type(artifact_type)
    artifact_id = artifact_id.strip()
    if not artifact_id:
        raise ValueError("artifact_id is required")

    body = _post_json(
        "/api/v1/media/review/metadata",
        {
            "artifactType": artifact_type,
            "artifactId": artifact_id,
        },
    )

    return (
        f"{body.get('artifactType')} {body.get('artifactId')} "
        f"fingerprint={body.get('artifactFingerprint')} "
        f"sizeBytes={body.get('sizeBytes')} "
        f"durationSeconds={body.get('durationSeconds')} "
        f"video={body.get('width')}x{body.get('height')} "
        f"frameRate={body.get('frameRate')} "
        f"audioPresent={body.get('audioPresent')}"
    )


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8092,
        json_response=True,
        stateless_http=True,
    )
