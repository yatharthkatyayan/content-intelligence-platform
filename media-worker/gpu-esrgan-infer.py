"""Tiny remote CUDA AnimeVideo-v3 experiment, NOT a general cloud worker.

Inputs are two exact 1080-square P6/PPM frames copied over private SSH.
Requires a prebuilt CUDA PyTorch image; NEVER pip-installs torch/WhisperX.
Saves small 1080-square PPM outputs, no video frames or actor audio.
"""
from __future__ import annotations

import hashlib
import os
import sys
import time
from pathlib import Path
from urllib.request import urlopen

WEIGHTS_URL = (
    "https://github.com/xinntao/Real-ESRGAN/releases/download/"
    "v0.2.5.0/realesr-animevideov3.pth"
)

def log(message: str) -> None:
    print(f"[ESRGAN-GPU] {message}", flush=True)


def load_ppm(path, torch):
    raw = Path(path).read_bytes()
    if not raw.startswith(b"P6\n"):
        raise ValueError("Expected binary P6 PPM input")
    header, dim, maximum, data = raw.split(b"\n", 3)
    width, height = map(int, dim.split())
    if (width, height) != (1080, 1080) or maximum != b"255":
        raise ValueError("Expected exact 1080x1080 8-bit RGB PPM")
    if len(data) != 1080 * 1080 * 3:
        raise ValueError("Incorrect PPM pixel length")
    frame = torch.frombuffer(bytearray(data), dtype=torch.uint8).reshape(height, width, 3)
    return frame


def save_ppm(path, frame):
    data = frame.contiguous().numpy().tobytes()
    Path(path).write_bytes(b"P6\n1080 1080\n255\n" + data)


def model_from_official_weights(torch, cache):
    from torch import nn
    from torch.nn import functional as F

    class SRVGGNetCompact(nn.Module):
        def __init__(self):
            super().__init__()
            body = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
            for _ in range(16):
                body.extend([nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)])
            body.append(nn.Conv2d(64, 48, 3, 1, 1))
            self.body = nn.Sequential(*body)
            self.up = nn.PixelShuffle(4)

        def forward(self, x):
            return self.up(self.body(x)) + F.interpolate(x, scale_factor=4, mode="nearest")

    cache.mkdir(parents=True, exist_ok=True)
    weight_path = cache / "realesr-animevideov3.pth"
    if not weight_path.exists():
        log("WEIGHT_DOWNLOAD_START")
        tmp = weight_path.with_suffix(".partial")
        with urlopen(WEIGHTS_URL, timeout=22) as resp, tmp.open("wb") as out:
            size = 0
            while True:
                block = resp.read(131072)
                if not block:
                    break
                size += len(block)
                if size > 15_000_000:
                    raise ValueError("Unexpected oversized model file")
                out.write(block)
        tmp.replace(weight_path)
        log(f"WEIGHT_DOWNLOAD_COMPLETE bytes={size}")
    sha = hashlib.sha256(weight_path.read_bytes()).hexdigest()
    log(f"MODEL_SHA256={sha}")
    state = torch.load(str(weight_path), map_location="cpu", weights_only=True)
    state = state.get("params_ema", state.get("params", state))
    model = SRVGGNetCompact()
    model.load_state_dict(state, strict=True)
    model = model.to("cuda:0").eval()
    log("MODEL_ON_CUDA")
    return model, sha


def process(image, model, torch):
    from torch.nn import functional as F
    out = torch.empty((1080, 1080, 3), dtype=torch.uint8, device="cpu")
    inp = image.to(torch.float32).mul_(1 / 255.0)
    tile, pad = 96, 24
    with torch.inference_mode():
        for y in range(0, 1080, tile):
            for x in range(0, 1080, tile):
                x0, y0 = max(0, x - pad), max(0, y - pad)
                x1, y1 = min(1080, x + tile + pad), min(1080, y + tile + pad)
                t = inp[y0:y1, x0:x1, :].permute(2, 0, 1).unsqueeze(0).to("cuda:0")
                pred = model(t).clamp_(0.0, 1.0)
                crop_x = (x - x0) * 4
                crop_y = (y - y0) * 4
                cw, ch = min(tile, 1080 - x) * 4, min(tile, 1080 - y) * 4
                selected = pred[:, :, crop_y:crop_y + ch, crop_x:crop_x + cw]
                # Return x4 learned detail to same 1080 output size; bicubic
                # antialias rather than CPU Lanczos means this is a quality
                # FEASIBILITY trial, not pixel-equivalent reference QA.
                scaled = F.interpolate(
                    selected, size=(ch // 4, cw // 4),
                    mode="bicubic", align_corners=False, antialias=True,
                )
                u8 = scaled.squeeze(0).permute(1, 2, 0).mul(255).round().clamp(0, 255).to(torch.uint8)
                out[y:y + ch // 4, x:x + cw // 4, :] = u8.cpu()
    torch.cuda.synchronize()
    return out


def main() -> int:
    import torch
    started = time.monotonic()
    if len(sys.argv) != 4:
        raise SystemExit("Usage: gpu-esrgan-infer.py <inputDir> <outputDir> <modelDir>")
    inputs, outputs, models = [Path(x).resolve() for x in sys.argv[1:]]
    outputs.mkdir(parents=True, exist_ok=True)
    files = [inputs / "punch.ppm", inputs / "smile.ppm"]
    if not all(p.is_file() for p in files):
        raise ValueError("Two exact prepared PPM inputs are required")
    log(f"TORCH_VERSION={torch.__version__},CUDA={torch.version.cuda}")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA_UNAVAILABLE: abort, no heavy dependency download")
    log(f"CUDA_INITIALIZED device={torch.cuda.get_device_name(0)}")
    # This confirms a real GPU compute path, not merely nvidia-smi visibility.
    a = torch.ones((256, 256), device="cuda:0")
    torch.cuda.synchronize()
    if not bool((a @ a).isfinite().all().item()):
        raise RuntimeError("GPU compute smoke returned non-finite output")
    log("GPU_COMPUTE_SMOKE_OK")
    model, sha = model_from_official_weights(torch, models)
    for index, file in enumerate(files):
        t = time.monotonic()
        frame = load_ppm(file, torch)
        out = process(frame, model, torch)
        target = outputs / file.name
        save_ppm(target, out)
        log(f"FRAME_DONE name={file.name} ms={(time.monotonic()-t)*1000:.0f} bytes={target.stat().st_size}")
    log(f"COMPLETED elapsedSeconds={time.monotonic()-started:.3f} modelSha256={sha}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        log(f"FAILED: {type(error).__name__}: {error}")
        raise
