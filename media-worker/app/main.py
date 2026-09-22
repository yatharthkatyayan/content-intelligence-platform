import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(
    title="Content Platform Media Worker",
    version="1.0.0"
)


MEDIA_ROOT = Path(
    os.getenv("MEDIA_ROOT", "/app/generated")
)

SOURCE_DIR = MEDIA_ROOT / "media"
VIDEO_DIR = MEDIA_ROOT / "videos"

SOURCE_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)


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


class CreativeRenderRequest(BaseModel):
    sourceUrl: str

    scenes: List[CreativeScene] = Field(
        min_length=1,
        max_length=30
    )

    outputName: str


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
# ============================================================

def escape_drawtext(
    text: str
) -> str:

    return (
        text
        .replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
        .replace("[", "\\[")
        .replace("]", "\\]")
    )


def add_caption(
    input_file: Path,
    output_file: Path,
    caption_text: Optional[str],
    caption_style: str = "NORMAL"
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

    escaped_text = escape_drawtext(
        caption_text.strip()
    )

    fontsize = 58

    if caption_style == "EMPHASIS":
        fontsize = 70

    elif caption_style == "QUESTION":
        fontsize = 64

    drawtext_filter = (
        "drawtext="
        "fontfile=/usr/share/fonts/truetype/"
        "dejavu/DejaVuSans-Bold.ttf:"
        f"text='{escaped_text}':"
        "fontcolor=white:"
        f"fontsize={fontsize}:"
        "line_spacing=12:"
        "borderw=4:"
        "bordercolor=black:"
        "box=1:"
        "boxcolor=black@0.45:"
        "boxborderw=20:"
        "x=(w-text_w)/2:"
        "y=h-text_h-180"
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(input_file),

            "-vf",
            drawtext_filter,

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

            str(output_file)
        ],
        "ADD CAPTION"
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

    run_command(
        [
            "espeak-ng",

            "-v",
            "en",

            "-s",
            "165",

            "-w",
            str(output_path),

            text
        ],
        "GENERATE LOCAL VOICEOVER"
    )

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
        scene.captionStyle or "NORMAL"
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
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    background_timestamp: float,
    work_dir: Path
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

    frozen_visual = (
        work_dir /
        f"narration-{scene.order}-visual.mp4"
    )

    create_frozen_visual(
        source_file,
        background_timestamp,
        duration,
        frozen_visual,
        work_dir,
        f"narration-{scene.order}"
    )

    captioned_visual = (
        work_dir /
        f"narration-{scene.order}-captioned.mp4"
    )

    add_caption(
        frozen_visual,
        captioned_visual,
        scene.captionText,
        scene.captionStyle or "NORMAL"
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
    work_dir: Path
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

        audio_duration = get_audio_duration(
            voice_path
        )

        duration = max(
            duration,
            audio_duration
        )

    background = (
        work_dir /
        f"end-{scene.order}-background.mp4"
    )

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
        scene.captionStyle or "QUESTION"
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

    validate_source_url(
        request.sourceUrl
    )

    validate_output_name(
        request.outputName
    )

    sorted_scenes = sorted(
        request.scenes,
        key=lambda scene: scene.order
    )

    for scene in sorted_scenes:

        validate_creative_scene(
            scene
        )

    job_id = str(uuid.uuid4())

    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"creative-{job_id}-",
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
                    work_dir
                )

            elif scene.type == "END":

                render_end_scene(
                    scene,
                    scene_output,
                    work_dir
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
