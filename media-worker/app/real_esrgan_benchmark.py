"""Bounded CPU-only REAL Real-ESRGAN AnimeVideo-v3 moving-frame experiment.

This is not a production enhancer. Uses the original upstream AnimeVideo-v3
SRVGGNetCompact x4 weights and PyTorch CPU, not CAS/FFmpeg sharpening.
Input is already a generated 1080-square review file; its captions are burned in.
The original half-resolution trial remains as-is. An explicitly separate
full_resolution=True experiment feeds all 1080x1080 pixels into the official
4x neural network using bounded tiles. Trials remain <=0.25s, max 2 windows.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen
from fractions import Fraction

WEIGHT_URL = (
    "https://github.com/xinntao/Real-ESRGAN/releases/download/"
    "v0.2.5.0/realesr-animevideov3.pth"
)
WEIGHT_MAX_BYTES = 15 * 1024 * 1024
ESRGAN_SCALE = 4


def _weights(root: Path) -> Path:
    """Download exact official tagged weight filename, reject oversized files."""
    root.mkdir(parents=True, exist_ok=True)
    target = root / "realesr-animevideov3.pth"
    if target.is_file() and 0 < target.stat().st_size <= WEIGHT_MAX_BYTES:
        return target
    tmp = root / "realesr-animevideov3.pth.partial"
    tmp.unlink(missing_ok=True)
    try:
        with urlopen(WEIGHT_URL, timeout=35) as response, tmp.open("wb") as f:
            total = 0
            while True:
                block = response.read(256 * 1024)
                if not block:
                    break
                total += len(block)
                if total > WEIGHT_MAX_BYTES:
                    raise ValueError("AnimeVideo-v3 model download too large")
                f.write(block)
        if not total:
            raise ValueError("Empty AnimeVideo-v3 model download")
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    return target


def _model(weight_path: Path):
    import torch
    from torch import nn
    from torch.nn import functional as F

    class SRVGGNetCompact(nn.Module):
        def __init__(self):
            super().__init__()
            body = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(num_parameters=64)]
            for _ in range(16):
                body += [
                    nn.Conv2d(64, 64, 3, 1, 1),
                    nn.PReLU(num_parameters=64),
                ]
            body += [nn.Conv2d(64, 3 * 16, 3, 1, 1)]
            self.body = nn.Sequential(*body)
            self.upsampler = nn.PixelShuffle(4)

        def forward(self, x):
            return self.upsampler(self.body(x)) + F.interpolate(
                x, scale_factor=4, mode="nearest",
            )

    torch.set_num_threads(min(2, max(1, os.cpu_count() or 1)))
    data = torch.load(str(weight_path), map_location="cpu", weights_only=True)
    if not isinstance(data, dict):
        raise ValueError("Unexpected ESRGAN weight format")
    state = data.get("params_ema", data.get("params", data))
    model = SRVGGNetCompact().to("cpu")
    model.load_state_dict(state, strict=True)
    model.eval()
    return model


def _run(cmd: list[str], phase: str, timeout: int = 90):
    result = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, timeout=timeout, check=False,
    )
    if result.returncode:
        raise RuntimeError(
            f"ESRGAN {phase} failed: " + result.stderr[-1200:]
        )


def _enhance_image(image_path: Path, output_path: Path, model, *, full_resolution: bool = False):
    import numpy as np
    import torch
    from PIL import Image

    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
        original_size = rgb.size
        # Preserve the accepted old half-res candidate for comparison.
        # Full-res is explicitly opt-in via esrgan_animev3_fullres:
        # the model consumes ALL original pixels, then its 4x output
        # is downsampled to the identical 1080x1080 final canvas.
        input_rgb = rgb if full_resolution else rgb.resize(
            ((rgb.width + 1) // 2, (rgb.height + 1) // 2),
            Image.Resampling.LANCZOS,
        )
    array = np.asarray(input_rgb, dtype=np.float32) / 255.0
    h, w = array.shape[:2]
    output = np.empty((h * 4, w * 4, 3), dtype=np.uint8)
    # Net 17+ convs => 24px context around each 64px tile.
    tile, pad = 64, 24
    with torch.inference_mode():
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                x0, y0 = max(0, x - pad), max(0, y - pad)
                x1, y1 = min(w, x + tile + pad), min(h, y + tile + pad)
                pixels = array[y0:y1, x0:x1]
                t = torch.from_numpy(pixels.copy()).permute(2, 0, 1).unsqueeze(0)
                pred = model(t).squeeze(0).permute(1, 2, 0).clamp(0, 1)
                crop_x = (x - x0) * 4
                crop_y = (y - y0) * 4
                cw = min(tile, w - x) * 4
                ch = min(tile, h - y) * 4
                out_slice = pred[crop_y:crop_y + ch, crop_x:crop_x + cw]
                output[y*4:y*4 + ch, x*4:x*4 + cw] = (
                    out_slice.mul(255).round().to(torch.uint8).numpy()
                )
    restored = Image.fromarray(output).resize(
        original_size, Image.Resampling.LANCZOS
    )
    restored.save(output_path, format="PNG")


def render_bounded_esrgan(
    source: Path,
    start_seconds: float,
    end_seconds: float,
    output_file: Path,
    cache_root: Path,
    fps: str = "24000/1001",
    *,
    full_resolution: bool = False,
) -> dict:
    if end_seconds <= start_seconds or end_seconds - start_seconds > 0.25:
        raise ValueError("CPU ESRGAN benchmark is limited to <=0.25s")
    if Fraction(fps) <= 0 or Fraction(fps) > 60:
        raise ValueError("Unsupported source FPS")
    # Fail before decoding if the exact official weight file cannot be obtained.
    weights = _weights(cache_root)
    model = _model(weights)
    with tempfile.TemporaryDirectory(prefix="esrgan-", dir=str(cache_root)) as temp:
        workspace = Path(temp)
        originals = workspace / "original"
        outputs = workspace / "restored"
        originals.mkdir()
        outputs.mkdir()
        _run([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-ss", f"{start_seconds:.6f}", "-t", f"{end_seconds-start_seconds:.6f}",
            "-i", str(source), "-an", "-vsync", "0",
            str(originals / "frame-%05d.png"),
        ], "decode")
        frames = sorted(originals.glob("frame-*.png"))
        if not frames or len(frames) > 8:
            raise ValueError("ESRGAN bounded trial requires 1-8 frames")
        for frame in frames:
            if full_resolution:
                from PIL import Image
                with Image.open(frame) as decoded:
                    if decoded.size != (1080, 1080):
                        raise ValueError("Full-resolution ESRGAN requires 1080x1080 frames")
            _enhance_image(
                frame, outputs / frame.name, model,
                full_resolution=full_resolution,
            )
        _run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-framerate", fps, "-i", str(outputs / "frame-%05d.png"),
            "-an", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "15", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-movflags", "+faststart",
            str(output_file),
        ], "encode")
    return {
        "frames": len(frames),
        "modelSha256": hashlib.sha256(weights.read_bytes()).hexdigest(),
        "source": "xinntao/Real-ESRGAN v0.2.5.0 realesr-animevideov3",
        "execution": (
            "PyTorch CPU; FULL native 1080x1080 input, tiled x4 neural SR, "
            "then return to 1080x1080"
            if full_resolution
            else "PyTorch CPU; input downsampled 0.5x for low-memory feasibility"
        ),
    }
