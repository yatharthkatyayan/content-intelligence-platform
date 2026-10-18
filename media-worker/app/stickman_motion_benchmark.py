"""Fixed six-second original animated stickman movement test.

No image generation, external video, script input, paid model, runtime URL,
anime queue or asset library promotion. Reuses existing draft V4 joint renderer
for a temporary motion-only experiment. This is NOT an approved art baseline.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .stickman_comic_v4 import (
    BLACK, GRAY, PALE, PAPER, RED,
    font, ground, rig,
)

WIDTH, HEIGHT, FPS, DURATION = 540, 960, 24, 6
OUTPUT_NAME = "stickman-zombie-chase-local-motion-v1.mp4"


def frame(time_seconds: float) -> Image.Image:
    """Deterministic RGB frame; every actor is the same parameterized drawing."""
    if not 0 <= time_seconds < DURATION:
        raise ValueError("Requested time is outside fixed benchmark")
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, WIDTH, 300), fill=(247, 244, 237))
    # City parallax: scenery moves separately from articulated actors.
    for index in range(12):
        x = int(index * 74 - (time_seconds * 26) % 74 - 50)
        h = (80, 116, 95, 132)[index % 4]
        draw.rounded_rectangle((x, 302-h, x+64, 302),
                               radius=3, fill=(232, 228, 220))
        for row in range(2):
            for col in range(2):
                draw.rectangle((x+12+col*25, 310-h+row*36,
                                x+19+col*25, 329-h+row*36),
                               fill=(215, 211, 204))
    draw.line((0, 302, WIDTH, 302), fill=(209, 205, 197), width=2)
    ground(draw, 716, start=12, end=528)
    for index in range(10):
        x = (index * 88 - int(time_seconds * 100) % 88) - 80
        draw.line((x, 751, x+47, 751), fill=PALE, width=6)
    # Back to front: three recurring, intentionally distinct zombie placements.
    # The V4 draw function always reuses the exact same facial/limb artwork.
    zombies = ((0, 502, .69), (1, 421, .81), (2, 350, .89))
    for idx, x0, scale in zombies:
        rig(draw, x0-10*time_seconds, 712,
            time_seconds + idx*.29, scale, "shamble",
            mood="scared", face=1, zombie=True)
    # Hero maintains fixed head/body proportions, feet and joint topology.
    rig(draw, 141+7*math.sin(time_seconds*.7), 715,
        time_seconds, 1.31, "sprint", mood="scared",
        face=1, zombie=False)
    # Dust and motion lines follow time, not a moving flattened PNG.
    for index in range(7):
        lifetime = (time_seconds * 2.3 + index * .24) % 1
        x = 214 + lifetime * 67 + (index % 2) * 16
        y = 708 - lifetime * 24
        r = 3 + 5 * lifetime
        draw.ellipse((x-r, y-r, x+r, y+r), fill=(220, 216, 208))
    for index in range(7):
        yy = 377 + index*32
        xx = 279 + 12*math.sin(time_seconds*3+index)
        draw.line((xx, yy, xx+45+5*index, yy-4),
                  fill=(220, 215, 206), width=2)
    # Short high-impact commentary labels, independently checked for safe width.
    draw.text((24, 24), "STICKMAN / MOTION 001",
              font=font(18), fill=(76, 78, 76))
    if time_seconds < 1.4:
        draw.rounded_rectangle((25, 77, 252, 176), radius=10,
                               fill=(255, 250, 243), outline=BLACK, width=5)
        draw.text((43, 86), "RUN!", font=font(61), fill=BLACK)
    if 3.1 <= time_seconds < 4.55:
        draw.rounded_rectangle((38, 187, 505, 238), radius=11,
                               fill=(255, 251, 244), outline=BLACK, width=3)
        msg = "THEY ARE GETTING CLOSER!"
        size = 26
        while draw.textbbox((0, 0), msg, font=font(size))[2] > 444:
            size -= 1
        draw.text((55, 194), msg, font=font(size), fill=BLACK)
    if time_seconds > 5.25:
        draw.rounded_rectangle((22, 828, 519, 885), radius=12,
                               fill=(246, 233, 228), outline=BLACK, width=3)
        draw.text((36, 843), "CONSISTENCY + MOTION TEST",
                  font=font(24), fill=BLACK)
    return image


def _audio(destination: Path) -> None:
    """Locally synthesized six-second foley. No narration/voice model."""
    sample_rate = 24000
    sample_count = sample_rate * DURATION
    audio = np.zeros(sample_count, dtype=np.float32)
    for beat in np.arange(.13, DURATION, .31):
        start = int(beat * sample_rate)
        length = min(int(.14*sample_rate), sample_count-start)
        t = np.arange(length) / sample_rate
        audio[start:start+length] += (
            .15*np.sin(2*np.pi*(95-18*t)*t)*np.exp(-28*t)
        ).astype(np.float32)
    for beat in (2.5, 2.73, 2.96):
        start = int(beat*sample_rate)
        length = int(.13*sample_rate)
        t = np.arange(length) / sample_rate
        envelope = np.sin(np.pi*t/.13)**2
        audio[start:start+length] += .08*np.sin(2*np.pi*1020*t)*envelope
    ramp = np.minimum(1, np.minimum(
        np.arange(sample_count)/(sample_rate*.07),
        (sample_count-np.arange(sample_count))/(sample_rate*.14)
    )).clip(0,1)
    pcm = (np.clip(audio*ramp, -.8, .8)*32767).astype(np.int16)
    with wave.open(str(destination), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(pcm.tobytes())


def inspect(path: Path) -> dict:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True, timeout=20,
    )
    metadata = json.loads(probe.stdout)
    video = next(s for s in metadata["streams"] if s["codec_type"] == "video")
    audio = next(s for s in metadata["streams"] if s["codec_type"] == "audio")
    duration = float(metadata["format"]["duration"])
    if (video.get("codec_name"), video.get("width"), video.get("height"),
        video.get("avg_frame_rate"), audio.get("codec_name")) != (
            "h264", 1080, 1920, "24/1", "aac"
    ) or abs(duration-DURATION) > .06:
        raise RuntimeError("Motion benchmark output failed codec/time validation")
    return {
        "filePath": f"generated/videos/{OUTPUT_NAME}",
        "width": 1080, "height": 1920, "fps": FPS,
        "durationSeconds": duration, "sizeBytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "audioPresent": True, "ttsUsed": False,
        "artworkApproved": False,
        "motionMethod": "FIXED_CHARACTER_ARTICULATED_JOINTS",
        "productionReady": False,
    }


def render(video_dir: Path) -> dict:
    """Fixed path with no overwrite; local Windows video mount only."""
    video_dir = Path(video_dir)
    video_dir.mkdir(parents=True, exist_ok=True)
    output = video_dir / OUTPUT_NAME
    if output.exists():
        return {"status": "ALREADY_PRESENT", **inspect(output)}
    with tempfile.TemporaryDirectory(prefix="stickman-motion-", dir=video_dir) as temp:
        root = Path(temp)
        wav = root / "foley.wav"
        mp4 = root / "draft.mp4"
        _audio(wav)
        proc = subprocess.Popen(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
             f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
             "-i", "pipe:0", "-i", str(wav),
             "-vf", "scale=1080:1920:flags=lanczos",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", "-shortest", str(mp4)],
            stdin=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        try:
            for index in range(FPS*DURATION):
                proc.stdin.write(frame(index/FPS).tobytes())
            proc.stdin.close()
            result = proc.wait(timeout=160)
            if result:
                raise RuntimeError(f"Motion encoder exited {result}")
        finally:
            if proc.poll() is None:
                proc.kill()
        detail = inspect(mp4)
        if output.exists():
            raise RuntimeError("Refuse to overwrite existing benchmark")
        os.replace(mp4, output)
    return {"status": "RENDERED", **inspect(output)}
