"""Render four immutable Neon Brush watermark motion previews on Windows MEDIA_ROOT.

Review-only: fixed approved emblem, synthetic square background, no source episodes,
no TTS, no YouTube, no changes to existing Highlights/Recaps/Memes.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

FPS = 24
SECONDS = 10
SHOW_AT = 5.0
HIDE_AT = 9.0
SIZE = 720
LOGO_SIZE = 520
TILE_SIZE = 620
LOGO_SHA256 = "8b6a7d41175fc33014a5734d7b6b9887403232b93a4a07509bed606a8515244c"
ASSET = Path(__file__).with_name("assets") / "anime_moment_lab_neon_brush_preview.png"
OUTPUTS = (
    ("01-neon-brush-soft-fade-scale-10s.mp4", "Soft Fade + Scale"),
    ("02-neon-brush-slide-fade-10s.mp4", "Smooth Slide + Fade"),
    ("03-neon-brush-energy-pop-10s.mp4", "Electric Pop"),
    ("04-neon-brush-glitch-shift-10s.mp4", "Glitch Shift"),
)
OUTPUT_SUBDIR = "aml-watermark-neon-brush-4s"
MANIFEST_NAME = "aml-neon-brush-preview-manifest.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            digest.update(block)
    return digest.hexdigest()


def ease(x: float) -> float:
    a = max(0.0, min(1.0, x))
    return a * a * (3.0 - 2.0 * a)


def draw_background(dest: Path) -> None:
    im = Image.new("RGB", (SIZE, SIZE))
    px = im.load()
    for y in range(SIZE):
        for x in range(SIZE):
            ax = x / SIZE
            ay = y / SIZE
            wave = (math.sin(ax * 8.0 + ay * 3.0) + 1) * 5
            r = int(8 + 24 * ax + 7 * ay + wave)
            g = int(14 + 37 * (1 - ax) + 8 * ay + wave)
            b = int(31 + 65 * (1 - ax) + 9 * ay + wave)
            px[x, y] = (r, g, b)
    draw = ImageDraw.Draw(im)
    for i in range(17):
        x = (i * 97 + 70) % SIZE
        draw.line((x, 0, min(SIZE, x + 175), SIZE), fill=(32, 69, 107), width=1)
    draw.rounded_rectangle((16, 16, SIZE - 16, SIZE - 16), radius=12,
                           outline=(38, 97, 139), width=2)
    im.save(dest)


def render_overlay_frames(folder: Path, logo: Image.Image, effect: int) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    center = TILE_SIZE // 2
    for index in range(FPS * 4):
        t = index / FPS
        enter = ease(t / 0.31)
        leave = ease((4.0 - t) / 0.32)
        opacity = 0.94 * enter * leave
        scale = 1.0
        yoffset = 0
        xoffset = 0
        tile = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
        painter = ImageDraw.Draw(tile)
        if effect == 0:
            scale = .88 + .12 * enter + .045 * ease((t - 3.68) / .32)
        elif effect == 1:
            scale = .96 + .04 * enter
            yoffset = round(39 * (1 - enter) + 34 * (1 - leave))
        elif effect == 2:
            pop = ease(t / .19)
            scale = (.72 + .38 * pop) if t < .19 else 1.10 - .10 * ease((t - .19) / .22)
            ring_alpha = 0
            rad = 80
            if 0 < t < .52:
                ring_alpha = round(190 * (1 - t / .52))
                rad = round(72 + 46 * ease(t / .40))
            elif 3.62 < t < 3.95:
                ring_alpha = round(130 * (1 - (t - 3.62) / .33))
                rad = round(80 + 46 * ease((t - 3.62) / .33))
            if ring_alpha:
                painter.ellipse((center-rad, center-rad, center+rad, center+rad),
                                outline=(128, 214, 255, ring_alpha), width=3)
        elif effect == 3:
            scale = 1.13 - .13 * ease(t / .29)
            xoffset = round(9 * (1 - enter))
            if t < .33 or t > 3.67:
                opacity *= .54 if index % 4 == 1 else 1.0

        side = max(2, round(LOGO_SIZE * scale))
        scaled = logo.resize((side, max(2, round(side / 3))), Image.Resampling.LANCZOS)
        x = round((TILE_SIZE - side) / 2) + xoffset
        y = round((TILE_SIZE - side) / 2) + yoffset

        # A restrained black shadow makes the white/blue emblem readable.
        shadow = Image.new("RGBA", tile.size, (0, 0, 0, 0))
        shadow.alpha_composite(Image.new("RGBA", scaled.size, (0, 0, 0, 0)), (x, y))
        s_alpha = Image.new("L", tile.size, 0)
        s_alpha.paste(scaled.getchannel("A"), (x, y))
        s_alpha = s_alpha.filter(ImageFilter.GaussianBlur(5)).point(lambda v: round(v * .48 * opacity))
        tile.alpha_composite(Image.new("RGBA", tile.size, (0, 0, 0, 0)))
        shadow.putalpha(s_alpha)
        tile.alpha_composite(shadow, (0, 0))

        if effect == 3 and opacity > .05 and (t < .33 or t > 3.66):
            for dx, color in ((-4, (55, 183, 255)), (4, (255, 53, 171))):
                ghost = Image.new("RGBA", scaled.size, color + (0,))
                ghost.putalpha(scaled.getchannel("A").point(lambda a: round(a * opacity * .22)))
                tile.alpha_composite(ghost, (x + dx, y))
        scaled.putalpha(scaled.getchannel("A").point(lambda a: round(a * opacity)))
        tile.alpha_composite(scaled, (x, y))

        if effect == 2 and (0 < t < .15 or 3.67 < t < 3.86):
            power = (1 - t / .15) if t < .15 else (1 - (t - 3.67) / .19)
            if power > 0:
                painter = ImageDraw.Draw(tile)
                painter.line((center-109, center-8, center+109, center-8),
                             fill=(175, 226, 255, round(125 * power)), width=2)
        tile.save(folder / f"{index:03d}.png", compress_level=3)


def ffprobe(path: Path) -> dict:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_name,width,height", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=20, check=True,
    )
    return json.loads(proc.stdout)


def render_aml_neon_brush_previews(media_root: Path) -> dict:
    if not ASSET.is_file() or sha256(ASSET) != LOGO_SHA256:
        raise ValueError("Bundled owner-approved AML preview emblem is unavailable or changed")
    target = media_root.resolve() / "videos" / OUTPUT_SUBDIR
    target.mkdir(parents=True, exist_ok=True)
    manifest = target / MANIFEST_NAME
    if manifest.is_file():
        saved = json.loads(manifest.read_text(encoding="utf-8"))
        if (saved.get("formatType") == "AML_NEON_BRUSH_PREVIEW_V1"
                and saved.get("assetSha256") == LOGO_SHA256
                and len(saved.get("files", [])) == 4
                and all(
                    isinstance(row.get("fileName"), str)
                    and (target / row["fileName"]).is_file()
                    and sha256(target / row["fileName"]) == row.get("sha256")
                    for row in saved["files"]
                )):
            return {**saved, "reusedExisting": True}
        raise ValueError("Existing AML preview files differ; never overwrite")
    if any((target / f).exists() for f, _ in OUTPUTS):
        raise ValueError("Unmanifested AML preview exists; refusing overwrite")

    temp = Path(tempfile.mkdtemp(prefix=".aml-preview-", dir=target))
    committed = []
    try:
        bg = temp / "background.png"
        draw_background(bg)
        with Image.open(ASSET) as im:
            logo = im.convert("RGBA").resize((LOGO_SIZE, round(LOGO_SIZE / 3)), Image.Resampling.LANCZOS)
        records = []
        for effect, (filename, title) in enumerate(OUTPUTS):
            seq = temp / f"frames-{effect}"
            render_overlay_frames(seq, logo, effect)
            video = temp / filename
            cmd = [
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                "-loop", "1", "-framerate", str(FPS), "-i", str(bg),
                "-framerate", str(FPS), "-start_number", "0", "-i", str(seq / "%03d.png"),
                "-filter_complex",
                ("[0:v]format=rgba[base];"
                 "[1:v]format=rgba,setpts=PTS+5/TB[wm];"
                 "[base][wm]overlay=(W-w)/2:H-h+152:eof_action=pass:"
                 "enable='gte(t,5)*lt(t,9)':format=auto,format=yuv420p[v]"),
                "-map", "[v]", "-t", str(SECONDS), "-r", str(FPS),
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video),
            ]
            subprocess.run(cmd, timeout=150, check=True, capture_output=True)
            info = ffprobe(video)
            streams = [s for s in info["streams"] if s.get("codec_name") == "h264"]
            if (len(streams) != 1 or streams[0].get("width") != SIZE
                    or streams[0].get("height") != SIZE
                    or abs(float(info["format"]["duration"]) - SECONDS) > .09):
                raise ValueError(f"Invalid preview metadata: {filename}")
            records.append({
                "fileName": filename, "effect": title, "sha256": sha256(video),
                "sizeBytes": video.stat().st_size, "durationSeconds": SECONDS,
            })
            shutil.rmtree(seq)
        result = {
            "formatType": "AML_NEON_BRUSH_PREVIEW_V1",
            "status": "COMPLETED",
            "assetSha256": LOGO_SHA256,
            "outputDirectory": f"generated/videos/{OUTPUT_SUBDIR}",
            "width": SIZE, "height": SIZE, "fps": FPS,
            "watermarkStartSeconds": SHOW_AT,
            "watermarkEndSeconds": HIDE_AT,
            "files": records,
            "reusedExisting": False,
        }
        (temp / MANIFEST_NAME).write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        for filename, _ in OUTPUTS:
            (temp / filename).replace(target / filename)
            committed.append(target / filename)
        (temp / MANIFEST_NAME).replace(manifest)
        return result
    except Exception:
        for file in committed:
            file.unlink(missing_ok=True)
        raise
    finally:
        shutil.rmtree(temp, ignore_errors=True)
