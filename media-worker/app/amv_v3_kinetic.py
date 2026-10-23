"""Source-clocked, low-jitter AMV V3 kinetic captions.

V2 is intentionally separate. V3 preserves every verified dubbed source token;
it uses stable phrase geometry while revealing the constituent words on their
actual clocks. Animation durations are bounded to avoid one-frame jitter.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from pathlib import Path
from typing import Sequence

from .caption_renderer import (
    AMV_V2_MONT_FONT_NAME,
    AMV_V2_MONT_FONT_PATH,
    CaptionCue,
    _escape_ass_text,
    _format_ass_time,
    _require_amv_v2_montserrat,
    measure_text_width,
    normalize_caption_text,
)

CANVAS = (1080, 1080)
ANCHORS = {"UPPER": 420, "CENTER": 562, "LOWER": 740}
BASE_FONT = 57
MIN_FONT = 46
MAX_WIDTH = 810          # reserve outline, blur and 1.04 peak scale
MAX_WORDS = 3
MAX_GROUP_SPAN = 1.13
MAX_WORD_GAP = 0.39
MAX_SILENT_HOLD = 0.20

WHITE = "&H00F7F7F4&"
AMBER = "&H0037BDFF&"
ROSE = "&H007976F8&"
CYAN = "&H00E9DDB0&"
AMBER_WORDS = {
    "TOJI", "GOJO", "SATORU", "FUSHIGURO", "INFINITY",
    "LIMITLESS", "SORCERER", "STRONGEST", "IMPOSSIBLE",
    "CURSED", "ENERGY", "BARRIER", "ITADORI", "OZAWA",
}
ROSE_WORDS = {"DIE", "DEAD", "KILL", "KILLED"}
CYAN_WORDS = {"BLUE", "PURPLE"}


@dataclass(frozen=True)
class V3Word:
    text: str
    start: float  # source-local video seconds
    end: float
    verified: bool = True


@dataclass(frozen=True)
class V3Group:
    words: tuple[V3Word, ...]
    start: float
    end: float


def _color(token: str) -> str:
    key = re.sub(r"[^A-Z0-9]", "", token.upper())
    return ROSE if key in ROSE_WORDS else CYAN if key in CYAN_WORDS else AMBER if key in AMBER_WORDS else WHITE


def _metric(text: str, size: int) -> float:
    return float(measure_text_width(text, size, AMV_V2_MONT_FONT_PATH))


def _font_and_widths(words: tuple[V3Word, ...]) -> tuple[int, tuple[float, ...]]:
    displayed = [normalize_caption_text(w.text) for w in words]
    for size in range(BASE_FONT, MIN_FONT - 1, -1):
        widths = tuple(_metric(t, size) for t in displayed)
        # Explicit 11px space is kept constant per group, so newly arriving
        # words don't shift the preceding glyphs.
        if (sum(widths) + 11 * (len(widths) - 1)) * 1.045 <= MAX_WIDTH:
            return size, widths
    raise ValueError("V3 words cannot fit a single safe line")


def _make_groups(words: Sequence[V3Word]) -> list[V3Group]:
    if not words:
        return []
    ordered = sorted(words, key=lambda w: (w.start, w.end))
    groups: list[list[V3Word]] = []
    current: list[V3Word] = []
    for word in ordered:
        if not word.verified:
            raise ValueError("AMV V3 word animation requires verified dubbed source words")
        text = normalize_caption_text(word.text)
        if not text or word.end <= word.start or word.start < 0:
            raise ValueError("AMV V3 found an invalid source word clock or empty token")
        word = V3Word(text=text, start=word.start, end=word.end, verified=True)
        if current:
            last = current[-1]
            gap = word.start - last.end
            new_group = (
                len(current) >= MAX_WORDS
                or gap > MAX_WORD_GAP
                or word.end - current[0].start > MAX_GROUP_SPAN
                or re.search(r"[.!?]$", last.text) is not None
                or (re.search(r"[,;:]$", last.text) is not None and len(current) >= 2)
            )
            if not new_group:
                try:
                    _font_and_widths(tuple(current + [word]))
                except ValueError:
                    new_group = True
            if new_group:
                groups.append(current)
                current = []
        current.append(word)
        if re.search(r"[.!?]$", word.text):
            groups.append(current)
            current = []
    if current:
        groups.append(current)

    result = []
    for i, group in enumerate(groups):
        start = group[0].start
        speech_end = max(w.end for w in group)
        next_start = groups[i + 1][0].start if i + 1 < len(groups) else None
        end = speech_end + MAX_SILENT_HOLD
        if next_start is not None:
            end = min(end, next_start)
        if end <= start:
            end = speech_end
        if end > start:
            result.append(V3Group(tuple(group), start, end))
    return result


def _event_tags(
    x: int, y: int, size: int, duration_ms: int, *,
    halo: bool = False,
) -> str:
    # Limit opacity/scale transition to 2-4 output frames. A short two-phase
    # smooth settle avoids the aggressive 95→108→100 bounce in V3 r1.
    enter = min(108, max(38, int(duration_ms * 0.28)))
    settle = min(duration_ms, enter + 130)
    fade_in = min(80, max(0, duration_ms // 4))
    fade_out = min(78, max(0, duration_ms // 5))
    effect = (
        r"\an5"
        + fr"\pos({x},{y})\fs{size}"
        + r"\fscx97\fscy97"
        + fr"\t(0,{enter},\fscx104\fscy104)"
        + fr"\t({enter},{settle},\fscx100\fscy100)"
        + fr"\fad({fade_in},{fade_out})"
    )
    if halo:
        return effect + r"\1c&H00121922&\3c&H00121922&\bord4.2\shad0\blur3.1\alpha&H75&"
    return effect + r"\bord2.0\shad1.2\blur0.40"


def write_v3_word_track(
    words: Sequence[V3Word],
    output_path: Path,
    *,
    anchor: str = "CENTER",
    canvas_width: int = 1080,
    canvas_height: int = 1080,
) -> list[CaptionCue]:
    """Render words using exact source timestamps, never inferred phrase clocks.

    Return text/cues for independent QA. Group geometry is stable as successive
    words enter; ghost/halo layers never linger over the next sentence.
    """
    if (canvas_width, canvas_height) != CANVAS:
        raise ValueError("AMV V3 only supports full-bleed 1080-square")
    if anchor not in ANCHORS:
        raise ValueError("AMV V3 caption anchor must be UPPER, CENTER or LOWER")
    _require_amv_v2_montserrat()
    if not AMV_V2_MONT_FONT_PATH.exists():
        raise ValueError("AMV V3 needs approved Montserrat ExtraBold font")
    groups = _make_groups(words)
    if not groups:
        return []

    ass = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080",
        "PlayResY: 1080", "WrapStyle: 2",
        "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
    ]
    for name, primary, border, shadow in (
        ("V3Ghost", "&H00121922&", 4.2, 0),
        ("V3Word", WHITE, 2.0, 1),
    ):
        ass.append(
            f"Style: {name},{AMV_V2_MONT_FONT_NAME},{BASE_FONT},"
            f"{primary},&H00FFFFFF,&H00121922&,&H68000000,"
            f"-1,0,0,0,100,100,0,0,1,{border},{shadow},5,95,95,0,1"
        )
    ass += [
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    cues = []
    for group in groups:
        size, widths = _font_and_widths(group.words)
        full_width = sum(widths) + 11 * (len(widths) - 1)
        cursor = 540 - full_width / 2
        # Independently display only the current source words as they begin.
        # A 50ms threshold coalesces near-simultaneous arrivals into one
        # rendered frame at native 23.976 FPS, avoiding single-frame flicker.
        starts = []
        for i, word in enumerate(group.words):
            start = max(group.start, word.start)
            if i and start - starts[-1] < 0.052:
                start = starts[-1]
            starts.append(start)

        for index, word in enumerate(group.words):
            x = round(cursor + widths[index] / 2)
            cursor += widths[index] + 11
            begin = starts[index]
            # Each arrived word remains until this brief phrase finishes.
            ending = max(begin + 0.042, group.end)
            duration_ms = max(1, round((ending - begin) * 1000))
            name = _escape_ass_text(word.text)
            color = _color(word.text)
            for layer, style, halo in ((0, "V3Ghost", True), (1, "V3Word", False)):
                tags = _event_tags(x, ANCHORS[anchor] + (3 if halo else 0),
                                   size, duration_ms, halo=halo)
                if not halo:
                    tags += fr"\1c{color}"
                ass.append(
                    f"Dialogue: {layer},{_format_ass_time(begin)},"
                    f"{_format_ass_time(ending)},{style},,0,0,0,,"
                    + "{" + tags + "}" + name
                )
        cues.append(CaptionCue(
            " ".join(w.text for w in group.words), group.start, group.end,
        ))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(ass) + "\n", encoding="utf-8")
    return cues
