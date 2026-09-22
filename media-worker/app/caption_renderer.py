from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1920
CAPTION_POSITION_X = CANVAS_WIDTH // 2
CAPTION_POSITION_Y = 800

MAX_WORDS_PER_PHRASE = 4
MAX_CHARACTERS_PER_PHRASE = 26


@dataclass(frozen=True)
class CaptionCue:
    text: str
    start_seconds: float
    end_seconds: float


@dataclass(frozen=True)
class CaptionStyle:
    font_size: int
    primary_colour: str
    outline_size: int
    shadow_size: int


_CAPTION_STYLES = {
    "NORMAL": CaptionStyle(
        font_size=78,
        primary_colour="&H00FFFFFF",
        outline_size=5,
        shadow_size=1,
    ),
    "EMPHASIS": CaptionStyle(
        font_size=88,
        primary_colour="&H0000FFFF",
        outline_size=6,
        shadow_size=1,
    ),
    "QUESTION": CaptionStyle(
        font_size=82,
        primary_colour="&H0000FFFF",
        outline_size=6,
        shadow_size=1,
    ),
}


def normalize_caption_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def split_caption_phrases(
    text: str,
    max_words: int = MAX_WORDS_PER_PHRASE,
    max_characters: int = MAX_CHARACTERS_PER_PHRASE,
) -> list[str]:
    """
    Split narration into short display phrases.

    The renderer intentionally keeps this deterministic. AI decides what is
    said; application code decides how that narration is broken into readable
    on-screen beats.
    """
    normalized = normalize_caption_text(text)

    if not normalized:
        return []

    words = normalized.split(" ")
    phrases: list[str] = []
    current: list[str] = []

    for word in words:
        candidate = " ".join([*current, word])
        exceeds_word_limit = len(current) >= max_words
        exceeds_character_limit = (
            bool(current)
            and len(candidate) > max_characters
        )

        if exceeds_word_limit or exceeds_character_limit:
            phrases.append(" ".join(current))
            current = [word]
        else:
            current.append(word)

        if current and _ends_natural_phrase(current[-1]):
            phrases.append(" ".join(current))
            current = []

    if current:
        phrases.append(" ".join(current))

    return [phrase for phrase in phrases if phrase]


def build_caption_cues(
    text: str,
    duration_seconds: float,
    phrase_timing: bool,
) -> list[CaptionCue]:
    if duration_seconds <= 0:
        raise ValueError("Caption duration must be positive")

    normalized = normalize_caption_text(text)

    if not normalized:
        return []

    if not phrase_timing:
        return [
            CaptionCue(
                text=normalized,
                start_seconds=0.0,
                end_seconds=duration_seconds,
            )
        ]

    phrases = split_caption_phrases(normalized)

    if not phrases:
        return []

    weights = [_phrase_weight(phrase) for phrase in phrases]
    total_weight = sum(weights)

    cues: list[CaptionCue] = []
    cursor = 0.0

    for index, (phrase, weight) in enumerate(
        zip(phrases, weights, strict=True)
    ):
        if index == len(phrases) - 1:
            end = duration_seconds
        else:
            end = cursor + (
                duration_seconds * weight / total_weight
            )

        cues.append(
            CaptionCue(
                text=phrase,
                start_seconds=cursor,
                end_seconds=end,
            )
        )

        cursor = end

    return cues


def write_caption_ass(
    caption_text: str,
    duration_seconds: float,
    caption_style: str,
    phrase_timing: bool,
    output_path: Path,
) -> list[CaptionCue]:
    cues = build_caption_cues(
        caption_text,
        duration_seconds,
        phrase_timing,
    )

    if not cues:
        raise ValueError("Caption text produced no caption cues")

    style = _CAPTION_STYLES.get(
        (caption_style or "NORMAL").upper(),
        _CAPTION_STYLES["NORMAL"],
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {CANVAS_WIDTH}",
        f"PlayResY: {CANVAS_HEIGHT}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "YCbCr Matrix: TV.709",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, "
            "SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, "
            "Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding"
        ),
        (
            "Style: Primary,DejaVu Sans,"
            f"{style.font_size},"
            f"{style.primary_colour},"
            "&H00FFFFFF,&H00000000,&H64000000,"
            "-1,0,0,0,100,100,0,0,1,"
            f"{style.outline_size},{style.shadow_size},"
            "5,90,90,0,1"
        ),
        "",
        "[Events]",
        (
            "Format: Layer, Start, End, Style, Name, MarginL, "
            "MarginR, MarginV, Effect, Text"
        ),
    ]

    for cue in cues:
        display_text = _escape_ass_text(
            cue.text.upper()
        )

        positioned_text = (
            "{\\an5"
            f"\\pos({CAPTION_POSITION_X},{CAPTION_POSITION_Y})"
            "}"
            f"{display_text}"
        )

        lines.append(
            "Dialogue: 0,"
            f"{_format_ass_time(cue.start_seconds)},"
            f"{_format_ass_time(cue.end_seconds)},"
            "Primary,,0,0,0,,"
            f"{positioned_text}"
        )

    output_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    return cues


def escape_ffmpeg_filter_path(path: Path) -> str:
    """
    Escape the small set of characters that FFmpeg's filter parser treats as
    structural when a file path is supplied as a filter argument.
    """
    return (
        path.as_posix()
        .replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace(",", "\\,")
        .replace("[", "\\[")
        .replace("]", "\\]")
    )


def _ends_natural_phrase(word: str) -> bool:
    return bool(re.search(r"[.!?;:]$", word))


def _phrase_weight(phrase: str) -> float:
    words = phrase.split()

    # Character-weighting is a deterministic approximation until the worker
    # has true word-level TTS alignment. A small per-word floor prevents short
    # words from flashing too quickly.
    return sum(
        max(2.0, float(len(re.sub(r"\W", "", word))))
        for word in words
    )


def _format_ass_time(seconds: float) -> str:
    total_centiseconds = max(
        0,
        int(round(seconds * 100)),
    )

    hours, remainder = divmod(
        total_centiseconds,
        360_000,
    )
    minutes, remainder = divmod(
        remainder,
        6_000,
    )
    whole_seconds, centiseconds = divmod(
        remainder,
        100,
    )

    return (
        f"{hours}:{minutes:02d}:"
        f"{whole_seconds:02d}.{centiseconds:02d}"
    )


def _escape_ass_text(text: str) -> str:
    return (
        text
        .replace("\\", r"\\")
        .replace("{", r"\{")
        .replace("}", r"\}")
        .replace("\n", r"\N")
    )
