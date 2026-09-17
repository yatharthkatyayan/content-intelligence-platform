import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import List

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


class Segment(BaseModel):
    startTimeSeconds: int = Field(ge=0)
    endTimeSeconds: int = Field(gt=0)


class AssembleRequest(BaseModel):
    sourceUrl: str
    segments: List[Segment] = Field(min_length=1, max_length=20)
    outputName: str


class AssembleResponse(BaseModel):
    filePath: str
    durationSeconds: int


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


def validate_source_url(source_url: str) -> None:
    allowed_hosts = {
        "youtube.com",
        "www.youtube.com",
        "youtu.be",
        "www.youtu.be"
    }

    from urllib.parse import urlparse

    parsed = urlparse(source_url)
    hostname = (parsed.hostname or "").lower()

    if hostname not in allowed_hosts:
        raise HTTPException(
            status_code=400,
            detail="Only supported YouTube URLs are allowed"
        )


def validate_output_name(output_name: str) -> None:
    if not output_name.endswith(".mp4"):
        raise HTTPException(
            status_code=400,
            detail="Output name must end with .mp4"
        )

    if "/" in output_name or "\\" in output_name or ".." in output_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid output name"
        )


def get_duration(file_path: Path) -> int:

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
        return round(float(result.stdout.strip()))
    except ValueError:
        raise HTTPException(
            status_code=500,
            detail="Unable to determine generated video duration"
        )


@app.get("/health")
def health():
    return {
        "status": "UP"
    }


@app.post(
    "/api/v1/media/assemble",
    response_model=AssembleResponse
)
def assemble(request: AssembleRequest):

    validate_source_url(request.sourceUrl)
    validate_output_name(request.outputName)

    job_id = str(uuid.uuid4())

    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"media-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:

        source_file = work_dir / "source.mp4"

        run_command(
            [
                "yt-dlp",
                "--no-playlist",

                # Enable YouTube's JavaScript challenge solver.
                "--js-runtimes",
                "deno",

                # Allow yt-dlp to retrieve the EJS challenge scripts
                # when required.
                "--remote-components",
                "ejs:npm",

                "-f",
                "bv*+ba/b",

                "--merge-output-format",
                "mp4",

                "-o",
                str(source_file),

                request.sourceUrl
            ],
            "DOWNLOAD SOURCE"
        )

        if not source_file.exists():
            raise HTTPException(
                status_code=500,
                detail="Source video was not downloaded"
            )

        clip_paths = []

        for index, segment in enumerate(request.segments):

            if segment.endTimeSeconds <= segment.startTimeSeconds:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid segment at index {index}"
                )

            clip_path = work_dir / f"clip-{index}.mp4"

            duration = (
                segment.endTimeSeconds
                - segment.startTimeSeconds
            )

            run_command(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    str(segment.startTimeSeconds),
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
                    "-c:a",
                    "aac",
                    "-movflags",
                    "+faststart",
                    str(clip_path)
                ],
                f"CREATE CLIP {index}"
            )

            clip_paths.append(clip_path)

        concat_file = work_dir / "concat.txt"

        with concat_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            for clip_path in clip_paths:
                file.write(
                    f"file '{clip_path.as_posix()}'\n"
                )

        output_file = VIDEO_DIR / request.outputName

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
            filePath=f"generated/videos/{request.outputName}",
            durationSeconds=duration_seconds
        )

    finally:

        shutil.rmtree(
            work_dir,
            ignore_errors=True
        )