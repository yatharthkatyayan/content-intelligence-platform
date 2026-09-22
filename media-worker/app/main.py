import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .caption_renderer import (
    escape_ffmpeg_filter_path,
    write_caption_ass,
)
from .tts_engine import synthesize_speech


app = FastAPI(
    title="Content Platform Media Worker",
    version="1.0.0"
)


MEDIA_ROOT = Path(
    os.getenv("MEDIA_ROOT", "/app/generated")
)

SOURCE_DIR = MEDIA_ROOT / "media"
VIDEO_DIR = MEDIA_ROOT / "videos"
IMAGE_DIR = MEDIA_ROOT / "images"

SOURCE_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# Existing media assembly models
# ============================================================

class Segment(BaseModel):
    startTimeSeconds: int = Field(ge=0)
    endTimeSeconds: int = Field(gt=0)


class AssembleRequest(BaseModel):
    sourceUrl: str
    segments: List[Segment] = Field(
        min_length=1,
        max_length=20
    )
    outputName: str


class AssembleResponse(BaseModel):
    filePath: str
    durationSeconds: int


# ============================================================
# Creative rendering models
# ============================================================

class CreativeVisual(BaseModel):
    type: str
    source: Optional[str] = None
    framing: Optional[str] = "FIT_BLUR"
    motion: Optional[str] = "STATIC"


class CreativeScene(BaseModel):
    order: int
    type: str

    durationSeconds: Optional[float] = None

    sourceSegmentId: Optional[int] = None

    voiceoverText: Optional[str] = None
    captionText: Optional[str] = None

    blurBackground: Optional[bool] = False
    captionStyle: Optional[str] = "NORMAL"

    sourceStartTimeSeconds: Optional[float] = None
    sourceEndTimeSeconds: Optional[float] = None

    freezeTimeSeconds: Optional[float] = None

    visual: Optional[CreativeVisual] = None


class CreativeRenderRequest(BaseModel):
    sourceUrl: Optional[str] = None

    scenes: List[CreativeScene] = Field(
        min_length=1,
        max_length=30
    )

    outputName: str
    imageFramingPolicy: str = "FIT_BLUR"


class CreativeRenderResponse(BaseModel):
    filePath: str
    durationSeconds: int


# ============================================================
# Generic command execution
# ============================================================

def run_command(
    command: list[str],
    label: str
) -> subprocess.CompletedProcess:

    print(
        f"[MEDIA] START: {label}",
        flush=True
    )

    print(
        f"[MEDIA] COMMAND: {' '.join(command)}",
        flush=True
    )

    try:

        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True
        )

        if result.stdout:
            print(
                result.stdout[-4000:],
                flush=True
            )

        if result.stderr:
            print(
                result.stderr[-4000:],
                flush=True
            )

        print(
            f"[MEDIA] COMPLETE: {label}",
            flush=True
        )

        return result

    except subprocess.CalledProcessError as exception:

        print(
            f"[MEDIA] FAILED: {label}",
            flush=True
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Media processing command failed",
                "stderr": exception.stderr[-4000:]
            }
        )


# ============================================================
# Validation
# ============================================================

def validate_source_url(
    source_url: str
) -> None:

    allowed_hosts = {
        "youtube.com",
        "www.youtube.com",
        "youtu.be",
        "www.youtu.be"
    }

    parsed = urlparse(source_url)

    hostname = (
        parsed.hostname or ""
    ).lower()

    if hostname not in allowed_hosts:

        raise HTTPException(
            status_code=400,
            detail="Only supported YouTube URLs are allowed"
        )


def validate_output_name(
    output_name: str
) -> None:

    if not output_name.endswith(".mp4"):

        raise HTTPException(
            status_code=400,
            detail="Output name must end with .mp4"
        )

    if (
        "/" in output_name
        or "\\" in output_name
        or ".." in output_name
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid output name"
        )


# ============================================================
# Media utilities
# ============================================================

def get_duration(
    file_path: Path
) -> int:

    result = run_command(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ],
        "READ VIDEO DURATION"
    )

    try:

        return round(
            float(result.stdout.strip())
        )

    except ValueError:

        raise HTTPException(
            status_code=500,
            detail="Unable to determine generated video duration"
        )


def get_audio_duration(
    file_path: Path
) -> float:

    result = run_command(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ],
        "READ AUDIO DURATION"
    )

    try:

        return float(
            result.stdout.strip()
        )

    except ValueError:

        raise HTTPException(
            status_code=500,
            detail="Unable to determine narration duration"
        )


# ============================================================
# Source download
# ============================================================

def download_source(
    source_url: str,
    output_path: Path,
    label: str
) -> None:

    run_command(
        [
            "yt-dlp",
            "--no-playlist",

            "--js-runtimes",
            "deno",

            "--remote-components",
            "ejs:npm",

            "-f",
            "bv*+ba/b",

            "--merge-output-format",
            "mp4",

            "-o",
            str(output_path),

            source_url
        ],
        label
    )

    if not output_path.exists():

        raise HTTPException(
            status_code=500,
            detail="Source video was not downloaded"
        )


# ============================================================
# Image visual resolution
# ============================================================

def resolve_image_visual(
    visual: CreativeVisual,
    work_dir: Path,
    scene_order: int
) -> Path:

    if visual.type != "IMAGE":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene_order} expected IMAGE visual, "
                f"received {visual.type}"
            )
        )

    if not visual.source or not visual.source.strip():
        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene_order} IMAGE visual requires source"
            )
        )

    source = visual.source.strip()
    parsed = urlparse(source)

    if parsed.scheme in {"http", "https"}:
        suffix = Path(parsed.path).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
            suffix = ".img"

        output_path = work_dir / f"image-{scene_order}{suffix}"

        try:
            request = Request(
                source,
                headers={"User-Agent": "ContentPlatformMediaWorker/1.0"}
            )
            with urlopen(request, timeout=30) as response:
                output_path.write_bytes(response.read())
        except Exception as exception:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unable to download IMAGE visual for scene "
                    f"{scene_order}: {exception}"
                )
            ) from exception

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Downloaded IMAGE visual for scene "
                    f"{scene_order} is empty"
                )
            )

        return output_path

    candidate = Path(source)

    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        normalized_source = source.replace("\\", "/")
        if normalized_source.startswith("generated/"):
            normalized_source = normalized_source[len("generated/"):]
        resolved = (MEDIA_ROOT / normalized_source).resolve()

    media_root_resolved = MEDIA_ROOT.resolve()

    try:
        resolved.relative_to(media_root_resolved)
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene_order} IMAGE source must be inside "
                f"the generated media directory"
            )
        ) from exception

    if not resolved.exists() or not resolved.is_file():
        raise HTTPException(
            status_code=400,
            detail=(
                f"IMAGE source for scene {scene_order} does not exist: "
                f"{source}"
            )
        )

    return resolved


def _image_motion_filter(
    motion: str,
    duration: float
) -> str:

    frames = max(1, int(round(duration * 30)))
    safe_denominator = max(1, frames - 1)

    if motion == "STATIC":
        return "fps=30"

    if motion == "ZOOM_IN":
        return (
            "zoompan="
            "z='min(1.0+0.08*on/" + str(safe_denominator) + ",1.08)':"
            "x='iw/2-(iw/zoom/2)':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    if motion == "ZOOM_OUT":
        return (
            "zoompan="
            "z='max(1.08-0.08*on/" + str(safe_denominator) + ",1.0)':"
            "x='iw/2-(iw/zoom/2)':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    if motion == "PAN_LEFT":
        return (
            "zoompan="
            "z='1.08':"
            "x='(iw-iw/zoom)*(1-on/" + str(safe_denominator) + ")':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    if motion == "PAN_RIGHT":
        return (
            "zoompan="
            "z='1.08':"
            "x='(iw-iw/zoom)*(on/" + str(safe_denominator) + ")':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    raise HTTPException(
        status_code=400,
        detail=f"Unsupported IMAGE motion: {motion}"
    )


def create_image_visual(
    image_file: Path,
    visual: CreativeVisual,
    duration: float,
    output_path: Path,
    scene_order: int,
    framing_policy: str = "FIT_BLUR"
) -> None:

    if duration <= 0:
        raise HTTPException(
            status_code=400,
            detail=f"Scene {scene_order} IMAGE duration must be positive"
        )

    framing = (
        visual.framing or "FIT_BLUR"
        if framing_policy == "SCENE"
        else framing_policy
    )
    motion = visual.motion or "STATIC"
    motion_filter = _image_motion_filter(motion, duration)

    if framing == "COVER_CROP":
        filter_complex = (
            "[0:v]"
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            + motion_filter +
            ",setsar=1,format=yuv420p[video]"
        )

    elif framing == "FIT_BLUR":
        filter_complex = (
            "[0:v]split=2[bg][fg];"
            "[bg]"
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            "boxblur=25:10[background];"
            "[fg]"
            "scale=1080:1920:force_original_aspect_ratio=decrease[foreground];"
            "[background][foreground]"
            "overlay=(W-w)/2:(H-h)/2[composed];"
            "[composed]" + motion_filter + ",setsar=1,format=yuv420p[video]"
        )

    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported IMAGE framing: {framing}"
        )

    run_command(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(image_file),
            "-f",
            "lavfi",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-t",
            str(duration),
            "-filter_complex",
            filter_complex,
            "-map",
            "[video]",
            "-map",
            "1:a:0",
            "-r",
            "30",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-shortest",
            str(output_path)
        ],
        f"CREATE IMAGE VISUAL SCENE {scene_order}"
    )


# ============================================================
# Source clip creation
# ============================================================

def create_source_clip(
    source_file: Path,
    output_path: Path,
    start_time: float,
    end_time: float
) -> None:

    if end_time <= start_time:

        raise HTTPException(
            status_code=400,
            detail=(
                "Source end time must be greater "
                "than source start time"
            )
        )

    duration = end_time - start_time

    run_command(
        [
            "ffmpeg",
            "-y",

            "-ss",
            str(start_time),

            "-i",
            str(source_file),

            "-t",
            str(duration),

            "-map",
            "0:v:0",
            "-map",
            "0:a?",

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-movflags",
            "+faststart",

            str(output_path)
        ],
        "CREATE SOURCE CLIP"
    )


# ============================================================
# 16:9 -> 9:16 composition
#
# Complete source frame is preserved.
# A blurred copy fills the 9:16 background.
# ============================================================

def create_vertical_video(
    input_file: Path,
    output_file: Path
) -> None:

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(input_file),

            "-filter_complex",
            (
                "[0:v]split=2[bg][fg];"

                "[bg]"
                "scale=1080:1920:"
                "force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                "boxblur=25:10"
                "[background];"

                "[fg]"
                "scale=1080:1920:"
                "force_original_aspect_ratio=decrease"
                "[foreground];"

                "[background][foreground]"
                "overlay="
                "(W-w)/2:"
                "(H-h)/2"
                "[video]"
            ),

            "-map",
            "[video]",

            "-map",
            "0:a?",

            "-r",
            "30",

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-pix_fmt",
            "yuv420p",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-movflags",
            "+faststart",

            str(output_file)
        ],
        "CREATE VERTICAL VIDEO"
    )


# ============================================================
# Freeze frame
# ============================================================

def create_freeze_frame(
    source_file: Path,
    output_path: Path,
    timestamp: float
) -> None:

    run_command(
        [
            "ffmpeg",
            "-y",

            "-ss",
            str(timestamp),

            "-i",
            str(source_file),

            "-frames:v",
            "1",

            str(output_path)
        ],
        "CREATE FREEZE FRAME"
    )

    if not output_path.exists():

        raise HTTPException(
            status_code=500,
            detail="Failed to create freeze frame"
        )


# ============================================================
# Caption rendering
#
# Captions are rendered through a generated ASS track rather
# than a single drawtext expression. This gives us reusable
# phrase timing, safe wrapping, strong outlines and stable
# placement for both V1 and V1.5.
# ============================================================

def add_caption(
    input_file: Path,
    output_file: Path,
    caption_text: Optional[str],
    caption_style: str,
    caption_duration_seconds: float,
    phrase_timing: bool
) -> None:

    if (
        not caption_text
        or not caption_text.strip()
    ):

        shutil.copy2(
            input_file,
            output_file
        )

        return

    if caption_duration_seconds <= 0:

        raise HTTPException(
            status_code=400,
            detail=(
                "Caption duration must be positive"
            )
        )

    caption_file = (
        output_file.parent /
        f"{output_file.stem}.ass"
    )

    try:

        write_caption_ass(
            caption_text=caption_text,
            duration_seconds=caption_duration_seconds,
            caption_style=caption_style or "NORMAL",
            phrase_timing=phrase_timing,
            output_path=caption_file
        )

    except ValueError as exception:

        raise HTTPException(
            status_code=400,
            detail=str(exception)
        ) from exception

    escaped_caption_path = (
        escape_ffmpeg_filter_path(
            caption_file
        )
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(input_file),

            "-vf",
            (
                "ass="
                f"filename='{escaped_caption_path}'"
            ),

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-pix_fmt",
            "yuv420p",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-movflags",
            "+faststart",

            str(output_file)
        ],
        "ADD CAPTIONS"
    )


# ============================================================
# Local voiceover
# ============================================================

def generate_voiceover(
    text: str,
    output_path: Path
) -> None:

    if not text or not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Voiceover text cannot be empty"
        )

    try:
        engine_name = synthesize_speech(
            text,
            output_path
        )
        print(
            f"[MEDIA] TTS ENGINE: {engine_name}",
            flush=True
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Local TTS failed: {error}"
        ) from error

    if not output_path.exists():
        raise HTTPException(
            status_code=500,
            detail="Local TTS did not produce audio"
        )


# ============================================================
# PLAY_SOURCE
#
# Moving source video + original audio.
# No generated voiceover.
# ============================================================

def render_play_source_scene(
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path
) -> None:

    if (
        scene.sourceStartTimeSeconds is None
        or scene.sourceEndTimeSeconds is None
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "PLAY_SOURCE scene requires "
                "sourceStartTimeSeconds and "
                "sourceEndTimeSeconds"
            )
        )

    if scene.voiceoverText:

        raise HTTPException(
            status_code=400,
            detail=(
                "PLAY_SOURCE cannot contain "
                "voiceoverText"
            )
        )

    if scene.captionText:

        raise HTTPException(
            status_code=400,
            detail=(
                "PLAY_SOURCE cannot contain "
                "captionText"
            )
        )

    raw_clip = (
        work_dir /
        f"play-{scene.order}-raw.mp4"
    )

    create_source_clip(
        source_file,
        raw_clip,
        scene.sourceStartTimeSeconds,
        scene.sourceEndTimeSeconds
    )

    vertical_clip = (
        work_dir /
        f"play-{scene.order}-vertical.mp4"
    )

    create_vertical_video(
        raw_clip,
        vertical_clip
    )

    shutil.copy2(
        vertical_clip,
        output_path
    )


# ============================================================
# Frozen visual composition
#
# Used by both FREEZE_FRAME and video-backed NARRATION.
# ============================================================

def create_frozen_visual(
    source_file: Path,
    timestamp: float,
    duration: float,
    output_path: Path,
    work_dir: Path,
    prefix: str
) -> None:

    image_path = (
        work_dir /
        f"{prefix}-frame.jpg"
    )

    create_freeze_frame(
        source_file,
        image_path,
        timestamp
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-loop",
            "1",

            "-i",
            str(image_path),

            "-f",
            "lavfi",

            "-i",
            "anullsrc="
            "channel_layout=stereo:"
            "sample_rate=48000",

            "-t",
            str(duration),

            "-filter_complex",
            (
                "[0:v]split=2[bg][fg];"

                "[bg]"
                "scale=1080:1920:"
                "force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                "boxblur=25:10"
                "[background];"

                "[fg]"
                "scale=1080:1920:"
                "force_original_aspect_ratio=decrease"
                "[foreground];"

                "[background][foreground]"
                "overlay="
                "(W-w)/2:"
                "(H-h)/2"
                "[video]"
            ),

            "-map",
            "[video]",

            "-map",
            "1:a:0",

            "-r",
            "30",

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-pix_fmt",
            "yuv420p",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-shortest",

            str(output_path)
        ],
        f"CREATE FROZEN VISUAL {prefix}"
    )


# ============================================================
# FREEZE_FRAME
# ============================================================

def render_freeze_scene(
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path
) -> None:

    if scene.freezeTimeSeconds is None:

        raise HTTPException(
            status_code=400,
            detail=(
                "FREEZE_FRAME scene requires "
                "freezeTimeSeconds"
            )
        )

    duration = (
        scene.durationSeconds
        if scene.durationSeconds is not None
        else 3.0
    )

    if duration <= 0:

        raise HTTPException(
            status_code=400,
            detail="Freeze duration must be positive"
        )

    frozen_video = (
        work_dir /
        f"freeze-{scene.order}.mp4"
    )

    create_frozen_visual(
        source_file,
        scene.freezeTimeSeconds,
        duration,
        frozen_video,
        work_dir,
        f"freeze-{scene.order}"
    )

    captioned_video = (
        work_dir /
        f"freeze-{scene.order}-captioned.mp4"
    )

    add_caption(
        frozen_video,
        captioned_video,
        scene.captionText,
        scene.captionStyle or "NORMAL",
        duration,
        False
    )

    shutil.copy2(
        captioned_video,
        output_path
    )


# ============================================================
# NARRATION
#
# Video-backed narration:
#     relevant source frame
#     + blurred background
#     + TTS
#     + matching caption
#
# No moving source footage underneath narration.
# ============================================================

def render_narration_scene(
    source_file: Optional[Path],
    scene: CreativeScene,
    output_path: Path,
    background_timestamp: float,
    work_dir: Path,
    image_framing_policy: str = "FIT_BLUR"
) -> None:

    if not scene.voiceoverText:

        raise HTTPException(
            status_code=400,
            detail=(
                "NARRATION scene requires "
                "voiceoverText"
            )
        )

    if not scene.captionText:

        raise HTTPException(
            status_code=400,
            detail=(
                "NARRATION scene requires "
                "captionText"
            )
        )

    if scene.voiceoverText != scene.captionText:

        raise HTTPException(
            status_code=400,
            detail=(
                "NARRATION voiceoverText and "
                "captionText must be identical"
            )
        )

    voice_path = (
        work_dir /
        f"voice-{scene.order}.wav"
    )

    generate_voiceover(
        scene.voiceoverText,
        voice_path
    )

    audio_duration = get_audio_duration(
        voice_path
    )

    requested_duration = (
        scene.durationSeconds
        if scene.durationSeconds is not None
        else audio_duration
    )

    duration = max(
        audio_duration,
        requested_duration
    )

    narration_visual = (
        work_dir /
        f"narration-{scene.order}-visual.mp4"
    )

    if scene.visual is not None and scene.visual.type == "IMAGE":

        image_file = resolve_image_visual(
            scene.visual,
            work_dir,
            scene.order
        )

        create_image_visual(
            image_file,
            scene.visual,
            duration,
            narration_visual,
            scene.order,
            image_framing_policy
        )

    else:

        if source_file is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"NARRATION scene {scene.order} requires either "
                    "an IMAGE visual or a source video"
                )
            )

        create_frozen_visual(
            source_file,
            background_timestamp,
            duration,
            narration_visual,
            work_dir,
            f"narration-{scene.order}"
        )

    captioned_visual = (
        work_dir /
        f"narration-{scene.order}-captioned.mp4"
    )

    add_caption(
        narration_visual,
        captioned_visual,
        scene.captionText,
        scene.captionStyle or "NORMAL",
        audio_duration,
        True
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(captioned_visual),

            "-i",
            str(voice_path),

            "-map",
            "0:v:0",
            "-map",
            "1:a:0",

            "-t",
            str(duration),

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-pix_fmt",
            "yuv420p",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-movflags",
            "+faststart",

            str(output_path)
        ],
        "CREATE NARRATION SCENE"
    )


# ============================================================
# END
# ============================================================

def render_end_scene(
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path,
    image_framing_policy: str = "FIT_BLUR"
) -> None:

    if scene.voiceoverText:

        if not scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "END with voiceover requires "
                    "captionText"
                )
            )

        if scene.voiceoverText != scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "END voiceoverText and "
                    "captionText must be identical"
                )
            )

    requested_duration = (
        scene.durationSeconds
        if scene.durationSeconds is not None
        else 5.0
    )

    voice_path = None
    voiceover_duration = None
    duration = requested_duration

    if scene.voiceoverText:

        voice_path = (
            work_dir /
            f"end-{scene.order}.wav"
        )

        generate_voiceover(
            scene.voiceoverText,
            voice_path
        )

        voiceover_duration = get_audio_duration(
            voice_path
        )

        duration = max(
            duration,
            voiceover_duration
        )

    background = (
        work_dir /
        f"end-{scene.order}-background.mp4"
    )

    if scene.visual is not None and scene.visual.type == "IMAGE":

        image_file = resolve_image_visual(
            scene.visual,
            work_dir,
            scene.order
        )

        create_image_visual(
            image_file,
            scene.visual,
            duration,
            background,
            scene.order,
            image_framing_policy
        )

    else:

        run_command(
            [
                "ffmpeg",
                "-y",

                "-f",
                "lavfi",

                "-i",
                (
                    "color="
                    "c=black:"
                    "s=1080x1920:"
                    "r=30"
                ),

                "-f",
                "lavfi",

                "-i",
                "anullsrc="
                "channel_layout=stereo:"
                "sample_rate=48000",

                "-t",
                str(duration),

                "-map",
                "0:v:0",
                "-map",
                "1:a:0",

                "-c:v",
                "libx264",

                "-preset",
                "veryfast",

                "-pix_fmt",
                "yuv420p",

                "-c:a",
                "aac",

                "-ar",
                "48000",

                "-ac",
                "2",

                "-shortest",

                str(background)
            ],
            "CREATE END BACKGROUND"
        )

    captioned_background = (
        work_dir /
        f"end-{scene.order}-captioned.mp4"
    )

    add_caption(
        background,
        captioned_background,
        scene.captionText,
        scene.captionStyle or "QUESTION",
        (
            voiceover_duration
            if voiceover_duration is not None
            else duration
        ),
        voiceover_duration is not None
    )

    if voice_path is None:

        shutil.copy2(
            captioned_background,
            output_path
        )

        return

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(captioned_background),

            "-i",
            str(voice_path),

            "-map",
            "0:v:0",
            "-map",
            "1:a:0",

            "-t",
            str(duration),

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-pix_fmt",
            "yuv420p",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-movflags",
            "+faststart",

            str(output_path)
        ],
        "CREATE END SCENE"
    )


# ============================================================
# Creative scene validation
# ============================================================

def validate_creative_scene(
    scene: CreativeScene
) -> None:

    allowed_types = {
        "PLAY_SOURCE",
        "FREEZE_FRAME",
        "NARRATION",
        "END"
    }

    if scene.type not in allowed_types:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported creative scene "
                f"type: {scene.type}"
            )
        )

    if (
        scene.durationSeconds is not None
        and scene.durationSeconds <= 0
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene.order} "
                "duration must be positive"
            )
        )

    if scene.visual is not None:

        if scene.visual.type not in {"VIDEO", "IMAGE", "NONE"}:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Scene {scene.order} has unsupported visual type: "
                    f"{scene.visual.type}"
                )
            )

        if scene.visual.type == "IMAGE":

            if scene.type not in {"NARRATION", "END"}:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} type {scene.type} cannot use "
                        "an IMAGE visual in V1.5"
                    )
                )

            if not scene.visual.source or not scene.visual.source.strip():
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} IMAGE visual requires source"
                    )
                )

            if (scene.visual.framing or "FIT_BLUR") not in {
                "COVER_CROP",
                "FIT_BLUR"
            }:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} has unsupported IMAGE "
                        f"framing: {scene.visual.framing}"
                    )
                )

            if (scene.visual.motion or "STATIC") not in {
                "STATIC",
                "ZOOM_IN",
                "ZOOM_OUT",
                "PAN_LEFT",
                "PAN_RIGHT"
            }:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} has unsupported IMAGE "
                        f"motion: {scene.visual.motion}"
                    )
                )

    if scene.type == "PLAY_SOURCE":

        if scene.voiceoverText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "PLAY_SOURCE cannot contain "
                    "voiceoverText"
                )
            )

        if scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "PLAY_SOURCE cannot contain "
                    "captionText"
                )
            )

        if (
            scene.sourceStartTimeSeconds is None
            or scene.sourceEndTimeSeconds is None
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "PLAY_SOURCE requires source "
                    "start and end timestamps"
                )
            )

    elif scene.type == "FREEZE_FRAME":

        if scene.voiceoverText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "FREEZE_FRAME cannot contain "
                    "voiceoverText; use NARRATION "
                    "for a narrated static visual"
                )
            )

        if scene.freezeTimeSeconds is None:

            raise HTTPException(
                status_code=400,
                detail=(
                    "FREEZE_FRAME requires "
                    "freezeTimeSeconds"
                )
            )

    elif scene.type == "NARRATION":

        if not scene.voiceoverText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "NARRATION requires "
                    "voiceoverText"
                )
            )

        if not scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "NARRATION requires "
                    "captionText"
                )
            )

        if scene.voiceoverText != scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "NARRATION voiceoverText and "
                    "captionText must be identical"
                )
            )

    elif scene.type == "END":

        if scene.voiceoverText:

            if not scene.captionText:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "END voiceover requires "
                        "captionText"
                    )
                )

            if (
                scene.voiceoverText
                != scene.captionText
            ):

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "END voiceoverText and "
                        "captionText must be identical"
                    )
                )


def scene_requires_video_source(
    scene: CreativeScene
) -> bool:

    if scene.type in {"PLAY_SOURCE", "FREEZE_FRAME"}:
        return True

    if scene.type == "NARRATION":
        return not (
            scene.visual is not None
            and scene.visual.type == "IMAGE"
        )

    return False


# ============================================================
# Existing media assembly endpoint
# ============================================================

@app.post(
    "/api/v1/media/assemble",
    response_model=AssembleResponse
)
def assemble(
    request: AssembleRequest
):

    validate_source_url(
        request.sourceUrl
    )

    validate_output_name(
        request.outputName
    )

    job_id = str(uuid.uuid4())

    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"media-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:

        source_file = (
            work_dir /
            "source.mp4"
        )

        download_source(
            request.sourceUrl,
            source_file,
            "DOWNLOAD SOURCE"
        )

        clip_paths = []

        for index, segment in enumerate(
            request.segments
        ):

            if (
                segment.endTimeSeconds
                <= segment.startTimeSeconds
            ):

                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Invalid segment at index "
                        f"{index}"
                    )
                )

            clip_path = (
                work_dir /
                f"clip-{index}.mp4"
            )

            create_source_clip(
                source_file,
                clip_path,
                segment.startTimeSeconds,
                segment.endTimeSeconds
            )

            clip_paths.append(
                clip_path
            )

        concat_file = (
            work_dir /
            "concat.txt"
        )

        with concat_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            for clip_path in clip_paths:

                file.write(
                    f"file '{clip_path.as_posix()}'\n"
                )

        output_file = (
            VIDEO_DIR /
            request.outputName
        )

        run_command(
            [
                "ffmpeg",
                "-y",

                "-f",
                "concat",

                "-safe",
                "0",

                "-i",
                str(concat_file),

                "-c:v",
                "libx264",

                "-c:a",
                "aac",

                "-movflags",
                "+faststart",

                str(output_file)
            ],
            "FINAL VIDEO ASSEMBLY"
        )

        duration_seconds = get_duration(
            output_file
        )

        return AssembleResponse(
            filePath=(
                f"generated/videos/"
                f"{request.outputName}"
            ),
            durationSeconds=duration_seconds
        )

    finally:

        shutil.rmtree(
            work_dir,
            ignore_errors=True
        )


# ============================================================
# Creative rendering endpoint
# ============================================================

@app.post(
    "/api/v1/media/render-creative",
    response_model=CreativeRenderResponse
)
def render_creative(
    request: CreativeRenderRequest
):

    validate_output_name(
        request.outputName
    )

    if request.imageFramingPolicy not in {
        "FIT_BLUR",
        "COVER_CROP",
        "SCENE"
    }:
        raise HTTPException(
            status_code=400,
            detail=(
                "imageFramingPolicy must be FIT_BLUR, "
                "COVER_CROP, or SCENE"
            )
        )

    sorted_scenes = sorted(
        request.scenes,
        key=lambda scene: scene.order
    )

    for scene in sorted_scenes:

        validate_creative_scene(
            scene
        )

    requires_video_source = any(
        scene_requires_video_source(scene)
        for scene in sorted_scenes
    )

    if requires_video_source:

        if not request.sourceUrl or not request.sourceUrl.strip():
            raise HTTPException(
                status_code=400,
                detail=(
                    "sourceUrl is required when the CreativePlan "
                    "contains VIDEO-backed scenes"
                )
            )

        validate_source_url(
            request.sourceUrl
        )

    job_id = str(uuid.uuid4())

    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"creative-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:

        source_file: Optional[Path] = None

        if requires_video_source:

            source_file = (
                work_dir /
                "source.mp4"
            )

            download_source(
                request.sourceUrl,
                source_file,
                "DOWNLOAD CREATIVE SOURCE"
            )

        rendered_scene_paths = []

        # This tracks the latest meaningful source
        # visual. Narration uses this timestamp to
        # freeze the relevant preceding moment.
        latest_source_timestamp = 0.0

        for scene in sorted_scenes:

            scene_output = (
                work_dir /
                f"scene-{scene.order}.mp4"
            )

            if scene.type == "PLAY_SOURCE":

                if source_file is None:
                    raise HTTPException(
                        status_code=400,
                        detail="PLAY_SOURCE requires source video"
                    )

                render_play_source_scene(
                    source_file,
                    scene,
                    scene_output,
                    work_dir
                )

                latest_source_timestamp = (
                    scene.sourceEndTimeSeconds
                    if scene.sourceEndTimeSeconds
                    is not None
                    else latest_source_timestamp
                )

            elif scene.type == "FREEZE_FRAME":

                if source_file is None:
                    raise HTTPException(
                        status_code=400,
                        detail="FREEZE_FRAME requires source video"
                    )

                render_freeze_scene(
                    source_file,
                    scene,
                    scene_output,
                    work_dir
                )

                latest_source_timestamp = (
                    scene.freezeTimeSeconds
                    if scene.freezeTimeSeconds
                    is not None
                    else latest_source_timestamp
                )

            elif scene.type == "NARRATION":

                render_narration_scene(
                    source_file,
                    scene,
                    scene_output,
                    latest_source_timestamp,
                    work_dir,
                    request.imageFramingPolicy
                )

            elif scene.type == "END":

                render_end_scene(
                    scene,
                    scene_output,
                    work_dir,
                    request.imageFramingPolicy
                )

            if not scene_output.exists():

                raise HTTPException(
                    status_code=500,
                    detail=(
                        f"Creative scene "
                        f"{scene.order} was not rendered"
                    )
                )

            rendered_scene_paths.append(
                scene_output
            )

        if not rendered_scene_paths:

            raise HTTPException(
                status_code=400,
                detail="No creative scenes were rendered"
            )

        concat_file = (
            work_dir /
            "creative-concat.txt"
        )

        with concat_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            for scene_path in rendered_scene_paths:

                file.write(
                    f"file '{scene_path.as_posix()}'\n"
                )

        output_file = (
            VIDEO_DIR /
            request.outputName
        )

        run_command(
            [
                "ffmpeg",
                "-y",

                "-f",
                "concat",

                "-safe",
                "0",

                "-i",
                str(concat_file),

                "-c:v",
                "libx264",

                "-preset",
                "veryfast",

                "-pix_fmt",
                "yuv420p",

                "-c:a",
                "aac",

                "-ar",
                "48000",

                "-ac",
                "2",

                "-movflags",
                "+faststart",

                str(output_file)
            ],
            "FINAL CREATIVE VIDEO ASSEMBLY"
        )

        duration_seconds = get_duration(
            output_file
        )

        return CreativeRenderResponse(
            filePath=(
                f"generated/videos/"
                f"{request.outputName}"
            ),
            durationSeconds=duration_seconds
        )

    finally:

        shutil.rmtree(
            work_dir,
            ignore_errors=True
        )
