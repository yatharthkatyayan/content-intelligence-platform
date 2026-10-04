import hashlib
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Body, HTTPException
from pydantic import BaseModel

from .main import (
    complete_media_task,
    fail_media_task,
    media_task_progress,
    probe_local_episode,
    resolve_local_episode,
    run_command,
    select_english_audio_stream,
    start_media_task,
)
from .whisperx_transcriber import source_fingerprint


router = APIRouter()

ANALYSIS_PROXY_ROOT = Path(
    os.getenv("ANALYSIS_PROXY_ROOT", "/app/analysis-proxy")
).resolve()
ANALYSIS_PROXY_HEIGHT = int(
    os.getenv("ANALYSIS_PROXY_HEIGHT", "480")
)
ANALYSIS_PROXY_VIDEO_BITRATE = os.getenv(
    "ANALYSIS_PROXY_VIDEO_BITRATE", "650k"
).strip()
ANALYSIS_PROXY_MAXRATE = os.getenv(
    "ANALYSIS_PROXY_MAXRATE", "850k"
).strip()
ANALYSIS_PROXY_BUFSIZE = os.getenv(
    "ANALYSIS_PROXY_BUFSIZE", "1700k"
).strip()
ANALYSIS_PROXY_AUDIO_MODE = os.getenv(
    "ANALYSIS_PROXY_AUDIO_MODE", "copy"
).strip().lower()
ANALYSIS_PROXY_PRESET = os.getenv(
    "ANALYSIS_PROXY_PRESET", "veryfast"
).strip()
ANALYSIS_PROXY_VERSION = os.getenv(
    "ANALYSIS_PROXY_VERSION", "v2-audio-copy"
).strip()


class LocalEpisodeAnalysisProxyRequest(BaseModel):
    relativePath: str


class LocalEpisodeAnalysisProxyResponse(BaseModel):
    relativePath: str
    sourceFingerprint: str
    proxyConfigFingerprint: str
    proxyFileName: str
    proxyPath: str
    durationSeconds: float
    width: int
    height: int
    sizeBytes: int
    reusedExisting: bool


def _proxy_config_fingerprint() -> str:
    payload = "|".join(
        [
            ANALYSIS_PROXY_VERSION,
            str(ANALYSIS_PROXY_HEIGHT),
            ANALYSIS_PROXY_VIDEO_BITRATE,
            ANALYSIS_PROXY_MAXRATE,
            ANALYSIS_PROXY_BUFSIZE,
            ANALYSIS_PROXY_AUDIO_MODE,
            ANALYSIS_PROXY_PRESET,
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _validate_proxy_configuration() -> None:
    if ANALYSIS_PROXY_HEIGHT <= 0:
        raise HTTPException(
            status_code=500,
            detail="ANALYSIS_PROXY_HEIGHT must be positive",
        )

    required_values = {
        "ANALYSIS_PROXY_VIDEO_BITRATE": ANALYSIS_PROXY_VIDEO_BITRATE,
        "ANALYSIS_PROXY_MAXRATE": ANALYSIS_PROXY_MAXRATE,
        "ANALYSIS_PROXY_BUFSIZE": ANALYSIS_PROXY_BUFSIZE,
        "ANALYSIS_PROXY_AUDIO_MODE": ANALYSIS_PROXY_AUDIO_MODE,
        "ANALYSIS_PROXY_PRESET": ANALYSIS_PROXY_PRESET,
        "ANALYSIS_PROXY_VERSION": ANALYSIS_PROXY_VERSION,
    }
    missing = [
        name
        for name, value in required_values.items()
        if not value
    ]
    if missing:
        raise HTTPException(
            status_code=500,
            detail=f"Missing analysis proxy configuration: {', '.join(missing)}",
        )
    if ANALYSIS_PROXY_AUDIO_MODE != "copy":
        raise HTTPException(
            status_code=500,
            detail=(
                "ANALYSIS_PROXY_AUDIO_MODE must be copy so WhisperX receives "
                "the original selected English-dub audio bitstream"
            ),
        )


def _probe_proxy(proxy_path: Path) -> tuple[float, int, int]:
    probe = probe_local_episode(proxy_path)
    duration_seconds = float(
        (probe.get("format") or {}).get("duration", 0.0)
    )
    video_stream = next(
        (
            stream
            for stream in probe.get("streams", [])
            if stream.get("codec_type") == "video"
        ),
        None,
    )
    if video_stream is None:
        raise HTTPException(
            status_code=500,
            detail="Analysis proxy contains no video stream",
        )
    return (
        duration_seconds,
        int(video_stream.get("width", 0)),
        int(video_stream.get("height", 0)),
    )


def _proxy_is_reusable(
    proxy_path: Path,
    source_duration_seconds: float,
) -> bool:
    if not proxy_path.exists() or not proxy_path.is_file():
        return False
    if proxy_path.stat().st_size <= 0:
        return False

    try:
        duration_seconds, _, height = _probe_proxy(proxy_path)
    except Exception:
        return False

    return (
        abs(duration_seconds - source_duration_seconds) <= 1.0
        and height == ANALYSIS_PROXY_HEIGHT
    )


def _prepare_analysis_proxy(
    episode_path: Path,
    proxy_path: Path,
    audio_stream_index: int,
    source_duration_seconds: float,
) -> None:
    ANALYSIS_PROXY_ROOT.mkdir(parents=True, exist_ok=True)
    temporary_path = ANALYSIS_PROXY_ROOT / (
        f".{proxy_path.stem}-{uuid.uuid4().hex[:10]}.tmp.mp4"
    )

    try:
        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(episode_path),
                "-map",
                "0:v:0",
                "-map",
                f"0:{audio_stream_index}",
                "-sn",
                "-dn",
                "-vf",
                f"scale=-2:{ANALYSIS_PROXY_HEIGHT}:flags=lanczos",
                "-c:v",
                "libx264",
                "-preset",
                ANALYSIS_PROXY_PRESET,
                "-b:v",
                ANALYSIS_PROXY_VIDEO_BITRATE,
                "-maxrate",
                ANALYSIS_PROXY_MAXRATE,
                "-bufsize",
                ANALYSIS_PROXY_BUFSIZE,
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                str(temporary_path),
            ],
            "CREATE ANIME ANALYSIS PROXY",
        )

        if not temporary_path.exists() or temporary_path.stat().st_size <= 0:
            raise HTTPException(
                status_code=500,
                detail="Analysis proxy was not created",
            )

        proxy_duration_seconds, _, proxy_height = _probe_proxy(
            temporary_path
        )
        if abs(proxy_duration_seconds - source_duration_seconds) > 1.0:
            raise HTTPException(
                status_code=500,
                detail=(
                    "Analysis proxy duration does not match source episode. "
                    f"sourceDurationSeconds={source_duration_seconds:.3f}, "
                    f"proxyDurationSeconds={proxy_duration_seconds:.3f}"
                ),
            )
        if proxy_height != ANALYSIS_PROXY_HEIGHT:
            raise HTTPException(
                status_code=500,
                detail=(
                    "Analysis proxy height is incorrect. "
                    f"expected={ANALYSIS_PROXY_HEIGHT}, actual={proxy_height}"
                ),
            )

        temporary_path.replace(proxy_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink(missing_ok=True)


@router.post(
    "/api/v1/media/local-episode/analysis-proxy",
    response_model=LocalEpisodeAnalysisProxyResponse,
)
def create_local_episode_analysis_proxy(
    request: LocalEpisodeAnalysisProxyRequest = Body(...),
):
    task_type = "ANIME_ANALYSIS_PROXY"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
    )

    try:
        _validate_proxy_configuration()
        episode_path = resolve_local_episode(request.relativePath)
        probe = probe_local_episode(episode_path)
        source_duration_seconds = float(
            (probe.get("format") or {}).get("duration", 0.0)
        )
        if source_duration_seconds <= 0:
            raise HTTPException(
                status_code=400,
                detail="Unable to determine source episode duration",
            )

        audio_stream = select_english_audio_stream(probe, None)
        source_fp = source_fingerprint(episode_path)
        config_fp = _proxy_config_fingerprint()
        proxy_file_name = (
            f"anime-analysis-{source_fp[:16]}-{config_fp[:10]}.mp4"
        )
        proxy_path = (ANALYSIS_PROXY_ROOT / proxy_file_name).resolve()
        try:
            proxy_path.relative_to(ANALYSIS_PROXY_ROOT)
        except ValueError as exception:
            raise HTTPException(
                status_code=500,
                detail="Analysis proxy path escapes ANALYSIS_PROXY_ROOT",
            ) from exception

        reused_existing = _proxy_is_reusable(
            proxy_path,
            source_duration_seconds,
        )

        if reused_existing:
            media_task_progress(
                task_id,
                task_type,
                "REUSE_EXISTING_PROXY",
                proxyFileName=proxy_file_name,
                sourceFingerprint=source_fp,
            )
        else:
            media_task_progress(
                task_id,
                task_type,
                "CREATE_PROXY",
                proxyFileName=proxy_file_name,
                sourceFingerprint=source_fp,
                audioStreamIndex=audio_stream["index"],
                targetHeight=ANALYSIS_PROXY_HEIGHT,
                videoBitrate=ANALYSIS_PROXY_VIDEO_BITRATE,
            )
            _prepare_analysis_proxy(
                episode_path,
                proxy_path,
                audio_stream["index"],
                source_duration_seconds,
            )

        proxy_duration_seconds, width, height = _probe_proxy(proxy_path)
        response = LocalEpisodeAnalysisProxyResponse(
            relativePath=request.relativePath,
            sourceFingerprint=source_fp,
            proxyConfigFingerprint=config_fp,
            proxyFileName=proxy_file_name,
            proxyPath=str(proxy_path),
            durationSeconds=round(proxy_duration_seconds, 3),
            width=width,
            height=height,
            sizeBytes=proxy_path.stat().st_size,
            reusedExisting=reused_existing,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            proxyFileName=response.proxyFileName,
            durationSeconds=response.durationSeconds,
            resolution=f"{response.width}x{response.height}",
            sizeBytes=response.sizeBytes,
            reusedExisting=response.reusedExisting,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise

