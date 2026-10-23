"""Deterministic V3 VIDEO-ONLY camera keyframes with C1-continuous easing.

No captions, audio, false artificial source motion, frame duplication, or rate
changes are introduced by this module. Edits are deliberately small and slow.
"""
from __future__ import annotations

import math
from typing import Sequence

from pydantic import BaseModel, Field, model_validator


class V3CameraKeyframe(BaseModel):
    # Local seconds relative to first visible source frame, NOT episode clock.
    atSeconds: float = Field(ge=0.0)
    focusX: float = Field(default=0.50, ge=0.25, le=0.75)
    zoomScale: float = Field(default=1.0, ge=1.0, le=1.09)


def validate_camera_beats(
    beats: Sequence[V3CameraKeyframe], duration: float,
) -> None:
    if not 2 <= len(beats) <= 8:
        raise ValueError("V3 camera timeline requires 2–8 source-relative keyframes")
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("V3 camera timeline needs positive finite source duration")
    if abs(beats[0].atSeconds) > 0.001:
        raise ValueError("V3 camera keyframes must begin at source-local 0 seconds")
    if abs(beats[-1].atSeconds - duration) > 0.075:
        raise ValueError("V3 camera timeline must end at exact source scene duration")
    for i, beat in enumerate(beats):
        if not all(math.isfinite(v) for v in (
            beat.atSeconds, beat.focusX, beat.zoomScale,
        )):
            raise ValueError("V3 camera keyframes must be finite")
        if i:
            prev = beats[i - 1]
            span = beat.atSeconds - prev.atSeconds
            if span < 0.45:
                raise ValueError("V3 camera segments require >=450ms; no choppy micro-keyframes")
            if abs(beat.focusX - prev.focusX) > 0.105:
                raise ValueError("V3 camera pan exceeds safe 0.105 per segment")
            if abs(beat.zoomScale - prev.zoomScale) > 0.07:
                raise ValueError("V3 camera zoom exceeds safe 0.07 per segment")


def _eased_curve(
    beats: Sequence[V3CameraKeyframe],
    attribute: str,
    visible_time_expr: str,
) -> str:
    """Smoothstep interpolation with stable end holds; C1 at every keyframe."""
    expr = f"{getattr(beats[-1], attribute):.6f}"
    for start, end in reversed(list(zip(beats, beats[1:]))):
        a = float(getattr(start, attribute))
        delta = float(getattr(end, attribute)) - a
        if abs(delta) < 0.0000005:
            segment = f"{a:.6f}"
        else:
            progress = (
                f"min(1,max(0,({visible_time_expr}-{start.atSeconds:.6f})/"
                f"{end.atSeconds - start.atSeconds:.6f}))"
            )
            easing = f"(({progress})*({progress})*(3-2*({progress})))"
            segment = f"({a:.6f}+({delta:.6f})*{easing})"
        expr = f"if(lt({visible_time_expr},{end.atSeconds:.6f}),{segment},{expr})"
    return expr


def v3_camera_video_filter(
    *,
    beats: Sequence[V3CameraKeyframe],
    duration_seconds: float,
    preroll_seconds: float,
    grade_prefix: str,
    source_label: str,
    width: int = 1080,
    height: int = 1080,
) -> str:
    """Produce ONE filter chain on input video; audio is handled externally."""
    validate_camera_beats(beats, duration_seconds)
    if (width, height) != (1080, 1080):
        raise ValueError("V3 smooth camera needs 1080x1080 full-bleed video")
    if not math.isfinite(preroll_seconds) or preroll_seconds < 0:
        raise ValueError("V3 camera preroll must be nonnegative and finite")
    relative_t = f"(t-{preroll_seconds:.6f})" if preroll_seconds else "t"
    zoom = _eased_curve(beats, "zoomScale", relative_t)
    focus = _eased_curve(beats, "focusX", relative_t)
    cover = f"max({width}/iw,{height}/ih)"
    # Scale varies smoothly at frame clock; image center is kept steady while
    # zooming and may pan only within intentionally selected source-safe range.
    scale_w = f"ceil(iw*{cover}*({zoom})/2)*2"
    scale_h = f"ceil(ih*{cover}*({zoom})/2)*2"
    crop_x = f"max(0,min(iw-{width},iw*({focus})-{width/2:.6f}))"
    crop_y = f"max(0,(ih-{height})/2)"
    return (
        grade_prefix + source_label
        + f"scale=w='{scale_w}':h='{scale_h}':eval=frame,"
        + f"crop={width}:{height}:'{crop_x}':'{crop_y}',"
        + "setsar=1,format=yuv420p[video]"
    )
