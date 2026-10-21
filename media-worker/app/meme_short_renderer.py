"""Isolated anime meme renderer using authorized local moving episode footage.

Produces a visual-only square MP4. The user chooses a licensed/trending
sound later from YouTube Shorts' native sound picker. Does not rip audio.
"""
from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Callable, Literal


POTENTIALMAN_IMAGE_WATERMARK = (Path(__file__).resolve().parent / "assets" / "potentialman_editz_megumi_manga_watermark_300.png")

from app.caption_renderer import SQUARE_CREATOR_POSITION_Y
from fastapi import HTTPException
from pydantic import BaseModel, Field, model_validator


class MemeClip(BaseModel):
    sourceStartTimeSeconds: float = Field(ge=0)
    sourceEndTimeSeconds: float = Field(gt=0)
    focusX: float = Field(default=0.5, ge=0, le=1)

    @model_validator(mode="after")
    def validate_range(self):
        duration = self.sourceEndTimeSeconds - self.sourceStartTimeSeconds
        if not 0.5 <= duration <= 5.0:
            raise ValueError("Meme clips must last 0.5–5.0 seconds")
        return self


class MemeRenderRequest(BaseModel):
    formatType: Literal["ANIME_MEME"] = "ANIME_MEME"
    sourceUrl: str
    outputName: str
    clips: list[MemeClip] = Field(min_length=1, max_length=4)
    captionLines: list[str] = Field(min_length=1, max_length=4)
    captionPosition: Literal["TOP", "CENTER", "BOTTOM", "AMV_NARRATION"] = "TOP"
    captionFontSize: int = Field(default=40, ge=30, le=54)
    brandText: Literal["Anime Moment Lab", "PotentialMan Editz"] = "Anime Moment Lab"
    watermarkImageId: Literal["POTENTIALMAN_EDITZ_MEGUMI_MANGA"] | None = None
    watermarkPosition: Literal["BOTTOM_CENTER"] = "BOTTOM_CENTER"
    sourceMatteTopPx: int = Field(default=0,ge=0,le=160)
    sourceMatteBottomPx: int = Field(default=0,ge=0,le=160)
    renderProfile: Literal["NATIVE_SQUARE_1080_CAS018"] = "NATIVE_SQUARE_1080_CAS018"
    pictureGrade: Literal["PREMIUM_SDR_BOLD"] = "PREMIUM_SDR_BOLD"

    @model_validator(mode="after")
    def validate_render(self):
        if not self.sourceUrl.startswith("local-media:///"):
            raise ValueError("Meme clips require authoritative local-media episode footage")
        if not re.fullmatch(r"meme-[A-Za-z0-9][A-Za-z0-9._-]{4,100}\.mp4", self.outputName):
            raise ValueError("Meme outputName must be a safe meme-*.mp4 basename")
        total = sum(c.sourceEndTimeSeconds - c.sourceStartTimeSeconds for c in self.clips)
        if not 5.0 <= total <= 9.0:
            raise ValueError("Meme prototype runtime must be 5–9 seconds")
        if self.sourceMatteTopPx + self.sourceMatteBottomPx > 260:
            raise ValueError("Source matte trim too large")
        if self.watermarkImageId is not None and self.brandText != "PotentialMan Editz":
            raise ValueError("Selected Megumi watermark belongs to PotentialMan Editz")
        if sum(len(x.strip()) for x in self.captionLines) > 145:
            raise ValueError("Meme caption is too long for a short visual gag")
        for line in self.captionLines:
            if not 2 <= len(line.strip()) <= 50 or any(c in line for c in ("\n", "\r", "{", "}", "\\")):
                raise ValueError("Meme caption line must be 2–50 chars without ASS controls")
        return self


def write_meme_ass(output: Path, request: MemeRenderRequest, runtime: float) -> None:
    """Small readable context-dependent caption, separate corner identity."""
    total_centiseconds = round(runtime * 100)
    minutes, remainder = divmod(total_centiseconds, 6000)
    seconds, centiseconds = divmod(remainder, 100)
    end = f"0:{minutes:02d}:{seconds:02d}.{centiseconds:02d}"
    joke = r"\N".join(x.strip() for x in request.captionLines)
    alignment = {"TOP": 8, "CENTER": 5, "BOTTOM": 2, "AMV_NARRATION": 5}[request.captionPosition]
    # Square AMV creator captions are explicitly center-anchored at y=826.
    # Use that SAME shared positioning constant, not a guessed meme baseline.
    margin_y = {"TOP": 93, "CENTER": 0, "BOTTOM": 95, "AMV_NARRATION": 0}[request.captionPosition]
    if request.captionPosition == "AMV_NARRATION":
        joke = rf"{{\an5\pos(540,{SQUARE_CREATOR_POSITION_Y})}}" + joke
    ass = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\nPlayResY: 1080\n"
        "WrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Meme,DejaVu Sans,{request.captionFontSize},"
        "&H00FFFFFF,&H00FFFFFF,&H00000000,&H66000000,"
        f"-1,0,0,0,100,100,0,0,1,3.0,2.6,{alignment},75,75,{margin_y},1\n"
        # Soft, semi-transparent corner watermark: not a second meme caption.
        # ASS primary alpha &H70 = approximately 56% visible (0 opaque, FF clear).
        # Keep provenance in the project ledger rather than obscuring other creators.
        "Style: Brand,DejaVu Sans,18,&H70DDDDDD,&H70DDDDDD,"
        "&HA5000000,&HFF000000,0,0,0,0,100,100,0,0,"
        "1,0.7,0.2,9,20,25,22,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
        f"Dialogue: 0,0:00:00.00,{end},Meme,,0,0,0,,{joke}\n"
        + (f"Dialogue: 1,0:00:00.00,{end},Brand,,0,0,0,,{request.brandText}\n" if request.watermarkImageId is None else "")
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
    """Render locally and atomically save immutable silent review MP4."""
    target = video_root / request.outputName
    if target.exists():
        raise HTTPException(status_code=409, detail="Meme already rendered; choose revision filename")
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
            raise HTTPException(status_code=400, detail="Meme clip goes past verified local episode")

        rendered_clips = []
        for index, clip in enumerate(request.clips):
            out = folder / f"clip-{index:02d}.mp4"
            # Trim the original widescreen master's embedded black matte
            # BEFORE the subject-aware square crop, not with FIT_BLUR bars.
            matte_crop = (
                f",crop=w=iw:h='ih-{request.sourceMatteTopPx}-{request.sourceMatteBottomPx}'"
                f":x=0:y={request.sourceMatteTopPx}"
                if request.sourceMatteTopPx or request.sourceMatteBottomPx
                else ""
            )
            filters = (
                grade_filter
                + matte_crop
                + ",crop=w='min(iw,ih)':h='min(iw,ih)':"
                + f"x='(iw-ow)*{clip.focusX:.4f}':y='(ih-oh)/2',"
                + "scale=1080:1080:flags=lanczos,cas=strength=0.18,format=yuv420p"
            )
            run_command(
                ["ffmpeg", "-hide_banner", "-nostdin", "-y",
                 "-ss", f"{clip.sourceStartTimeSeconds:.3f}",
                 "-i", str(source),
                 "-t", f"{clip.sourceEndTimeSeconds-clip.sourceStartTimeSeconds:.3f}",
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
        caption_path = folder / "meme.ass"
        write_meme_ass(caption_path, request, duration)
        staged = folder / "finished.mp4"
        if request.watermarkImageId is not None:
            # Use the owner-selected, source-controlled transparent Megumi image.
            # Square crop is done on real VIDEO before this overlay, never fit/blur.
            if not POTENTIALMAN_IMAGE_WATERMARK.is_file():
                raise HTTPException(status_code=500, detail="Selected image watermark not bundled")
            filter_graph = (
                f"[0:v]ass={caption_path.as_posix()},format=rgba[base];"
                "[1:v]format=rgba,colorchannelmixer=aa=0.60[mark];"
                "[base][mark]overlay=x=(W-w)/2:y=H-h-35:format=auto,"
                "format=yuv420p[v]"
            )
            cmd = [
                "ffmpeg", "-hide_banner", "-nostdin", "-y",
                "-i", str(silent), "-loop", "1",
                "-i", str(POTENTIALMAN_IMAGE_WATERMARK),
                "-filter_complex", filter_graph, "-map", "[v]",
                "-an", "-t", f"{duration:.4f}",
                "-r", "24000/1001", "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(staged),
            ]
        else:
            cmd = [
                "ffmpeg", "-hide_banner", "-nostdin", "-y",
                "-i", str(silent),
                "-vf", f"ass={caption_path.as_posix()},format=yuv420p",
                "-an", "-t", f"{duration:.4f}",
                "-r", "24000/1001", "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(staged),
            ]
        run_command(cmd, "FINALIZE SILENT ANIME MEME VIDEO WITH SMALL CAPTION AND BRAND")
        if target.exists():
            raise HTTPException(status_code=409, detail="Meme revision already exists")
        os.replace(staged, target)

    return {
        "filePath": f"generated/videos/{request.outputName}",
        "durationSeconds": round(duration, 3),
        "renderProfile": request.renderProfile,
        "pictureGrade": request.pictureGrade,
        "music": "NONE_ADD_IN_YOUTUBE_SHORTS_SOUND_PICKER",
        "sourceAudio": "MUTED",
        "caption": f"SMALL_{request.captionPosition}",
        "brand": request.brandText,
        "watermarkImageId": request.watermarkImageId,
        "watermarkPosition": request.watermarkPosition if request.watermarkImageId else None,
        "squareFillMode": "SOURCE_CROP_FULL_BLEED_NO_BLUR",
        "sourceMatteTopPx": request.sourceMatteTopPx,
        "sourceMatteBottomPx": request.sourceMatteBottomPx,
        "status": "RENDERED_LOCAL_REVIEW_NOT_PUBLISH_READY",
    }
