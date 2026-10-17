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
