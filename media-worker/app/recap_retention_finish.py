"""Source119 Sendai recap: narrowly-scoped local visual-only revision.

No external paths, downloads, remote URLs, episode preprocessing, YouTube writes
or arbitrary FFmpeg filters accepted from the caller. All input and output
basenames and input content hashes are pinned to independent local metadata.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time
from typing import Any


@dataclass(frozen=True)
class RecapPart:
    index: int
    original: str
    original_sha256: str
    output: str
    contrast: float
    saturation: float
    brightness: float
    gamma: float
    sharpness: float
    duration: float


PARTS: dict[int, RecapPart] = {
    1: RecapPart(
        1,
        "source119-sendai-recap-part1-native-square-first-review-v3.mp4",
        "8b7985850b1403d6b2d3346a557e16fbd6b7a5ef405ab8e586eff0b002852113",
        "source119-sendai-recap-part1-native-square-retentionfix-v4.mp4",
        1.08, 1.15, 0.01, 1.02, 0.6, 120.433,
    ),
    2: RecapPart(
        2,
        "source119-sendai-recap-part2-uro-and-fujiwara-first-review-v1.mp4",
        "9953cc7d8ae69f59c82d3661a2ca9c082fa5cf7b41a91c89fea672674ed156b4",
        "source119-sendai-recap-part2-uro-and-fujiwara-retentionfix-v2.mp4",
        1.07, 1.18, 0.025, 1.04, 0.65, 88.276,
    ),
    3: RecapPart(
        3,
        "source119-sendai-recap-part3-ryu-dessert-first-review-v1.mp4",
        "3cb98170180876ee3ae12fdccd5c71719b83eb1773fcc145691315d704026557",
        "source119-sendai-recap-part3-ryu-dessert-retentionfix-v2.mp4",
        1.07, 1.12, 0.015, 1.03, 0.6, 135.740,
    ),
}

# User's final consistency pass after complete six-part series: new outputs,
# original hash-pinned files, no dark boxes, timed AML branding. Previous
# revisions remain available and are never overwritten.
BRANDED_PARTS: dict[int, RecapPart] = {
    1: replace(PARTS[1], output="source119-sendai-recap-part1-white-aml-brand-v5.mp4"),
    2: replace(PARTS[2], output="source119-sendai-recap-part2-white-aml-brand-v3.mp4"),
    3: replace(PARTS[3], output="source119-sendai-recap-part3-white-aml-brand-v3.mp4"),
}


# Black intervals measured from the actual, exact Part3 review MP4.
# Fill with nearby source imagery, rather than removing the audio/narration.
PART3_BLACK_REPLACEMENTS = (
    (130.985167, 131.902750, 130.800),
    (132.111292, 132.570083, 132.000),
    (134.864042, 135.364542, 134.750),
)
FFMPEG_TIMEOUT_SECONDS = 1200


def _sha256(path: Path) -> str:
    hash_ = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hash_.update(chunk)
    return hash_.hexdigest()


def _command(arguments: list[str], *, timeout: float = FFMPEG_TIMEOUT_SECONDS) -> str:
    completed = subprocess.run(
        arguments,
        capture_output=True, text=True, check=False,
        timeout=timeout,
    )
    if completed.returncode:
        raise RuntimeError(
            f"Media command exit {completed.returncode}: "
            f"{completed.stderr[-1300:]}"
        )
    return completed.stdout


def _probe(path: Path) -> dict[str, Any]:
    response = _command([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path),
    ], timeout=45)
    return json.loads(response)


def _validate_media(path: Path, part: RecapPart) -> dict[str, Any]:
    probe = _probe(path)
    video = [
        s for s in probe.get("streams", [])
        if s.get("codec_type") == "video"
    ]
    audio = [
        s for s in probe.get("streams", [])
        if s.get("codec_type") == "audio"
    ]
    duration = float((probe.get("format") or {}).get("duration") or 0)
    if (
        len(video) != 1 or len(audio) != 1
        or video[0].get("width") != 1080
        or video[0].get("height") != 1080
        or video[0].get("r_frame_rate") != "24000/1001"
        or abs(duration - part.duration) > 0.30
        or path.stat().st_size < 1_000_000
    ):
        raise ValueError(
            f"Unexpected recap media for part {part.index}: "
            "audio/video geometry, frame rate, duration or size invalid"
        )
    return {"durationSeconds": round(duration, 3), "width": 1080,
            "height": 1080, "audioPresent": True, "frameRate": "24000/1001"}


def _filters(part: RecapPart) -> str:
    fmt = lambda n: str(n)
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return (
        f"eq=contrast={fmt(part.contrast)}:saturation={fmt(part.saturation)}"
        f":brightness={fmt(part.brightness)}:gamma={fmt(part.gamma)},"
        f"unsharp=5:5:{fmt(part.sharpness)}:5:5:0.0,"
        "drawbox=x=26:y=22:w=200:h=46:color=black@0.48:t=fill,"
        "drawbox=x=26:y=74:w=150:h=42:color=black@0.35:t=fill,"
        f"drawtext=fontfile={font}:text='SENDAI RECAP':"
        "x=42:y=31:fontsize=22:fontcolor=white:shadowx=2:shadowy=2,"
        f"drawtext=fontfile={font}:text='PART {part.index} / 6':"
        "x=42:y=82:fontsize=24:fontcolor=white:shadowx=2:shadowy=2"
    )


def _grade_only_filters(part: RecapPart) -> str:
    # White brand + identity comes exclusively from recap_branding ASS.
    # Unlike the older v1/v2 visual finish, no dark drawbox is painted.
    return (
        f"eq=contrast={part.contrast}:saturation={part.saturation}"
        f":brightness={part.brightness}:gamma={part.gamma},"
        f"unsharp=5:5:{part.sharpness}:5:5:0.0"
    )


def _make_command(
    source: Path, result: Path, part: RecapPart,
    stills: tuple[Path, ...],
    brand_ass: Path | None = None,
) -> list[str]:
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
        "-n", "-i", str(source),
    ]
    finish_filters = _filters(part)
    if brand_ass is not None:
        # Both paths are freshly allocated inside the Docker-owned media root.
        safe_ass = str(brand_ass).replace("\\\\", "/").replace(":", "\\:").replace("'", "\\'")
        finish_filters = _grade_only_filters(part) + ",ass=filename='" + safe_ass + "'"
    if stills:
        for still in stills:
            command += ["-loop", "1", "-framerate", "24000/1001", "-i", str(still)]
        links: list[str] = []
        prev = "[0:v]"
        for index, (start, end, _) in enumerate(PART3_BLACK_REPLACEMENTS, 1):
            output = f"[patched{index}]"
            # The black frame is replaced by the LAST normal source frame
            # captured just before the affected visual interval. Audio is
            # untouched and re-used verbatim.
            links.append(
                f"{prev}[{index}:v]overlay=x=0:y=0:shortest=1:eof_action=repeat:"
                f"enable='between(t,{start},{end})'{output}"
            )
            prev = output
        links.append(f"{prev}{finish_filters}[finished]")
        command += [
            "-filter_complex", ";".join(links),
            "-map", "[finished]", "-map", "0:a:0",
        ]
    else:
        command += ["-vf", finish_filters, "-map", "0:v:0", "-map", "0:a:0"]
    command += [
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags",
        "+faststart", str(result),
    ]
    return command


def render_recap_retention_fix(part_number: int, video_root: Path) -> dict[str, Any]:
    if type(part_number) is not int or part_number not in PARTS:
        raise ValueError("partNumber must be an exact integer from 1 to 3")
    return _render_part(PARTS[part_number], video_root, white_brand=False)


def render_recap_white_brand_finish(part_number: int, video_root: Path) -> dict[str, Any]:
    """Reproduce WHITE-only 1:1 recap identifiers and brief AML opening logo."""
    if type(part_number) is not int or part_number not in BRANDED_PARTS:
        raise ValueError("partNumber must be an exact integer from 1 to 3")
    return _render_part(BRANDED_PARTS[part_number], video_root, white_brand=True)


def _render_part(part: RecapPart, video_root: Path, *, white_brand: bool) -> dict[str, Any]:
    part_number = part.index
    root = video_root.resolve()
    source = (root / part.original).resolve()
    target = (root / part.output).resolve()
    if source.parent != root or target.parent != root:
        raise ValueError("Source/output escapes local generated/videos root")
    if not source.is_file():
        raise FileNotFoundError(f"Verified original recap Part {part_number} not found")
    input_sha = _sha256(source)
    if input_sha != part.original_sha256:
        raise ValueError("Original MP4 does not match pinned SHA-256")
    _validate_media(source, part)

    if target.exists():
        meta = _validate_media(target, part)
        return {
            "partNumber": part_number,
            "inputName": part.original, "inputSha256": input_sha,
            "outputName": part.output, "filePath": "generated/videos/" + part.output,
            "outputSha256": _sha256(target), "sizeBytes": target.stat().st_size,
            "reusedExisting": True, **meta,
        }

    started = time.monotonic()
    # Dedicated scratch output on same mounted volume, moved into place only
    # after probe/size/timing tests pass. Never overwrites another render.
    with tempfile.TemporaryDirectory(prefix="sendai-recap-finish-",
                                     dir=root) as temp:
        tmpdir = Path(temp)
        staged = tmpdir / part.output
        stills: list[Path] = []
        if part_number == 3:
            for i, (_, _, t) in enumerate(PART3_BLACK_REPLACEMENTS, 1):
                still = tmpdir / f"held-frame-{i}.png"
                _command([
                    "ffmpeg", "-hide_banner", "-loglevel", "error",
                    "-nostdin", "-n", "-ss", str(t), "-i", str(source),
                    "-frames:v", "1", str(still),
                ], timeout=45)
                if not still.is_file():
                    raise ValueError("Part3 black repair still frame extraction failed")
                stills.append(still)
        branding = None
        if white_brand:
            from .recap_branding import render_recap_brand_ass
            branding = render_recap_brand_ass(
                part_number, tmpdir / "recap-identity.ass"
            )
        _command(_make_command(source, staged, part, tuple(stills), brand_ass=branding))
        meta = _validate_media(staged, part)
        output_sha = _sha256(staged)
        size = staged.stat().st_size
        # Exactly one writer, immutable output name; fail closed on collision.
        try:
            with target.open("xb") as handle, staged.open("rb") as input_stream:
                while True:
                    block = input_stream.read(1024 * 1024)
                    if not block:
                        break
                    handle.write(block)
        except FileExistsError:
            raise ValueError("Recap output appeared concurrently; refusing to overwrite")
        except Exception:
            target.unlink(missing_ok=True)
            raise

    if _sha256(target) != output_sha:
        raise ValueError("Recap output copy verification failed")
    return {
        "partNumber": part_number,
        "inputName": part.original,
        "inputSha256": input_sha,
        "outputName": part.output,
        "filePath": "generated/videos/" + part.output,
        "outputSha256": output_sha, "sizeBytes": size,
        "reusedExisting": False,
        "elapsedSeconds": round(time.monotonic() - started, 3),
        **meta,
    }
