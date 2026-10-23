from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

from app.speech_timing import (
    active_offset_to_wall_time,
    detect_speech_intervals,
    locate_active_offset,
    total_active_duration,
)


CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1920
CAPTION_POSITION_X = CANVAS_WIDTH // 2
CAPTION_POSITION_Y = 1100
CAPTION_SAFE_MARGIN_X = 140
CAPTION_MAX_WIDTH = CANVAS_WIDTH - (CAPTION_SAFE_MARGIN_X * 2)
MAX_WORDS_PER_PHRASE = 3
CAPTION_MIN_DWELL_SECONDS = {
    "NORMAL": 0.65,
    "EMPHASIS": 0.75,
    "IMPACT": 0.85,
    "RECEIPT": 0.85,
    "QUESTION": 0.90,
}
CAPTION_MAX_MERGE_GAP_SECONDS = 0.40
CAPTION_MAX_MERGED_WORDS = 4
CAPTION_MAX_LINES = 2
# Native-square Shorts keep original faces and action clear in the central area.
SQUARE_CANVAS = (1080, 1080)
SQUARE_CREATOR_POSITION_Y = 826
SQUARE_SOURCE_POSITION_Y = 960
SQUARE_CREATOR_FONT_MAX = {
    "NORMAL": 50,
    "EMPHASIS": 54,
    "IMPACT": 58,
    "RECEIPT": 52,
    "QUESTION": 54,
}
SQUARE_CREATOR_FONT_MIN = {key: size - 8 for key, size in SQUARE_CREATOR_FONT_MAX.items()}
SQUARE_SOURCE_DIALOGUE_FONT_SIZE = 42
CAPTION_MIN_FONT_SIZE = {
    "NORMAL": 60,
    "EMPHASIS": 64,
    "IMPACT": 68,
    "RECEIPT": 64,
    "QUESTION": 66,
}
FONT_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
CONDENSED_FONT_PATH = Path(
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
)
# Installed by fonts-montserrat in the media-worker Dockerfile (SIL OFL 1.1).
# Deliberately opt-in: unchanged V1 source and creator captions use DejaVu.
AMV_V2_MONT_FONT_PATH = Path(
    "/usr/share/fonts/opentype/montserrat/Montserrat-ExtraBold.otf"
)
AMV_V2_MONT_FONT_NAME = "Montserrat ExtraBold"
AMV_V2_FREDOKA_FONT_PATH = Path("/usr/local/share/fonts/truetype/fredoka/Fredoka-Bold.ttf")
AMV_V2_FREDOKA_FONT_NAME = "Fredoka"


@lru_cache(maxsize=1)
def _require_amv_v2_montserrat() -> None:
    if not AMV_V2_MONT_FONT_PATH.is_file():
        raise RuntimeError(
            f"AMV V2 caption font missing: {AMV_V2_MONT_FONT_PATH}"
        )
    # ASS/libass resolves family names through fontconfig, not PIL font paths.
    # Abort rather than silently substitute an unrelated font in a video.
    resolved = subprocess.run(
        ["fc-match", "-f", "%{file}", AMV_V2_MONT_FONT_NAME],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    if Path(resolved).name != AMV_V2_MONT_FONT_PATH.name:
        raise RuntimeError(
            "AMV V2 libass/fontconfig would substitute a font: "
            f"{AMV_V2_MONT_FONT_NAME} resolved to {resolved}"
        )


@lru_cache(maxsize=1)
def _require_amv_v2_fredoka() -> None:
    if not AMV_V2_FREDOKA_FONT_PATH.is_file():
        raise RuntimeError(f"AMV V2 Fredoka Bold missing: {AMV_V2_FREDOKA_FONT_PATH}")
    resolved = subprocess.run(
        ["fc-match", "-f", "%{file}", "Fredoka:style=Bold"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    if Path(resolved).name != AMV_V2_FREDOKA_FONT_PATH.name:
        raise RuntimeError(f"AMV V2 Fredoka Bold substituted by {resolved}")


@dataclass(frozen=True)
class CaptionCue:
    text: str
    start_seconds: float
    end_seconds: float


@dataclass(frozen=True)
class CaptionStyle:
    font_name: str
    font_path: Path
    font_size: int
    primary_colour: str
    outline_size: int
    shadow_size: int


_CAPTION_STYLES = {
    "NORMAL": CaptionStyle(
        "DejaVu Sans", FONT_PATH, 72, "&H0000A5FF", 5, 1
    ),
    "EMPHASIS": CaptionStyle(
        "DejaVu Sans", FONT_PATH, 78, "&H0000A5FF", 6, 1
    ),
    "IMPACT": CaptionStyle(
        "DejaVu Sans Condensed", CONDENSED_FONT_PATH, 88, "&H0000A5FF", 7, 1
    ),
    "RECEIPT": CaptionStyle(
        "DejaVu Sans Condensed", CONDENSED_FONT_PATH, 80, "&H0000A5FF", 6, 1
    ),
    "QUESTION": CaptionStyle(
        "DejaVu Sans Condensed", CONDENSED_FONT_PATH, 82, "&H0000A5FF", 6, 1
    ),
}


def normalize_caption_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


@lru_cache(maxsize=32)
def _font_for_size(
    font_size: int,
    font_path: str = str(FONT_PATH),
) -> ImageFont.FreeTypeFont:
    resolved_font_path = Path(font_path)
    if not resolved_font_path.exists():
        raise RuntimeError(f"Caption font not found: {resolved_font_path}")
    return ImageFont.truetype(str(resolved_font_path), font_size)


def measure_text_width(
    text: str,
    font_size: int,
    font_path: Path = FONT_PATH,
) -> int:
    font = _font_for_size(font_size, str(font_path))
    left, _, right, _ = font.getbbox(text)
    return max(0, right - left)


def split_caption_phrases(
    text: str,
    max_words: int = MAX_WORDS_PER_PHRASE,
    max_width_pixels: int = CAPTION_MAX_WIDTH,
    font_size: int = _CAPTION_STYLES["NORMAL"].font_size,
    font_path: Path = FONT_PATH,
) -> list[str]:
    """Split narration into deterministic, screen-safe phrase chunks."""
    normalized = normalize_caption_text(text)
    if not normalized:
        return []

    words = normalized.split(" ")
    phrases: list[str] = []
    current: list[str] = []

    for word in words:
        candidate_words = [*current, word]
        candidate = " ".join(candidate_words)
        exceeds_word_limit = len(candidate_words) > max_words
        exceeds_width = bool(current) and measure_text_width(
            candidate.upper(), font_size, font_path
        ) > max_width_pixels

        if exceeds_word_limit or exceeds_width:
            phrases.append(" ".join(current))
            current = [word]
        else:
            current = candidate_words

        if current and _ends_natural_phrase(current[-1]):
            phrases.append(" ".join(current))
            current = []

    if current:
        phrases.append(" ".join(current))

    return [phrase for phrase in phrases if phrase]



def _truncate_to_width(
    text: str,
    font_size: int,
    max_width_pixels: int,
    font_path: Path = FONT_PATH,
) -> str:
    """Keep pathological single-token ASR captions inside the safe area.

    This is display-only truncation. It does not alter WhisperX transcript data.
    """
    if measure_text_width(text, font_size, font_path) <= max_width_pixels:
        return text

    ellipsis = "…"
    low, high = 1, len(text)
    best = ellipsis
    while low <= high:
        middle = (low + high) // 2
        candidate = text[:middle].rstrip("-") + ellipsis
        if measure_text_width(candidate, font_size, font_path) <= max_width_pixels:
            best = candidate
            low = middle + 1
        else:
            high = middle - 1
    return best

def _wrap_caption_lines(
    phrase: str,
    font_size: int,
    max_width_pixels: int = CAPTION_MAX_WIDTH,
    font_path: Path = FONT_PATH,
    max_lines: int = CAPTION_MAX_LINES,
) -> str:
    """Wrap a caption into screen-safe lines without horizontal overflow.

    Anti-blink timing may merge adjacent speech chunks. The old two-line
    balancer could return the original unwrapped phrase when no two-line split
    fit, which allowed long merged captions to escape the 9:16 safe area.
    This greedy wrapper always keeps each rendered line within the configured
    pixel width and supports up to three centered lines.
    """
    upper = phrase.upper()
    words = upper.split()
    if not words:
        return ""

    lines: list[str] = []
    current: list[str] = []

    for raw_word in words:
        word = raw_word
        if measure_text_width(word, font_size, font_path) > max_width_pixels:
            hyphen_parts = word.split("-")
            can_wrap_hyphenated_token = (
                2 <= len(hyphen_parts) <= 3
                and all(hyphen_parts)
            )
            if can_wrap_hyphenated_token:
                wrapped_parts = [
                    f"{part}-"
                    for part in hyphen_parts[:-1]
                ] + [hyphen_parts[-1]]
                can_wrap_hyphenated_token = all(
                    measure_text_width(
                        part,
                        font_size,
                        font_path,
                    ) <= max_width_pixels
                    for part in wrapped_parts
                )

            if can_wrap_hyphenated_token:
                if current:
                    lines.append(" ".join(current))
                    current = []
                lines.extend(wrapped_parts[:-1])
                current = [wrapped_parts[-1]]
                continue

            word = _truncate_to_width(
                word,
                font_size,
                max_width_pixels,
                font_path,
            )

        candidate = " ".join([*current, word])
        if (
            current
            and measure_text_width(
                candidate,
                font_size,
                font_path,
            ) > max_width_pixels
        ):
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)

    if current:
        lines.append(" ".join(current))

    if len(lines) <= max_lines:
        return r"\N".join(lines)

    # This should be rare because timing stabilization caps merged captions at
    # six words. Preserve all spoken words by folding overflow words into the
    # final line only while that line remains width-safe; otherwise keep the
    # additional safe line rather than emitting one horizontally clipped line.
    return r"\N".join(lines)



def stabilize_caption_cues(
    cues: list[CaptionCue],
    duration_seconds: float,
    caption_style: str,
) -> list[CaptionCue]:
    """Keep narration captions readable instead of flashing between micro-pauses.

    Speech-aware timing can produce tiny caption fragments around short Kokoro
    pauses. Merge adjacent short cues only when the combined phrase stays small,
    otherwise hold the short cue up to the style's minimum dwell without
    overlapping the next caption.
    """
    if not cues:
        return []

    style_key = (caption_style or "NORMAL").upper()
    min_dwell = CAPTION_MIN_DWELL_SECONDS.get(
        style_key,
        CAPTION_MIN_DWELL_SECONDS["NORMAL"],
    )

    work = list(cues)
    stabilized: list[CaptionCue] = []
    index = 0

    while index < len(work):
        current = work[index]
        current_duration = current.end_seconds - current.start_seconds

        if current_duration >= min_dwell:
            stabilized.append(current)
            index += 1
            continue

        if index + 1 < len(work):
            following = work[index + 1]
            gap = max(
                0.0,
                following.start_seconds - current.end_seconds,
            )
            merged_text = f"{current.text} {following.text}".strip()
            merged_word_count = len(merged_text.split())

            if (
                gap <= CAPTION_MAX_MERGE_GAP_SECONDS
                and merged_word_count <= CAPTION_MAX_MERGED_WORDS
            ):
                work[index + 1] = CaptionCue(
                    text=merged_text,
                    start_seconds=current.start_seconds,
                    end_seconds=following.end_seconds,
                )
                index += 1
                continue

            held_end = min(
                duration_seconds,
                current.start_seconds + min_dwell,
                following.start_seconds,
            )
            stabilized.append(
                CaptionCue(
                    text=current.text,
                    start_seconds=current.start_seconds,
                    end_seconds=max(current.end_seconds, held_end),
                )
            )
            index += 1
            continue

        stabilized.append(
            CaptionCue(
                text=current.text,
                start_seconds=current.start_seconds,
                end_seconds=min(
                    duration_seconds,
                    max(
                        current.end_seconds,
                        current.start_seconds + min_dwell,
                    ),
                ),
            )
        )
        index += 1

    return [
        cue
        for cue in stabilized
        if cue.end_seconds > cue.start_seconds
    ]


def _wrapped_line_count(
    phrase: str,
    font_size: int,
    max_width_pixels: int,
    font_path: Path,
) -> int:
    wrapped = _wrap_caption_lines(
        phrase,
        font_size,
        max_width_pixels=max_width_pixels,
        font_path=font_path,
        max_lines=CAPTION_MAX_LINES,
    )
    if not wrapped:
        return 0
    return len(wrapped.split(r"\N"))


def _resolved_caption_font_size(
    cues: list[CaptionCue],
    caption_style: str,
    *,
    max_font_size: int | None = None,
    min_font_size: int | None = None,
    max_width_pixels: int = CAPTION_MAX_WIDTH,
) -> int:
    """Choose the largest style-appropriate size that keeps every cue <=2 lines."""
    style_key = (caption_style or "NORMAL").upper()
    style = _CAPTION_STYLES.get(style_key, _CAPTION_STYLES["NORMAL"])
    min_size = CAPTION_MIN_FONT_SIZE.get(
        style_key,
        CAPTION_MIN_FONT_SIZE["NORMAL"],
    )

    font_ceiling = style.font_size if max_font_size is None else max_font_size
    if min_font_size is not None:
        min_size = min_font_size
    if min_size > font_ceiling:
        raise ValueError("Caption minimum size exceeds maximum size")
    for font_size in range(font_ceiling, min_size - 1, -2):
        if all(
            _wrapped_line_count(
                cue.text,
                font_size,
                max_width_pixels,
                style.font_path,
            ) <= CAPTION_MAX_LINES
            for cue in cues
        ):
            return font_size

    return min_size


def build_caption_cues(
    text: str,
    duration_seconds: float,
    phrase_timing: bool,
    caption_style: str = "NORMAL",
) -> list[CaptionCue]:
    if duration_seconds <= 0:
        raise ValueError("Caption duration must be positive")

    normalized = normalize_caption_text(text)
    if not normalized:
        return []

    if not phrase_timing:
        return [CaptionCue(normalized, 0.0, duration_seconds)]

    style = _CAPTION_STYLES.get(
        (caption_style or "NORMAL").upper(), _CAPTION_STYLES["NORMAL"]
    )
    phrases = split_caption_phrases(
        normalized,
        font_size=style.font_size,
        font_path=style.font_path,
    )
    if not phrases:
        return []

    weights = [_phrase_weight(phrase) for phrase in phrases]
    total_weight = sum(weights)
    cues: list[CaptionCue] = []
    cursor = 0.0

    for index, (phrase, weight) in enumerate(zip(phrases, weights, strict=True)):
        end = (
            duration_seconds
            if index == len(phrases) - 1
            else cursor + (duration_seconds * weight / total_weight)
        )
        cues.append(CaptionCue(phrase, cursor, end))
        cursor = end

    return cues


def build_speech_aware_caption_cues(
    text: str,
    duration_seconds: float,
    caption_style: str,
    timing_audio_path: Path,
) -> list[CaptionCue]:
    """Build phrase cues against actual spoken regions in the final narration WAV.

    The narration text is already known, so we do not need ASR here. We detect
    real pauses in the final (possibly 1.5x) audio and allocate caption phrase
    weight only across voiced time. This prevents captions from drifting through
    Kokoro pauses while keeping timing deterministic and dependency-light.
    """
    normalized = normalize_caption_text(text)
    if not normalized:
        return []

    style = _CAPTION_STYLES.get(
        (caption_style or "NORMAL").upper(), _CAPTION_STYLES["NORMAL"]
    )
    phrases = split_caption_phrases(
        normalized,
        font_size=style.font_size,
        font_path=style.font_path,
    )
    if not phrases:
        return []

    intervals = detect_speech_intervals(timing_audio_path)
    active_duration = total_active_duration(intervals)
    if not intervals or active_duration <= 0:
        return build_caption_cues(
            normalized,
            duration_seconds,
            True,
            caption_style,
        )

    weights = [_phrase_weight(phrase) for phrase in phrases]
    total_weight = sum(weights)
    cues: list[CaptionCue] = []
    active_cursor = 0.0

    for index, (phrase, weight) in enumerate(zip(phrases, weights, strict=True)):
        active_end = (
            active_duration
            if index == len(phrases) - 1
            else active_cursor + (active_duration * weight / total_weight)
        )
        start_interval_index, start = locate_active_offset(
            intervals,
            active_cursor,
            prefer_next_interval_at_boundary=True,
        )
        end_interval_index, end = locate_active_offset(
            intervals,
            active_end,
            prefer_next_interval_at_boundary=False,
        )

        # Never keep a caption visible through a real TTS pause. If a weighted
        # phrase would cross into another voiced interval, end it at the edge
        # of the current spoken region. The following phrase resumes when
        # speech resumes.
        if end_interval_index != start_interval_index:
            end = intervals[start_interval_index].end_seconds

        end = min(duration_seconds, max(start + 0.04, end))
        cues.append(CaptionCue(phrase, start, end))
        active_cursor = active_end

    return cues


def _caption_canvas_scale(
    canvas_width: int,
    canvas_height: int,
) -> float:
    if canvas_width <= 0 or canvas_height <= 0:
        raise ValueError("Caption canvas dimensions must be positive")

    scale_x = float(canvas_width) / float(CANVAS_WIDTH)
    scale_y = float(canvas_height) / float(CANVAS_HEIGHT)
    # Source-aligned captions for native-square Shorts must be positioned
    # explicitly for the 1:1 canvas, not rendered at 9:16 y positions and
    # cropped later. All existing 9:16 (including 4K) scaling is unchanged.
    if canvas_width == 1080 and canvas_height == 1080:
        return 1.0
    if abs(scale_x - scale_y) > 1e-6:
        raise ValueError(
            "Caption canvas must preserve the 9:16 baseline aspect ratio "
            "or be the approved 1080x1080 native square"
        )
    return scale_x


def _scaled_caption_metric(value: float, scale: float) -> int:
    return max(1, int(round(float(value) * scale)))


def write_caption_ass_cues(
    cues: list[CaptionCue],
    caption_style: str,
    output_path: Path,
    canvas_width: int = CANVAS_WIDTH,
    canvas_height: int = CANVAS_HEIGHT,
) -> list[CaptionCue]:
    """Write already-timed narration cues without re-inferring timing."""
    if not cues:
        raise ValueError("Caption cues cannot be empty")

    style = _CAPTION_STYLES.get(
        (caption_style or "NORMAL").upper(),
        _CAPTION_STYLES["NORMAL"],
    )
    is_square = (canvas_width, canvas_height) == SQUARE_CANVAS
    style_key = (caption_style or "NORMAL").upper()
    render_font_size = _resolved_caption_font_size(
        cues,
        caption_style,
        max_font_size=SQUARE_CREATOR_FONT_MAX.get(style_key, 50) if is_square else None,
        min_font_size=SQUARE_CREATOR_FONT_MIN.get(style_key, 42) if is_square else None,
    )
    canvas_scale = _caption_canvas_scale(
        canvas_width,
        canvas_height,
    )
    scaled_font_size = _scaled_caption_metric(
        render_font_size,
        canvas_scale,
    )
    scaled_outline = _scaled_caption_metric(
        min(style.outline_size, 4) if is_square else style.outline_size,
        canvas_scale,
    )
    scaled_shadow = _scaled_caption_metric(
        style.shadow_size,
        canvas_scale,
    )
    scaled_safe_margin = _scaled_caption_metric(
        CAPTION_SAFE_MARGIN_X,
        canvas_scale,
    )
    scaled_position_x = int(round(CAPTION_POSITION_X * canvas_scale))
    scaled_position_y = (
        SQUARE_CREATOR_POSITION_Y if is_square
        else int(round(CAPTION_POSITION_Y * canvas_scale))
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {canvas_width}",
        f"PlayResY: {canvas_height}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "YCbCr Matrix: TV.709",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
            "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding"
        ),
        (
            f"Style: Primary,{style.font_name},"
            f"{scaled_font_size},{style.primary_colour},"
            "&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,"
            f"{scaled_outline},{scaled_shadow},5,"
            f"{scaled_safe_margin},{scaled_safe_margin},0,1"
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    for cue in cues:
        display_text = _wrap_caption_lines(
            cue.text,
            render_font_size,
            font_path=style.font_path,
            max_lines=CAPTION_MAX_LINES,
        )
        display_text = _escape_ass_text(
            display_text,
            preserve_line_break=True,
        )
        positioned_text = (
            "{\\an5"
            f"\\pos({scaled_position_x},{scaled_position_y})"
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


def write_caption_ass(
    caption_text: str,
    duration_seconds: float,
    caption_style: str,
    phrase_timing: bool,
    output_path: Path,
    timing_audio_path: Path | None = None,
    canvas_width: int = CANVAS_WIDTH,
    canvas_height: int = CANVAS_HEIGHT,
) -> list[CaptionCue]:
    if phrase_timing and timing_audio_path is not None:
        cues = build_speech_aware_caption_cues(
            caption_text,
            duration_seconds,
            caption_style,
            timing_audio_path,
        )
    else:
        cues = build_caption_cues(
            caption_text,
            duration_seconds,
            phrase_timing,
            caption_style,
        )

    if not cues:
        raise ValueError("Caption text produced no caption cues")

    if phrase_timing:
        cues = stabilize_caption_cues(
            cues,
            duration_seconds,
            caption_style,
        )

    return write_caption_ass_cues(
        cues,
        caption_style,
        output_path,
        canvas_width=canvas_width,
        canvas_height=canvas_height,
    )



def escape_ffmpeg_filter_path(path: Path) -> str:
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
    return sum(
        max(2.0, float(len(re.sub(r"\W", "", word))))
        for word in phrase.split()
    )


def _format_ass_time(seconds: float) -> str:
    total_centiseconds = max(0, int(round(seconds * 100)))
    hours, remainder = divmod(total_centiseconds, 360_000)
    minutes, remainder = divmod(remainder, 6_000)
    whole_seconds, centiseconds = divmod(remainder, 100)
    return f"{hours}:{minutes:02d}:{whole_seconds:02d}.{centiseconds:02d}"


def _escape_ass_text(text: str, preserve_line_break: bool = False) -> str:
    placeholder = "__ASS_LINE_BREAK__"
    if preserve_line_break:
        text = text.replace(r"\N", placeholder)
    escaped = (
        text.replace("\\", r"\\")
        .replace("{", r"\{")
        .replace("}", r"\}")
        .replace("\n", r"\N")
    )
    if preserve_line_break:
        escaped = escaped.replace(placeholder, r"\N")
    return escaped

SOURCE_DIALOGUE_POSITION_X = CANVAS_WIDTH // 2
SOURCE_DIALOGUE_POSITION_Y = 1420
SOURCE_DIALOGUE_SAFE_MARGIN_X = 110
SOURCE_DIALOGUE_MAX_WIDTH = CANVAS_WIDTH - (SOURCE_DIALOGUE_SAFE_MARGIN_X * 2)
SOURCE_DIALOGUE_FONT_SIZE = 54
SOURCE_DIALOGUE_MAX_WORDS = 4


def write_source_dialogue_ass(
    cues: list[CaptionCue],
    output_path: Path,
    preserve_timing: bool = False,
    canvas_width: int = CANVAS_WIDTH,
    canvas_height: int = CANVAS_HEIGHT,
    style_preset: str = "DEFAULT",
) -> list[CaptionCue]:
    """Write lower-third phrase captions for dubbed source dialogue.

    Input cue times must already be relative to the rendered PLAY_SOURCE clip.
    Each subtitle cue is split into short phrase chunks so the source dialogue
    visually matches the Shorts editing language without re-timing the audio.
    """
    is_square = (canvas_width, canvas_height) == SQUARE_CANVAS
    style_preset = (style_preset or "DEFAULT").upper()
    if style_preset == "AMV_V3_KINETIC_EMPHASIS":
        from .amv_v3_caption import write_amv_v3_source_dialogue_ass
        return write_amv_v3_source_dialogue_ass(
            cues, output_path, preserve_timing=preserve_timing,
            canvas_width=canvas_width, canvas_height=canvas_height,
        )
    if style_preset not in {"DEFAULT", "AMV_V2_KINETIC_CENTER", "AMV_V2_FREDOKA_GLOW"}:
        raise ValueError(f"Unsupported source-dialogue caption preset: {style_preset}")
    amv_v2 = style_preset == "AMV_V2_KINETIC_CENTER"
    fredoka_glow = style_preset == "AMV_V2_FREDOKA_GLOW"
    centered = amv_v2 or fredoka_glow
    if centered and not is_square:
        raise ValueError("AMV V2 source-dialogue captions require 1080x1080 square")
    if amv_v2:
        _require_amv_v2_montserrat()
    if fredoka_glow:
        _require_amv_v2_fredoka()
    caption_font_path = AMV_V2_FREDOKA_FONT_PATH if fredoka_glow else AMV_V2_MONT_FONT_PATH if amv_v2 else FONT_PATH
    dialogue_font_size = 44 if fredoka_glow else 40 if amv_v2 else SQUARE_SOURCE_DIALOGUE_FONT_SIZE if is_square else SOURCE_DIALOGUE_FONT_SIZE
    normalized_cues: list[CaptionCue] = []

    for cue in cues:
        text = normalize_caption_text(cue.text)
        if not text or cue.end_seconds <= cue.start_seconds:
            continue

        # Skip pure SDH/non-dialogue cues such as [music] or (grunts).
        if re.fullmatch(r"\[[^]]+\]|\([^)]*\)", text.strip()):
            continue

        if preserve_timing:
            normalized_cues.append(
                CaptionCue(text, cue.start_seconds, cue.end_seconds)
            )
            continue

        phrases = split_caption_phrases(
            text,
            max_words=SOURCE_DIALOGUE_MAX_WORDS,
            max_width_pixels=SOURCE_DIALOGUE_MAX_WIDTH,
            font_size=dialogue_font_size,
            font_path=caption_font_path,
        )
        if not phrases:
            continue

        duration = cue.end_seconds - cue.start_seconds
        weights = [_phrase_weight(phrase) for phrase in phrases]
        total_weight = sum(weights)
        cursor = cue.start_seconds

        for index, (phrase, weight) in enumerate(zip(phrases, weights, strict=True)):
            end = (
                cue.end_seconds
                if index == len(phrases) - 1
                else cursor + (duration * weight / total_weight)
            )
            normalized_cues.append(CaptionCue(phrase, cursor, end))
            cursor = end

    if not normalized_cues:
        return []

    canvas_scale = _caption_canvas_scale(
        canvas_width,
        canvas_height,
    )
    scaled_font_size = _scaled_caption_metric(
        dialogue_font_size,
        canvas_scale,
    )
    scaled_outline = _scaled_caption_metric(1 if fredoka_glow else 2 if amv_v2 else 3 if is_square else 4, canvas_scale)
    scaled_shadow = _scaled_caption_metric(1, canvas_scale)
    scaled_safe_margin = _scaled_caption_metric(
        SOURCE_DIALOGUE_SAFE_MARGIN_X,
        canvas_scale,
    )
    scaled_position_x = int(round(SOURCE_DIALOGUE_POSITION_X * canvas_scale))
    scaled_position_y = (
        562 if centered else SQUARE_SOURCE_POSITION_Y if is_square
        else int(round(SOURCE_DIALOGUE_POSITION_Y * canvas_scale))
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {canvas_width}",
        f"PlayResY: {canvas_height}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "YCbCr Matrix: TV.709",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
            "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding"
        ),
        (
            f"Style: SourceDialogue,{AMV_V2_FREDOKA_FONT_NAME if fredoka_glow else AMV_V2_MONT_FONT_NAME if amv_v2 else 'DejaVu Sans'},"
            f"{scaled_font_size},{'&H00F3F9FF' if fredoka_glow else '&H00FFFFFF'},"
            "&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,"
            f"{1 if centered else 0},0,1,"
            f"{scaled_outline},{scaled_shadow},5,"
            f"{scaled_safe_margin},{scaled_safe_margin},0,1"
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    for cue in normalized_cues:
        display_text = _wrap_caption_lines(
            cue.text,
            dialogue_font_size,
            690 if fredoka_glow else 750 if centered else SOURCE_DIALOGUE_MAX_WIDTH,
            font_path=caption_font_path,
        )
        display_text = _escape_ass_text(display_text, preserve_line_break=True)
        if fredoka_glow:
            # Three visible ASS layers share exactly the original actor timecodes.
            cue_ms = max(1, int(round((cue.end_seconds - cue.start_seconds) * 1000)))
            fade_ms = min(105, max(0, int(cue_ms * 0.14)))
            glow_ms = min(180, max(40, int(cue_ms * 0.38)))
            zoom = r"\fscx95\fscy95" + f"\\t(0,{cue_ms},\\fscx105\\fscy105)"
            cue_start = _format_ass_time(cue.start_seconds)
            cue_end = _format_ass_time(cue.end_seconds)
            layers = (
                (0, f"\\pos({scaled_position_x},{scaled_position_y + 5}){zoom}"
                    f"\\1c&H00181820&\\3c&H00181820&\\bord4\\shad0\\blur4.0\\alpha&H48&"
                    f"\\fad({fade_ms},{fade_ms})"),
                (1, f"\\pos({scaled_position_x},{scaled_position_y}){zoom}"
                    f"\\1a&HFF&\\3c&H00F5FAFF&\\3a&H64&"
                    f"\\bord5\\shad0\\blur4.2\\t(0,{glow_ms},\\3a&HFF&)"),
                (2, f"\\pos({scaled_position_x},{scaled_position_y}){zoom}"
                    f"\\1c&H00F3F9FF&\\3c&H00202024&\\bord2.0"
                    f"\\shad1.8\\blur0.30\\fad({fade_ms},{fade_ms})"),
            )
            for layer, overrides in layers:
                lines.append(
                    f"Dialogue: {layer},{cue_start},{cue_end},"
                    "SourceDialogue,,0,0,0,,"
                    "{\\an5" + overrides + "}" + display_text
                )
            continue
        if amv_v2:
            # Animate only the rendered glyphs; preserve the actor speech clocks.
            cue_ms = max(1, int(round((cue.end_seconds - cue.start_seconds) * 1000)))
            fade_ms = min(110, max(0, int(cue_ms * 0.14)))
            animation = (
                r"\fscx95\fscy95"
                f"\\t(0,{cue_ms},\\fscx106\\fscy106)"
                f"\\fad({fade_ms},{fade_ms})"
                r"\blur0.55"
            )
        else:
            animation = ""
        positioned_text = (
            "{\\an5"
            f"\\pos({scaled_position_x},{scaled_position_y})"
            f"{animation}"
            "}"
            f"{display_text}"
        )
        lines.append(
            "Dialogue: 0,"
            f"{_format_ass_time(cue.start_seconds)},"
            f"{_format_ass_time(cue.end_seconds)},"
            "SourceDialogue,,0,0,0,,"
            f"{positioned_text}"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return normalized_cues
