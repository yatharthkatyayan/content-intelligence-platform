from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time


def main() -> int:
    import torch

    started = time.monotonic()

    payload = {
        "python": sys.version,
        "platform": platform.platform(),
        "torchVersion": torch.__version__,
        "torchCudaVersion": torch.version.cuda,
        "cudaAvailable": torch.cuda.is_available(),
        "cudaDeviceCount": torch.cuda.device_count(),
        "whisperxModel": os.getenv("WHISPERX_MODEL"),
        "whisperxDevice": os.getenv("WHISPERX_DEVICE"),
        "whisperxComputeType": os.getenv("WHISPERX_COMPUTE_TYPE"),
        "whisperxBatchSize": os.getenv("WHISPERX_BATCH_SIZE"),
    }

    if not torch.cuda.is_available():
        payload["status"] = "FAILED"
        payload["error"] = "torch.cuda.is_available() returned False"
        print(json.dumps(payload, indent=2))
        return 2

    device = torch.device("cuda:0")
    properties = torch.cuda.get_device_properties(device)
    payload.update(
        {
            "deviceName": torch.cuda.get_device_name(device),
            "computeCapability": (
                f"{properties.major}.{properties.minor}"
            ),
            "totalVramGiB": round(
                properties.total_memory / (1024 ** 3),
                2,
            ),
            "compiledArchList": torch.cuda.get_arch_list(),
        }
    )

    # Force an actual GPU kernel instead of trusting discovery alone.
    try:
        size = 2048
        left = torch.randn(
            (size, size),
            device=device,
            dtype=torch.float16,
        )
        right = torch.randn(
            (size, size),
            device=device,
            dtype=torch.float16,
        )

        torch.cuda.synchronize()
        matmul_started = time.monotonic()
        result = left @ right
        torch.cuda.synchronize()

        payload["matmulSeconds"] = round(
            time.monotonic() - matmul_started,
            4,
        )
        payload["matmulFinite"] = bool(
            torch.isfinite(result).all().item()
        )
        payload["allocatedVramMiB"] = round(
            torch.cuda.memory_allocated(device)
            / (1024 ** 2),
            2,
        )
    except Exception as exception:
        payload["status"] = "FAILED"
        payload["errorType"] = type(exception).__name__
        payload["error"] = str(exception)
        print(json.dumps(payload, indent=2))
        return 3

    try:
        import ctranslate2

        payload["ctranslate2Version"] = getattr(
            ctranslate2,
            "__version__",
            None,
        )
        payload["ctranslate2CudaDeviceCount"] = (
            ctranslate2.get_cuda_device_count()
        )
    except Exception as exception:
        payload["ctranslate2Check"] = {
            "status": "FAILED",
            "errorType": type(exception).__name__,
            "error": str(exception),
        }

    try:
        import whisperx

        payload["whisperxImport"] = "OK"
        payload["whisperxModule"] = whisperx.__name__
    except Exception as exception:
        payload["status"] = "FAILED"
        payload["errorType"] = type(exception).__name__
        payload["error"] = (
            "WhisperX import failed: "
            + str(exception)
        )
        print(json.dumps(payload, indent=2))
        return 4

    try:
        nvenc = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel", "error",
                "-f", "lavfi",
                "-i", "color=c=black:s=320x180:r=24",
                "-frames:v", "8",
                "-c:v", "h264_nvenc",
                "-preset", "p6",
                "-tune", "hq",
                "-f", "null",
                "-",
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
        )
        payload["h264Nvenc"] = {
            "status": "OK" if nvenc.returncode == 0 else "FAILED",
            "returnCode": nvenc.returncode,
            "stderr": nvenc.stderr[-2000:],
        }
        if nvenc.returncode != 0:
            payload["h264Nvenc"]["requiredForPreprocessing"] = False
            payload["h264Nvenc"]["warning"] = (
                "NVENC is unavailable; WhisperX preprocessing and "
                "analysis-proxy generation can continue with CUDA + libx264"
            )
    except Exception as exception:
        payload["h264Nvenc"] = {
            "status": "UNAVAILABLE",
            "requiredForPreprocessing": False,
            "errorType": type(exception).__name__,
            "error": str(exception),
        }

    payload["status"] = "OK"
    payload["elapsedSeconds"] = round(
        time.monotonic() - started,
        3,
    )
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
