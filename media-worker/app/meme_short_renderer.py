"""Isolated, local-only, short anime meme renderer.

No TTS, no source audio, no competitor footage or outside network sourcing.
The shared media worker owns the authoritative local episode resolver/grade.
"""
from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Callable, Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field, model_validator

from .audio_design import generate_roast_bed_v2


class MemeClip(BaseModel):
    sourceStartTimeSeconds: float = Field(ge=0)
    sourceEndTimeSeconds: float = Field(gt=0)
    focusX: float = Field(default=0.5, ge=0, le=1)

    @model_validator(mode="after")
    def validate_range(self):
        duration = self.sourceEndTimeSeconds - self.sourceStartTimeSeconds
        if not 0.5 <= duration <= 5.0:
            raise ValueError("Meme source clips must last 0.5–5.0 seconds")
        return self


class MemeRenderRequest(BaseModel):
    formatType: Literal["ANIME_MEME"] = "ANIME_MEME"
    sourceUrl: str
    outputName: str
    clips: list[MemeClip] = Field(min_length=2, max_length=3)
    captionLines: list[str] = Field(min_length=1, max_length=2)
    renderProfile: Literal["NATIVE_SQUARE_1080_CAS018"] = "NATIVE_SQUARE_1080_CAS018"
    pictureGrade: Literal["PREMIUM_SDR_BOLD"] = "PREMIUM_SDR_BOLD"

    @model_validator(mode="after")
    def validate_render(self):
        if not self.sourceUrl.startswith("local-media:///"):
            raise ValueError("Meme clips must use an authoritative local-media episode")
        if not re.fullmatch(r"meme-[A-Za-z0-9][A-Za-z0-9._-]{4,100}\.mp4", self.outputName):
            raise ValueError("Meme outputName must be a safe meme-*.mp4 basename")
        total = sum(c.sourceEndTimeSeconds - c.sourceStartTimeSeconds for c in self.clips)
        if not 5.0 <= total <= 9.0:
            raise ValueError("Meme runtime must be 5–9 seconds")
        for line in self.captionLines:
            if not 3 <= len(line.strip()) <= 39 or "\n" in line or "\r" in line:
                raise ValueError("Meme text must be 3–39 characters per line, max 2 lines")
            if "{" in line or "}" in line or "\\" in line:
                raise ValueError("No ASS control characters in meme text")
        return self


def write_meme_ass(output: Path, request: MemeRenderRequest, runtime: float) -> None:
    """Make a modest static caption at the top; no giant title graphics."""
    h = int(runtime // 3600)
    m = int(runtime % 3600 // 60)
    s = runtime % 60
    end = f"{h}:{m:02d}:{s:05.2f}"
    text = r"\N".join(line.strip() for line in request.captionLines)
    ass = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1080\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Meme,DejaVu Sans,46,&H00FFFFFF,&H00FFFFFF,&H00000000,"
        "&H66000000,-1,0,0,0,100,100,0,0,1,3.5,1.0,8,75,75,68,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
        f"Dialogue: 0,0:00:00.00,{end},Meme,,0,0,0,,{text}\n"
    )
    output.write_text(ass, encoding="utf-8")


def render_meme_short(
    request: MemeRenderRequest,
    *,
    resolve_source: Callable,
    run_command: Callable,
    work_root: Path,
    video_root: Path,
    grade_filter: str,
) -> dict:
    """Render with the LOCAL original episode into Windows-host generated/videos.

    Each source clip is muted. We reuse the platform's original, deterministic
    and license-independent procedural bed, then burn text over the final canvas.
    """
    target = video_root / request.outputName
    if target.exists():
        raise HTTPException(status_code=409, detail="Meme output already exists; use a new revision")
    duration = sum(c.sourceEndTimeSeconds - c.sourceStartTimeSeconds for c in request.clips)
    with tempfile.TemporaryDirectory(prefix="anime-meme-", dir=str(work_root)) as temp:
        folder = Path(temp)
        source = resolve_source(request.sourceUrl, folder)
        probe = run_command(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(source)],
            "MEME CHECK LOCAL SOURCE DURATION",
        )
        source_seconds = float(probe.stdout.strip())
        if any(clip.sourceEndTimeSeconds > source_seconds for clip in request.clips):
            raise HTTPException(status_code=400, detail="Meme clip extends outside local source duration")

        rendered_clips = []
        for index, clip in enumerate(request.clips):
            out = folder / f"clip-{index:02d}.mp4"
            clip_duration = clip.sourceEndTimeSeconds - clip.sourceStartTimeSeconds
            focus = clip.focusX
            # Grade the *moving source* first, then fill a square with one real crop.
            # No blurred borders, no fabricated motion, no video effects quota.
            filters = (
                grade_filter
                + ",crop=w='min(iw,ih)':h='min(iw,ih)':"
                + f"x='(iw-ow)*{focus:.4f}':y='(ih-oh)/2',"
                + "scale=1080:1080:flags=lanczos,"
                + "cas=strength=0.18,format=yuv420p"
            )
            run_command(
                ["ffmpeg", "-hide_banner", "-nostdin", "-y",
                 "-ss", f"{clip.sourceStartTimeSeconds:.3f}",
                 "-i", str(source), "-t", f"{clip_duration:.3f}",
                 "-an", "-vf", filters, "-r", "24000/1001",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                 "-pix_fmt", "yuv420p", str(out)],
                f"RENDER ANIME MEME SHOT {index+1}",
            )
            rendered_clips.append(out)

        list_path = folder / "clips.txt"
        list_path.write_text(
            "".join(f"file '{c.name}'\n" for c in rendered_clips), encoding="utf-8"
        )
        silent = folder / "silent.mp4"
        run_command(
            ["ffmpeg", "-hide_banner", "-nostdin", "-y",
             "-f", "concat", "-safe", "0", "-i", str(list_path),
             "-an", "-c:v", "copy", str(silent)],
            "COMBINE ANIME MEME SOURCE SHOTS",
        )
        track = folder / "original-roast-bed.wav"
        generate_roast_bed_v2(duration, track)
        caption_path = folder / "meme.ass"
        write_meme_ass(caption_path, request, duration)
        staged = folder / "finished.mp4"
        filters = f"ass={caption_path.as_posix()},format=yuv420p"
        run_command(
            ["ffmpeg", "-hide_banner", "-nostdin", "-y",
             "-i", str(silent), "-i", str(track),
             "-filter_complex",
             f"[0:v]{filters}[v];[1:a]volume=3.0,"
             "loudnorm=I=-14:TP=-2:LRA=7[a]",
             "-map", "[v]", "-map", "[a]",
             "-t", f"{duration:.4f}", "-r", "24000/1001",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k",
             "-movflags", "+faststart", str(staged)],
            "FINALIZE ANIME MEME SQUARE AND AUDIO",
        )
        if target.exists():
            raise HTTPException(status_code=409, detail="Meme revision was written by another job")
        os.replace(staged, target)

    return {
        "filePath": f"generated/videos/{request.outputName}",
        "durationSeconds": round(duration, 3),
        "renderProfile": request.renderProfile,
        "pictureGrade": request.pictureGrade,
        "music": "ORIGINAL_PROCEDURAL_BED_V2",
        "sourceAudio": "MUTED",
        "caption": "PERSISTENT_SMALL_TOP",
        "status": "RENDERED_LOCAL_REVIEW_NOT_PUBLISH_READY",
    }
