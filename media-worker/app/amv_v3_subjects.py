"""Anime subject-focus *suggestions*, not identity verification or face tracking.

Reuses the anime-face-detector YOLOv3/landmark model already pre-fetched in
the media-worker Docker image. Runs only on bounded explicit timestamps.
An editor must approve the frame-level suggestions before using them as
V3VerifiedFocus/HUMAN_VERIFIED in a release CreativePlan.
"""
from __future__ import annotations

from functools import lru_cache
from io import BytesIO
from pathlib import Path
import math
import subprocess

import numpy as np
from PIL import Image


@lru_cache(maxsize=1)
def _detector():
    from anime_face_detector import create_detector
    return create_detector("yolov3", device="cpu", flip_test=False)


def _frame(path: Path, seconds: float) -> np.ndarray:
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("Invalid frame timestamp")
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
        "-ss", f"{seconds:.6f}", "-i", str(path),
        "-vf", "scale=w=960:h=-2:flags=lanczos",
        "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "pipe:1",
    ]
    result = subprocess.run(
        command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=45, check=False,
    )
    if result.returncode != 0 or not result.stdout:
        raise ValueError("Could not decode requested source frame")
    with Image.open(BytesIO(result.stdout)) as image:
        rgb = np.asarray(image.convert("RGB"), dtype=np.uint8)
    return np.ascontiguousarray(rgb[:, :, ::-1])


def face_focus_preview(
    source_file: Path,
    timestamps_seconds: list[float],
    *,
    min_confidence: float = .72,
    square_crop_focus_x: float = .50,
) -> dict:
    if not 1 <= len(timestamps_seconds) <= 5:
        raise ValueError("Choose 1–5 exact source time points")
    if not source_file.is_file():
        raise FileNotFoundError("Source video not found")
    if not .5 <= min_confidence <= .98:
        raise ValueError("Invalid face confidence floor")
    if not .0 <= square_crop_focus_x <= 1.0:
        raise ValueError("Invalid verified source crop focus")
    detector = _detector()
    frames = []
    for t in timestamps_seconds:
        image = _frame(source_file, float(t))
        h, w = image.shape[:2]
        suggestions = []
        for prediction in detector(image):
            bbox = prediction["bbox"]
            score = float(bbox[4])
            if score < min_confidence:
                continue
            x0, y0, x1, y1 = (float(v) for v in bbox[:4])
            if not (x1 > x0 and y1 > y0):
                continue
            cx = max(0., min(1., (x0 + x1) / (2. * w)))
            cy = max(0., min(1., (y0 + y1) / (2. * h)))
            area = max(0., min(1., ((x1-x0)*(y1-y0))/(w*h)))
            side = min(w, h)
            crop_left = max(0.0, (w-side) * square_crop_focus_x)
            crop_top = max(0.0, (h-side) / 2)
            crop_x = (cx * w - crop_left) / side
            crop_y = (cy * h - crop_top) / side
            inside_square = .0 <= crop_x <= 1.0 and .0 <= crop_y <= 1.0
            suggestions.append({
                "focusX": round(cx, 5), "focusY": round(cy, 5),
                "squareCropFocusX": round(crop_x, 5) if inside_square else None,
                "squareCropFocusY": round(crop_y, 5) if inside_square else None,
                "insideSquareCrop": inside_square,
                "confidence": round(score, 5),
                "relativeArea": round(area, 5),
                "bboxNormalized": [
                    round(max(0., min(1., v)), 5)
                    for v in (x0/w, y0/h, x1/w, y1/h)
                ],
                "approved": False,
            })
        suggestions.sort(
            key=lambda obj: (obj["confidence"], obj["relativeArea"]),
            reverse=True,
        )
        frames.append({
            "atSeconds": round(float(t), 5),
            "width": w, "height": h,
            "candidates": suggestions[:4],
        })
    return {
        "status": "SUGGESTIONS_REQUIRE_EDITOR_REVIEW",
        "evidence": "MODEL_PREDICTED_NOT_VERIFIED",
        "frames": frames,
        "detector": "anime-face-detector-yolov3-cpu",
        "warning": (
            "Source coordinates are normalized; square crop suggestions "
            "assume approved centered cover crop and need source-frame "
            "review. No actor identity or persistent tracking is inferred. "
            "V3VerifiedFocus must still be explicitly approved by an editor."
        ),
    }
