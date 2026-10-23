"""AMV V3 paired reaction transitions, intentionally independent of V2.

Original English-dub audio is never an input to these video filter graphs.
All new effects are opt-in; legacy reaction inserts retain HARD behavior.
The incoming reaction is animated at BOTH boundaries and the uninterrupted
underlying camera can share a gentle coordinated push. All times are measured
on the unchanged parent scene presentation clock.
"""
from __future__ import annotations

import math
from fractions import Fraction
from typing import Sequence

from pydantic import BaseModel, Field, model_validator
from .amv_v3_editorial import V3EditorialEvidence, pick_safe_style
from .amv_v3_masks import MASK_STYLES, feather_mask_graph

PRESETS = frozenset({
    "HARD", "SOFT_DISSOLVE", "ZOOM_BRIDGE", "SLIDE_LEFT", "SLIDE_RIGHT",
    "WHIP_LEFT", "WHIP_RIGHT", "MATCH_MOTION", "BLUR_DISSOLVE",
    "SOFT_WIPE_LEFT", "SOFT_WIPE_RIGHT",
    "MASK_REVEAL_LEFT", "MASK_REVEAL_RIGHT",
    "MASK_DIAGONAL_LEFT", "MASK_DIAGONAL_RIGHT",
})
ANIMATED = PRESETS - {"HARD"}
FRAME_MIN = 3
FRAME_MAX = 12
MAX_REACTION_ZOOM = 1.12


class V3ReactionTransition(BaseModel):
    style: str = Field(default="HARD")
    entryFrames: int = Field(default=6, ge=FRAME_MIN, le=FRAME_MAX)
    exitFrames: int = Field(default=6, ge=FRAME_MIN, le=FRAME_MAX)
    zoom: float = Field(default=1.075, ge=1.0, le=MAX_REACTION_ZOOM)
    parentPush: float = Field(default=1.025, ge=1.0, le=1.045)
    # Camera moves in the *same direction* as the entering or exiting layer.
    # At 1080 square, a bounded <=24px displacement keeps source faces safe.
    parentShiftPx: float = Field(default=18.0, ge=0.0, le=24.0)
    # Modest optional blur only at the moving transition edges.
    edgeBlur: float = Field(default=0.75, ge=0, le=1.5)
    # Optional pro pacing controls; all prior manifests retain identical behavior.
    minimumHoldSeconds: float = Field(default=0.12, ge=0.12, le=1.50)
    holdZoomDrift: float = Field(default=0.0, ge=0.0, le=0.035)
    editorialEvidence: V3EditorialEvidence | None = None
    maskSoftnessPx: int = Field(default=40, ge=12, le=85)
    maskTilt: float = Field(default=.22, ge=0, le=.35)

    @model_validator(mode="after")
    def check_style(self):
        if self.style == "AUTO":
            if self.editorialEvidence is None:
                raise ValueError("AMV V3 AUTO motion needs scene-verified editorial evidence")
            self.style = pick_safe_style(self.editorialEvidence)
        if self.style not in PRESETS:
            raise ValueError(f"Unsupported AMV V3 reaction transition: {self.style}")
        if self.style in MASK_STYLES and (
            self.editorialEvidence is None
            or not self.editorialEvidence.permitGeometricMask
        ):
            raise ValueError(
                "Geometric masks require explicit verified editorial mask permission"
            )
        return self


def as_fps(raw: str | int | float) -> float:
    rate = float(Fraction(str(raw)))
    if not math.isfinite(rate) or not 20 <= rate <= 60:
        raise ValueError("AMV reaction animation needs 20–60fps output")
    return rate


def validate_timing(
    transition: V3ReactionTransition,
    duration: float,
    frame_rate: str | int | float,
) -> tuple[float, float]:
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Reaction requires positive finite duration")
    fps = as_fps(frame_rate)
    a = transition.entryFrames / fps
    b = transition.exitFrames / fps
    if transition.style != "HARD" and duration < a + b + transition.minimumHoldSeconds:
        raise ValueError(
            "Animated reaction needs the configured clear facial reaction hold "
            "between entry and exit animations"
        )
    return a, b


def _ease(value: str) -> str:
    """Smootherstep: zero first AND second derivative at both endpoints."""
    x = f"min(1,max(0,({value})))"
    return f"(({x})*({x})*({x})*(10+({x})*(-15+6*({x}))))"


def _edge_pulse(t: str, begin: float, width: float) -> str:
    # 0 at endpoints, <=1 at halfway, no discontinuity at clip edges.
    p = _ease(f"({t}-{begin:.6f})/{width:.6f}")
    return f"(4*({p})*(1-({p})))"


def _intro_outro_zoom(t: str, duration: float, enter: float, leave: float, peak: float, drift: float = 0.0) -> str:
    in_curve = _ease(f"{t}/{enter:.6f}")
    out_curve = _ease(f"({t}-{duration-leave:.6f})/{leave:.6f}")
    # Incoming shot starts enlarged and settles; exit re-accelerates outward.
    # A small constant-progress motion across the hold avoids a frozen reaction.
    # For drift=0, preserve the original FFmpeg filter expression.
    glide = f"+{drift:.6f}*({_ease(f'{t}/{duration:.6f}')})" if drift else ""
    return f"(1+{peak-1:.6f}*(1-({in_curve})+({out_curve})){glide})"


def _fade_filter(
    duration: float,
    enter: float,
    leave: float,
    *,
    enabled: bool,
    style: str,
    frame_rate: str,
    verified_face_match: bool = False,
) -> str:
    if not enabled:
        return ""
    # The motion can span 5–12 frames, but an equally long opacity dissolve
    # ghosts unmatched Gojo/Toji faces. Cover the entering image within two
    # frames for zoom/slide/whip; preserve a longer fade only for intentional
    # emotional DISSOLVE presets.
    fps = as_fps(frame_rate)
    if style in {"SOFT_DISSOLVE", "BLUR_DISSOLVE"}:
        fade_in, fade_out = enter, leave
    else:
        # With source-verified face geometry a multi-frame opacity overlap
        # still produces an obvious doubled mouth/eyes. Retain smooth camera
        # travel over 5–12 frames, but expose no more than ONE blended frame.
        alpha_frames = 1.0 if verified_face_match else 2.0
        fade_in = min(alpha_frames / fps, enter * .48)
        fade_out = min(alpha_frames / fps, leave * .48)
    return (
        "format=yuva420p,"
        + f"fade=t=in:st=0:d={fade_in:.6f}:alpha=1,"
        + f"fade=t=out:st={duration-fade_out:.6f}:d={fade_out:.6f}:alpha=1,"
    )


def reaction_layer_filter(
    *,
    input_label: str,
    output_label: str,
    transition: V3ReactionTransition,
    duration: float,
    start: float,
    frame_rate: str,
    idx: int,
) -> tuple[str, str]:
    """Return filtergraph and expression for reaction overlay x position.

    Source must be PRE-NORMALIZED to a 1080-square image at scene FPS.
    The reaction's local clock stays zero-based until the last setpts.
    """
    enter, leave = validate_timing(transition, duration, frame_rate)
    style = transition.style
    label = output_label
    initial = input_label
    graph = ""
    if style in {"ZOOM_BRIDGE", "WHIP_LEFT", "WHIP_RIGHT", "MATCH_MOTION"}:
        zoom = _intro_outro_zoom("t", duration, enter, leave, transition.zoom, transition.holdZoomDrift)
        w = f"ceil(iw*({zoom})/2)*2"
        h = f"ceil(ih*({zoom})/2)*2"
        incoming = (
            transition.editorialEvidence.incomingFocus
            if transition.editorialEvidence is not None else None
        )
        if incoming is not None:
            # Align the verified actor's eye/face in the square, not the
            # generic geometric center. Bounds preserve full-bleed crop.
            cx = f"max(0,min(iw-1080,iw*{incoming.x:.6f}-540))"
            cy = f"max(0,min(ih-1080,ih*{incoming.y:.6f}-540))"
        else:
            cx, cy = "(iw-1080)/2", "(ih-1080)/2"
        graph += (
            f"{initial}scale=w='{w}':h='{h}':eval=frame,"
            f"crop=1080:1080:'{cx}':'{cy}'"
            f"[v3fx{idx}-zoom];"
        )
        initial = f"[v3fx{idx}-zoom]"
    if style in MASK_STYLES and transition.holdZoomDrift > 0:
        # A feathered reveal should still move the underlying inserted picture.
        glide = _ease(f"t/{duration:.6f}")
        z = f"(1+{transition.holdZoomDrift:.6f}*({glide}))"
        graph += (
            f"{initial}scale=w='ceil(iw*({z})/2)*2':"
            f"h='ceil(ih*({z})/2)*2':eval=frame,"
            f"crop=1080:1080:'(iw-1080)/2':'(ih-1080)/2'"
            f"[v3fx{idx}-mask-glide];"
        )
        initial = f"[v3fx{idx}-mask-glide]"
    if transition.edgeBlur > 0 and style in {
        "WHIP_LEFT", "WHIP_RIGHT", "BLUR_DISSOLVE",
        "SLIDE_LEFT", "SLIDE_RIGHT",
        "SOFT_WIPE_LEFT", "SOFT_WIPE_RIGHT",
    }:
        # Light, transition-local spatial softness. This is not fake optical
        # flow or blanket motion blur. A later shutter renderer can replace it.
        enable = (
            f"lt(t,{enter:.6f})+gte(t,{duration-leave:.6f})"
        )
        graph += (
            f"{initial}gblur=sigma={transition.edgeBlur:.6f}:"
            f"enable='{enable}'[v3fx{idx}-blur];"
        )
        initial = f"[v3fx{idx}-blur]"
    if style in {"SLIDE_LEFT", "SLIDE_RIGHT",
                 "SOFT_WIPE_LEFT", "SOFT_WIPE_RIGHT"} and transition.edgeBlur > 0:
        # Mild directional horizontal blur around the moving edge.
        # This is a bounded spatial approximation, not optical-flow blur.
        blur_size = max(2, min(9, round(3 + transition.edgeBlur * 3)))
        enable = f"lt(t,{enter:.6f})+gte(t,{duration-leave:.6f})"
        graph += (
            f"{initial}avgblur=sizeX={blur_size}:sizeY=1:"
            f"enable='{enable}'[v3fx{idx}-directional];"
        )
        initial = f"[v3fx{idx}-directional]"
    if style in MASK_STYLES:
        graph += feather_mask_graph(
            initial,
            local_duration=duration,
            entry_seconds=enter,
            exit_seconds=leave,
            style=style,
            softness_px=transition.maskSoftnessPx,
            diagonal_slope=transition.maskTilt,
        ) + f",setpts=PTS-STARTPTS+({start:.6f})/TB{label}"
    else:
        is_faded = style != "HARD"
        graph += initial + _fade_filter(
            duration, enter, leave,
            enabled=is_faded, style=style, frame_rate=frame_rate,
            verified_face_match=(
                style in {"ZOOM_BRIDGE", "MATCH_MOTION"}
                and transition.editorialEvidence is not None
                and transition.editorialEvidence.incomingFocus is not None
            ),
        ) + f"setpts=PTS-STARTPTS+({start:.6f})/TB{label}"

    x_expr = "0"
    if style in {
        "SLIDE_LEFT", "SLIDE_RIGHT", "WHIP_LEFT", "WHIP_RIGHT",
        "SOFT_WIPE_LEFT", "SOFT_WIPE_RIGHT",
    }:
        direction = -1 if style.endswith("LEFT") else 1
        at_start = _ease(f"(t-{start:.6f})/{enter:.6f}")
        at_end = _ease(f"(t-{start+duration-leave:.6f})/{leave:.6f}")
        # "LEFT" means the foreground content travels right-to-left.
        # An animated fully-alpha reaction never exposes black background:
        # the uninterrupted parent source remains visible underneath.
        if direction < 0:
            x_expr = (
                f"if(lt(t,{start+enter:.6f}),"
                f"1080*(1-({at_start})),"
                f"if(gt(t,{start+duration-leave:.6f}),"
                f"-1080*({at_end}),0))"
            )
        else:
            x_expr = (
                f"if(lt(t,{start+enter:.6f}),"
                f"-1080*(1-({at_start})),"
                f"if(gt(t,{start+duration-leave:.6f}),"
                f"1080*({at_end}),0))"
            )
    return graph, x_expr


def parent_camera_finish(
    source_label: str,
    output_label: str,
    *,
    inserts: Sequence[tuple[float, float, V3ReactionTransition]],
    frame_rate: str = "24000/1001",
    width: int = 1080,
) -> str:
    """Pair parent-image travel with each incoming/outgoing reaction movement.

    A slide should NOT look like a cardboard panel moving over a frozen shot.
    The continuous original video zooms/pans in the corresponding direction,
    settles while the reaction plays, and returns as the reaction leaves.

    We crop from an overscanned *original* source image. Full-bleed 1080-square
    stays intact; even at the maximum 24px pan no black edges are introduced.
    """
    if width != 1080:
        raise ValueError("V3 motion overlay requires approved 1080-square canvas")
    zoom_terms: list[str] = []
    pan_terms: list[str] = []
    slides = {
        "SLIDE_LEFT": 1, "SLIDE_RIGHT": -1,
        "SOFT_WIPE_LEFT": 1, "SOFT_WIPE_RIGHT": -1,
    }
    for start, end, config in inserts:
        style = config.style
        if style not in slides and style not in {
            "ZOOM_BRIDGE", "MATCH_MOTION", "WHIP_LEFT", "WHIP_RIGHT",
        }:
            continue
        entry_time, exit_time = validate_timing(config, end - start, frame_rate)
        if style in slides:
            entering = _ease(f"(t-{start:.6f})/{entry_time:.6f}")
            departing = _ease(
                f"(t-{end-exit_time:.6f})/{exit_time:.6f}"
            )
            # Translation holds beneath the fully opaque reaction (no visible
            # pop) and eases back as the reaction reveals original footage.
            engagement = f"(({entering})*(1-({departing})))"
            # 1.05x guarantees 27px crop overscan even at maximum 24px shift.
            zoom_terms.append(f"0.050000*({engagement})")
            pan_terms.append(
                f"{slides[style] * config.parentShiftPx:.6f}"
                f"*({engagement})"
            )
        else:
            entering = _edge_pulse("t", start, entry_time)
            departing = _edge_pulse("t", end - exit_time, exit_time)
            zoom_terms.append(
                f"{config.parentPush-1:.6f}"
                f"*(({entering})+({departing}))"
            )
    if not zoom_terms:
        return f"{source_label}null{output_label}"
    zoom = "(1+" + "+".join(zoom_terms) + ")"
    pan = "+".join(pan_terms) if pan_terms else "0"
    x = f"max(0,min(iw-1080,(iw-1080)/2+({pan})))"
    return (
        f"{source_label}scale=w='ceil(iw*({zoom})/2)*2':"
        f"h='ceil(ih*({zoom})/2)*2':eval=frame,"
        f"crop=1080:1080:'{x}':'(ih-1080)/2',"
        f"setsar=1{output_label}"
    )
