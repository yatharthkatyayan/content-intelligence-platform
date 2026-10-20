"""Concise native-square recap series identity burned into the FIRST rendered MP4.

Permanent white-only chapter identifier at top-left. A separate original
Anime Moment Lab / AML diamond monogram enters and fades away in 3.5 seconds.
No solid backing rectangles and no marks across the central action/captions.
"""
from __future__ import annotations

from pathlib import Path

CHANNEL_TITLE = "ANIME MOMENT LAB"
RECAP_TITLE = "SENDAI RECAP"
INTRO_SECONDS = 3.5
MAX_PARTS = 6


def render_recap_brand_ass(part_number: int, output: Path) -> Path:
    if type(part_number) is not int or part_number not in range(1, MAX_PARTS + 1):
        raise ValueError("Recap partNumber must be exactly 1..6")
    script = f"""[Script Info]
Title: Source119 Sendai recap native-square channel branding
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1080
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: RecapName,DejaVu Sans,24,&H00FFFFFF,&H00FFFFFF,&HAA000000,&HFF000000,-1,0,0,0,100,100,0,0,1,1.4,0.6,7,0,0,0,1
Style: RecapPart,DejaVu Sans,27,&H00FFFFFF,&H00FFFFFF,&HAA000000,&HFF000000,-1,0,0,0,100,100,0,0,1,1.4,0.6,7,0,0,0,1
Style: AMLMark,DejaVu Sans,33,&H00FFFFFF,&H00FFFFFF,&H99000000,&HFF000000,-1,0,0,0,100,100,0,0,1,1.5,0.4,7,0,0,0,1
Style: AMLTitle,DejaVu Sans,19,&H00FFFFFF,&H00FFFFFF,&H99000000,&HFF000000,-1,0,0,0,100,100,0,0,1,1.3,0.4,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:03:00.00,RecapName,,0,0,0,,{{\\an7\\pos(28,22)}}{RECAP_TITLE}
Dialogue: 0,0:00:00.00,0:03:00.00,RecapPart,,0,0,0,,{{\\an7\\pos(28,59)}}PART {part_number} / {MAX_PARTS}
Dialogue: 1,0:00:00.00,0:00:03.50,AMLMark,,0,0,0,,{{\\an7\\move(825,23,748,23,0,410)\\fad(250,400)}}◆ AML
Dialogue: 1,0:00:00.00,0:00:03.50,AMLTitle,,0,0,0,,{{\\an7\\move(825,64,748,64,0,410)\\fad(250,400)}}{CHANNEL_TITLE}
"""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(script, encoding="utf-8")
    return output


def render_episode_recap_brand_ass(
    part_number: int,
    total_parts: int,
    recap_title: str,
    output: Path,
    *,
    include_center_ident: bool = True,
) -> Path:
    """Reusable P05 square-series treatment for new episodes; old Sendai untouched.

    The full-video top-left labels are white glyphs on transparent footage.
    A separate CENTERED channel identification animates at 0–3.5 sec with
    true libass exponential easing, contrasting outline and text shadow.
    It vanishes completely before the remainder of the Short.
    """
    import re

    if (
        type(total_parts) is not int or not 2 <= total_parts <= 12
        or type(part_number) is not int or not 1 <= part_number <= total_parts
        or not isinstance(recap_title, str)
        or re.fullmatch(r"[A-Z0-9 ]{3,28}", recap_title) is None
    ):
        raise ValueError(
            "New recap requires safe uppercase title, 2..12 parts and valid partNumber"
        )

    # ASS \t(timeStart,timeEnd,accel,tags) expresses EASED transitions.
    # \alpha is opaque at &H00& and fully transparent at &HFF&.
    script = rf"""[Script Info]
Title: Episode Recap {recap_title} {part_number}/{total_parts}
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1080
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: RecapName,DejaVu Sans,28,&H00FFFFFF,&H00FFFFFF,&H99000000,&HFF000000,-1,0,0,0,100,100,0,0,1,1.8,1,7,0,0,0,1
Style: RecapPart,DejaVu Sans,28,&H00FFFFFF,&H00FFFFFF,&H99000000,&HFF000000,-1,0,0,0,100,100,0,0,1,1.8,1,7,0,0,0,1
Style: AMLMark,DejaVu Sans,68,&H00FFFFFF,&H00FFFFFF,&H66000000,&HFF000000,-1,0,0,0,100,100,0,0,1,2.5,4,5,0,0,0,1
Style: AMLTitle,DejaVu Sans,32,&H00FFFFFF,&H00FFFFFF,&H66000000,&HFF000000,-1,0,0,0,100,100,0,0,1,2.3,4,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:03:00.00,RecapName,,0,0,0,,{{\an7\pos(28,24)}}{recap_title}
Dialogue: 0,0:00:00.00,0:03:00.00,RecapPart,,0,0,0,,{{\an7\pos(28,63)}}PART {part_number} / {total_parts}
Dialogue: 1,0:00:00.00,0:00:03.50,AMLMark,,0,0,0,,{{\an5\pos(540,475)\fscx82\fscy82\alpha&HFF&\t(0,580,1.8,\fscx100\fscy100\alpha&H00&)\t(2850,3500,1.7,\fscx96\fscy96\alpha&HFF&)}}◆ AML
Dialogue: 1,0:00:00.00,0:00:03.50,AMLTitle,,0,0,0,,{{\an5\pos(540,556)\fscx83\fscy83\alpha&HFF&\t(170,760,1.7,\fscx100\fscy100\alpha&H00&)\t(2840,3500,1.6,\fscx96\fscy96\alpha&HFF&)}}{CHANNEL_TITLE}
"""
    if type(include_center_ident) is not bool:
        raise ValueError("include_center_ident must be boolean")
    if not include_center_ident:
        # Preserve the quiet top-left episode and Part N label. Suppress the
        # 3.5s animated center logo only for owner-selected actor-first hooks
        # where it masks a real face or essential action.
        script = "\n".join(
            line for line in script.splitlines()
            if not line.startswith("Dialogue: 1,0:00:00.00,0:00:03.50,AML")
        ) + "\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(script, encoding="utf-8")
    return output
