"""Opt-in source-aligned AMV V3 kinetic dialogue ASS track.

This writer is intentionally isolated from the locked AMV V2 output path.
Every source-aligned phrase is kept verbatim on its original cue clock.
"""
from __future__ import annotations

import re
from pathlib import Path

from .caption_renderer import (
    AMV_V2_MONT_FONT_NAME,
    AMV_V2_MONT_FONT_PATH,
    CaptionCue,
    _escape_ass_text,
    _format_ass_time,
    _require_amv_v2_montserrat,
    _wrap_caption_lines,
    measure_text_width,
    normalize_caption_text,
)

V3_FONT_SIZE = 58
V3_MIN_FONT_SIZE = 48
V3_MAX_RENDERED_WIDTH = 828
V3_CAPTION_CENTER = (540, 562)
V3_WHITE_ASS = "&H00F7F7F4&"
V3_AMBER_ASS = "&H0037BDFF&"  # BGR: #FFBD37
V3_RED_ASS = "&H007976F8&"    # BGR: #F87679
V3_CYAN_ASS = "&H00E9DDB0&"   # BGR: #B0DDE9

# Highlight original character/power words; NEVER invent or alter dubbed text.
# Editorial direction may add reviewed source-grounded categories in a later revision.
EMPHASIS_AMBER = frozenset({
    "TOJI", "GOJO", "SATORU", "FUSHIGURO", "INFINITY",
    "LIMITLESS", "SIX", "EYES", "BARRIER", "CURSED", "ENERGY",
    "IMPOSSIBLE", "STRONGEST", "SORCERER", "KILLER",
})
EMPHASIS_RED = frozenset({"DIE", "DEAD", "KILL", "KILLED"})
EMPHASIS_CYAN = frozenset({"BLUE", "PURPLE", "RED"})


def _word_color(word: str) -> str:
    normalized = re.sub(r"[^A-Z0-9]", "", word.upper())
    if normalized in EMPHASIS_RED:
        return V3_RED_ASS
    if normalized in EMPHASIS_CYAN:
        return V3_CYAN_ASS
    if normalized in EMPHASIS_AMBER:
        return V3_AMBER_ASS
    return V3_WHITE_ASS


def _fit_caption(text: str) -> tuple[int, str]:
    """Fit at peak kinetic scale inside the native-square safe region."""
    for size in range(V3_FONT_SIZE, V3_MIN_FONT_SIZE - 1, -2):
        # Width guard includes ~9% peak animation and 2 layer outlines.
        width_budget = min(V3_MAX_RENDERED_WIDTH, int(868 / 1.09))
        wrapped = _wrap_caption_lines(
            text, size, max_width_pixels=width_budget,
            font_path=AMV_V2_MONT_FONT_PATH, max_lines=2,
        )
        lines = wrapped.split(r"\N")
        if len(lines) <= 2 and all(
            measure_text_width(line, size, AMV_V2_MONT_FONT_PATH) * 1.09
            <= 868 for line in lines
        ):
            return size, wrapped
    raise ValueError("AMV V3 caption cannot fit two lines with safe 1080-square margins")


def _styled_words(wrapped: str) -> str:
    """One ASS color span per exact source word, preserving line breaks."""
    result = []
    for index, line in enumerate(wrapped.split(r"\N")):
        if index:
            result.append(r"\N")
        for j, word in enumerate(line.split()):
            if j:
                result.append(" ")
            escaped = _escape_ass_text(word)
            result.append(r"{\1c" + _word_color(word) + "}" + escaped)
    return "".join(result)


def write_amv_v3_source_dialogue_ass(
    cues: list[CaptionCue],
    output_path: Path,
    preserve_timing: bool = False,
    canvas_width: int = 1080,
    canvas_height: int = 1080,
) -> list[CaptionCue]:
    """Emit deterministic two-layer kinetic captions with no text rewrites.

    Source word timestamps and phrase starts/ends are inherited from the
    existing authoritative alignment stage; editor does not infer new clocks.
    """
    if (canvas_width, canvas_height) != (1080, 1080):
        raise ValueError("AMV V3 requires native 1080x1080 square")
    _require_amv_v2_montserrat()
    if not AMV_V2_MONT_FONT_PATH.exists():
        raise ValueError("AMV V3 requires the installed Montserrat ExtraBold face")

    normalized = []
    for cue in cues:
        text = normalize_caption_text(cue.text)
        if not text or cue.end_seconds <= cue.start_seconds:
            continue
        if re.fullmatch(r"\[[^]]+\]|\([^)]*\)", text):
            continue
        if not preserve_timing:
            # Legacy unaligned subtitles must not be visually advertised as
            # precisely source-aligned V3 captions.
            raise ValueError("AMV V3 requires explicitly verified native word clocks")
        normalized.append(CaptionCue(text, cue.start_seconds, cue.end_seconds))
    if not normalized:
        return []

    lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080",
        "PlayResY: 1080", "WrapStyle: 2",
        "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
    ]
    for name, color, outline, shadow in (
        ("V3SoftHalo", "&H900B1017&", 6, 0),
        ("V3Kinetic", V3_WHITE_ASS, 2, 1),
    ):
        lines.append(
            f"Style: {name},{AMV_V2_MONT_FONT_NAME},{V3_FONT_SIZE},"
            f"{color},&H00FFFFFF,&H00121620,&H68000000,"
            f"-1,0,0,0,100,100,1,0,1,{outline},{shadow},5,95,95,0,1"
        )
    lines.extend([
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ])

    for cue in normalized:
        size, wrapped = _fit_caption(cue.text)
        start = _format_ass_time(cue.start_seconds)
        end = _format_ass_time(cue.end_seconds)
        duration_ms = max(1, int(round((cue.end_seconds - cue.start_seconds) * 1000)))
        fade_ms = min(95, max(0, int(duration_ms * 0.16)))
        pop_ms = min(125, max(35, int(duration_ms * 0.30)))
        settle_ms = min(duration_ms, pop_ms + 170)
        # Scale transforms are finite. No abrupt giant font or global video speed changes.
        motion = (
            r"\fscx95\fscy95"
            + f"\\t(0,{pop_ms},\\fscx108\\fscy108)"
            + f"\\t({pop_ms},{settle_ms},\\fscx100\\fscy100)"
            + f"\\fad({fade_ms},{fade_ms})"
        )
        x, y = V3_CAPTION_CENTER
        background = _escape_ass_text(wrapped, preserve_line_break=True)
        lines.append(
            f"Dialogue: 0,{start},{end},V3SoftHalo,,0,0,0,,"
            r"{\an5"
            + f"\\pos({x},{y + 3})\\fs{size}{motion}"
            + r"\1c&H00131723&\3c&H00131723&\blur4.2\alpha&H70&}"
            + background
        )
        lines.append(
            f"Dialogue: 1,{start},{end},V3Kinetic,,0,0,0,,"
            r"{\an5"
            + f"\\pos({x},{y})\\fs{size}{motion}"
            + r"\bord2.2\shad1.3\blur0.35}"
            + _styled_words(wrapped)
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return normalized
