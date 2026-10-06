from __future__ import annotations

import base64
import gc
from dataclasses import dataclass
from pathlib import Path


MIN_SHOT_SECONDS = 0.70
MAX_SHOTS_PER_SCENE = 16
MAX_VISUAL_CONTEXT_SAMPLES = 60
VISUAL_CONTEXT_WIDTH = 480
VISUAL_CONTEXT_JPEG_QUALITY = 72

FACE_SCORE_THRESHOLD = 0.45
LEFT_THRESHOLD = 0.40
RIGHT_THRESHOLD = 0.60
MULTI_FACE_SPREAD_THRESHOLD = 0.34


@dataclass(frozen=True)
class ShotDecision:
    start_time_seconds: float
    end_time_seconds: float
    framing: str
    motion: str
    face_count: int
    focus_x: float | None
    confidence: float | None


@dataclass(frozen=True)
class VisualContextSample:
    shot_start_time_seconds: float
    shot_end_time_seconds: float
    sample_time_seconds: float
    mime_type: str
    base64_data: str


def _round_millis(value: float) -> float:
    return round(float(value), 3)


def _merge_short_ranges(
    ranges: list[tuple[float, float]],
    max_ranges: int = MAX_SHOTS_PER_SCENE,
) -> list[tuple[float, float]]:
    cleaned = [(start, end) for start, end in ranges if end > start]
    if not cleaned:
        return []

    merged: list[tuple[float, float]] = []
    index = 0

    while index < len(cleaned):
        start, end = cleaned[index]
        duration = end - start

        if duration < MIN_SHOT_SECONDS and index + 1 < len(cleaned):
            _, next_end = cleaned[index + 1]
            merged.append((start, next_end))
            index += 2
            continue

        if duration < MIN_SHOT_SECONDS and merged:
            prev_start, _ = merged[-1]
            merged[-1] = (prev_start, end)
        else:
            merged.append((start, end))

        index += 1

    while len(merged) > max_ranges:
        smallest = min(
            range(len(merged)),
            key=lambda i: merged[i][1] - merged[i][0],
        )

        if smallest == 0:
            a = merged[0]
            b = merged[1]
            merged[0:2] = [(a[0], b[1])]
        else:
            a = merged[smallest - 1]
            b = merged[smallest]
            merged[smallest - 1:smallest + 1] = [(a[0], b[1])]

    return merged


def _detect_shot_ranges(
    source_file: Path,
    start_time_seconds: float,
    end_time_seconds: float,
    max_ranges: int,
) -> list[tuple[float, float]]:
    if end_time_seconds <= start_time_seconds:
        return []

    from scenedetect import AdaptiveDetector, detect

    scenes = detect(
        str(source_file),
        AdaptiveDetector(min_scene_len=12),
        start_time=float(start_time_seconds),
        end_time=float(end_time_seconds),
        start_in_scene=True,
        show_progress=False,
        backend="opencv",
    )

    ranges = [
        (
            max(start_time_seconds, scene_start.get_seconds()),
            min(end_time_seconds, scene_end.get_seconds()),
        )
        for scene_start, scene_end in scenes
        if scene_end.get_seconds() > scene_start.get_seconds()
    ]

    if not ranges:
        ranges = [(start_time_seconds, end_time_seconds)]

    return _merge_short_ranges(
        ranges,
        max_ranges=max_ranges,
    )


def _choose_edit(
    boxes: list[list[float]],
    width: int,
    duration: float,
) -> tuple[str, str, int, float | None, float | None]:
    usable = [
        box
        for box in boxes
        if len(box) >= 5 and float(box[4]) >= FACE_SCORE_THRESHOLD
    ]

    if not usable or width <= 0:
        return "PORTRAIT_CENTER", "STATIC", 0, None, None

    centers = [
        ((float(box[0]) + float(box[2])) / 2.0) / width
        for box in usable
    ]
    areas = [
        max(
            1.0,
            (float(box[2]) - float(box[0]))
            * (float(box[3]) - float(box[1])),
        )
        for box in usable
    ]
    scores = [float(box[4]) for box in usable]

    dominant = max(
        range(len(usable)),
        key=lambda i: areas[i] * scores[i],
    )
    focus_x = centers[dominant]

    if len(usable) >= 2:
        spread = max(centers) - min(centers)

        if spread >= MULTI_FACE_SPREAD_THRESHOLD and duration >= 1.6:
            motion = "PAN_RIGHT" if focus_x <= 0.5 else "PAN_LEFT"
            return (
                "PORTRAIT_CENTER",
                motion,
                len(usable),
                focus_x,
                scores[dominant],
            )

    if focus_x < LEFT_THRESHOLD:
        framing = "PORTRAIT_LEFT"
    elif focus_x > RIGHT_THRESHOLD:
        framing = "PORTRAIT_RIGHT"
    else:
        framing = "PORTRAIT_CENTER"

    return (
        framing,
        "STATIC",
        len(usable),
        focus_x,
        scores[dominant],
    )


def analyze_shots(
    source_file: Path,
    start_time_seconds: float,
    end_time_seconds: float,
) -> list[ShotDecision]:
    if end_time_seconds <= start_time_seconds:
        return []

    import cv2

    ranges = _detect_shot_ranges(
        source_file,
        start_time_seconds,
        end_time_seconds,
        max_ranges=MAX_SHOTS_PER_SCENE,
    )

    detector = None

    try:
        try:
            from anime_face_detector import create_detector

            detector = create_detector(
                "yolov3",
                device="cpu",
                flip_test=False,
            )
        except Exception as exc:
            print(
                "[ANIME-SHOT] Face detector unavailable; "
                f"using centered framing. error={exc}",
                flush=True,
            )

        capture = cv2.VideoCapture(str(source_file))

        if not capture.isOpened():
            raise RuntimeError(
                f"Unable to open source for shot analysis: {source_file}"
            )

        try:
            decisions: list[ShotDecision] = []

            for start, end in ranges:
                midpoint = (start + end) / 2.0
                capture.set(
                    cv2.CAP_PROP_POS_MSEC,
                    midpoint * 1000.0,
                )

                ok, frame = capture.read()
                boxes: list[list[float]] = []

                if ok and frame is not None and detector is not None:
                    try:
                        predictions = detector(frame)
                        boxes = [
                            prediction["bbox"].tolist()
                            for prediction in predictions
                            if "bbox" in prediction
                        ]
                    except Exception as exc:
                        print(
                            "[ANIME-SHOT] Face detection failed at "
                            f"{midpoint:.3f}s: {exc}",
                            flush=True,
                        )

                width = (
                    int(frame.shape[1])
                    if ok and frame is not None
                    else 0
                )

                framing, motion, count, focus_x, confidence = _choose_edit(
                    boxes,
                    width,
                    end - start,
                )

                decisions.append(
                    ShotDecision(
                        _round_millis(start),
                        _round_millis(end),
                        framing,
                        motion,
                        count,
                        None if focus_x is None else round(focus_x, 4),
                        None if confidence is None else round(confidence, 4),
                    )
                )

            return decisions
        finally:
            capture.release()
    finally:
        detector = None
        gc.collect()

        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass


def sample_visual_context(
    source_file: Path,
    start_time_seconds: float,
    end_time_seconds: float,
    max_samples: int = MAX_VISUAL_CONTEXT_SAMPLES,
) -> list[VisualContextSample]:
    """
    Return a small chronological set of representative JPEG frames for the
    Creative Director.

    This is intentionally semantic-input infrastructure, not an editing rule.
    The AI sees what actually happens inside subtitle-free/action footage and
    remains free to decide which source scenes belong in the final Short.
    """
    if end_time_seconds <= start_time_seconds:
        return []

    import cv2

    requested = max(
        1,
        min(
            int(max_samples),
            MAX_VISUAL_CONTEXT_SAMPLES,
        ),
    )

    # Keep more candidate shots than final samples so temporal/shot diversity
    # survives before the final evenly distributed selection.
    ranges = _detect_shot_ranges(
        source_file,
        start_time_seconds,
        end_time_seconds,
        max_ranges=max(requested * 3, requested),
    )

    if not ranges:
        return []

    if len(ranges) <= requested:
        selected_ranges = ranges
    elif requested == 1:
        selected_ranges = [ranges[len(ranges) // 2]]
    else:
        indices = [
            round(
                index * (len(ranges) - 1)
                / (requested - 1)
            )
            for index in range(requested)
        ]

        seen: set[int] = set()
        selected_ranges = []

        for index in indices:
            if index not in seen:
                seen.add(index)
                selected_ranges.append(ranges[index])

    capture = cv2.VideoCapture(str(source_file))

    if not capture.isOpened():
        raise RuntimeError(
            f"Unable to open source for visual context: {source_file}"
        )

    try:
        samples: list[VisualContextSample] = []

        for start, end in selected_ranges:
            midpoint = (start + end) / 2.0

            capture.set(
                cv2.CAP_PROP_POS_MSEC,
                midpoint * 1000.0,
            )

            ok, frame = capture.read()

            if not ok or frame is None:
                continue

            height, width = frame.shape[:2]

            if width > VISUAL_CONTEXT_WIDTH:
                scale = VISUAL_CONTEXT_WIDTH / float(width)
                frame = cv2.resize(
                    frame,
                    (
                        VISUAL_CONTEXT_WIDTH,
                        max(
                            1,
                            int(round(height * scale)),
                        ),
                    ),
                    interpolation=cv2.INTER_AREA,
                )

            encoded_ok, encoded = cv2.imencode(
                ".jpg",
                frame,
                [
                    int(cv2.IMWRITE_JPEG_QUALITY),
                    VISUAL_CONTEXT_JPEG_QUALITY,
                ],
            )

            if not encoded_ok:
                continue

            samples.append(
                VisualContextSample(
                    shot_start_time_seconds=_round_millis(start),
                    shot_end_time_seconds=_round_millis(end),
                    sample_time_seconds=_round_millis(midpoint),
                    mime_type="image/jpeg",
                    base64_data=base64.b64encode(
                        encoded.tobytes()
                    ).decode("ascii"),
                )
            )

        return samples
    finally:
        capture.release()
        gc.collect()
