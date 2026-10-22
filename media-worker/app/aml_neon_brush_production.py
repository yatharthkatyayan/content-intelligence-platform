"""Source-approved, lossless-image-driven Anime Moment Lab production watermark.

Only the owner's original 2172x724 RGBA PNG may be used. No tiny preview
upscaling, replacement logo, or silent fallback to text branding is allowed.
Run exactly once on the mastered creative video after ASS subtitles were burnt.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
from PIL import Image, ImageFilter, ImageChops

APPROVED_SHA256 = "c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658"
APPROVED_SIZE = (2172, 724)
TARGET_WIDTH = 390
# Understated owner identity: 60% of the composed logo (including glitch/shadow).
# Do not downsample the original source twice or increase its sharpness artificially.
TARGET_OPACITY = 0.60
LOGO_START_SECONDS = 5.0
LOGO_END_SECONDS = 9.0
BOTTOM_MARGIN_PX = 42


def resolve_approved_logo(media_root: Path) -> Path:
    """Fail closed before a costly video render if the full-resolution image is absent."""
    root = Path(media_root).resolve()
    path = root / "images" / "branding" / "anime_moment_lab_neon_brush_original.png"
    if path.is_symlink() or not path.is_file():
        raise ValueError(
            "High-resolution owner-approved Neon Brush source PNG is not on Windows "
            "host under generated/images/branding/anime_moment_lab_neon_brush_original.png"
        )
    path = path.resolve()
    path.relative_to(root)
    if path.stat().st_size > 12_000_000:
        raise ValueError("Production watermark PNG exceeds the safe file size")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if sha != APPROVED_SHA256:
        raise ValueError("Watermark SHA256 differs from exact owner-approved original")
    with Image.open(path) as im:
        im.load()
        if im.size != APPROVED_SIZE or im.mode not in {"RGBA", "RGB", "P"}:
            raise ValueError("Production watermark requires original 2172x724 image")
        alpha = im.convert("RGBA").getchannel("A")
        if alpha.getextrema() == (255, 255):
            raise ValueError("Production watermark lacks required transparent alpha")
    return path


def _tint_alpha(source: Image.Image, rgb: tuple[int, int, int], alpha: float) -> Image.Image:
    overlay = Image.new("RGBA", source.size, rgb + (0,))
    overlay.putalpha(source.getchannel("A").point(lambda a: round(a * alpha)))
    return overlay


def _glitch_logo_frame(logo: Image.Image, elapsed_seconds: float) -> Image.Image:
    """Keep the entire middle display perfectly sharp and stationary."""
    canvas = Image.new("RGBA", (logo.width + 36, logo.height + 34))
    shadow = Image.new("RGBA", canvas.size)
    shadow_alpha = Image.new("L", canvas.size)
    shadow_alpha.paste(logo.getchannel("A"), (18, 13))
    # Shadow is blurred separately; the actual lettering is never blurred.
    shadow_alpha = shadow_alpha.filter(ImageFilter.GaussianBlur(5.0))
    shadow.putalpha(shadow_alpha.point(lambda a: round(a * 0.76)))
    canvas.alpha_composite(shadow, (0, 0))
    xy = (18, 8)
    entry = elapsed_seconds < .31
    exit_ = elapsed_seconds >= 3.69
    active = entry or exit_
    fade = 1.0
    if entry:
        fade = min(1.0, max(0.0, elapsed_seconds / .13))
    if exit_:
        fade = min(1.0, max(0.0, (4.0 - elapsed_seconds) / .17))
    if active:
        intensity = (1 - min(1.0, elapsed_seconds / .31)) if entry else min(1.0, (elapsed_seconds - 3.69) / .31)
        direction = -1 if int(elapsed_seconds * 47) % 2 else 1
        shift = round(7 * intensity)
        cyan = _tint_alpha(logo, (18, 230, 247), 0.33 * intensity)
        magenta = _tint_alpha(logo, (255, 30, 125), 0.35 * intensity)
        canvas.alpha_composite(cyan, (xy[0] + direction * shift, xy[1]))
        canvas.alpha_composite(magenta, (xy[0] - direction * shift, xy[1] + 1))
        if intensity > .35:
            # Two restrained horizontal glitch slices, not an overall blur.
            for sy, hh in ((round(logo.height * .28), 6), (round(logo.height * .74), 4)):
                strip = logo.crop((0, sy, logo.width, min(logo.height, sy + hh)))
                canvas.alpha_composite(strip, (xy[0] + direction * round(10 * intensity), xy[1] + sy))
    foreground = logo.copy()
    if fade < 1:
        foreground.putalpha(foreground.getchannel("A").point(lambda a: round(a * fade)))
    canvas.alpha_composite(foreground, xy)
    if fade < 1:
        canvas.putalpha(canvas.getchannel("A").point(lambda a: round(a * fade)))
    # Apply opacity *after* foreground/shadow/glitch composite so the entire
    # brand treatment is equally unobtrusive without changing animation timing.
    canvas.putalpha(canvas.getchannel("A").point(lambda value: round(value * TARGET_OPACITY)))
    return canvas


def build_glitch_shift_frames(
    original_file: Path,
    work_dir: Path,
    *,
    fps: float = 24000.0 / 1001.0,
) -> tuple[Path, int]:
    """Return an immutable temporary PNG sequence suitable for FFmpeg overlay."""
    if fps < 20 or fps > 61 or not math.isfinite(fps):
        raise ValueError("Unsupported watermark output frame rate")
    with Image.open(original_file) as full:
        full.load()
        w = TARGET_WIDTH
        h = round(full.height * w / full.width)
        logo = full.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
    output_dir = work_dir / "aml-glitch-shift-frames"
    output_dir.mkdir(parents=True, exist_ok=False)
    count = math.ceil((LOGO_END_SECONDS - LOGO_START_SECONDS) * fps)
    for n in range(count):
        frame = _glitch_logo_frame(logo, n / fps)
        frame.save(output_dir / f"{n:04d}.png", format="PNG", compress_level=4)
    return output_dir, count


def apply_glitch_shift_watermark(
    input_mp4: Path,
    output_mp4: Path,
    original_file: Path,
    work_dir: Path,
    output_frame_rate: str,
    run_command,
) -> None:
    """Overlay PNG sequence only from 5-9s, copy existing mastered AAC exactly."""
    if output_frame_rate not in {"30", "24000/1001"}:
        raise ValueError("Unsupported watermark frame rate")
    if not input_mp4.is_file() or input_mp4 == output_mp4:
        raise ValueError("A distinct mastered input and watermark output is required")
    fps = 30.0 if output_frame_rate == "30" else 24000.0 / 1001.0
    frames, _ = build_glitch_shift_frames(original_file, work_dir, fps=fps)
    command = [
        "ffmpeg", "-hide_banner", "-nostdin", "-y",
        "-i", str(input_mp4),
        "-itsoffset", f"{LOGO_START_SECONDS:.3f}",
        "-framerate", output_frame_rate,
        "-i", str(frames / "%04d.png"),
        "-filter_complex",
        (
            "[0:v][1:v]overlay="
            f"x=(W-w)/2:y=H-h-{BOTTOM_MARGIN_PX}:"
            "eof_action=pass:shortest=0:format=auto,"
            "format=yuv420p[v]"
        ),
        "-map", "[v]", "-map", "0:a:0",
        "-r", output_frame_rate,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709", "-color_range", "tv",
        "-c:a", "copy", "-movflags", "+faststart",
        str(output_mp4),
    ]
    run_command(command, "APPLY OWNER-APPROVED HIGH RES AML GLITCH SHIFT")
    if not output_mp4.exists() or output_mp4.stat().st_size <= 0:
        raise RuntimeError("Glitch Shift final output was not created")
