from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf


FRAME_SECONDS = 0.020
HOP_SECONDS = 0.010
MIN_ABSOLUTE_RMS = 0.0025
RELATIVE_RMS_RATIO = 0.075
MAX_MERGE_GAP_SECONDS = 0.090
EDGE_PADDING_SECONDS = 0.035


@dataclass(frozen=True)
class SpeechInterval:
    start_seconds: float
    end_seconds: float

    @property
    def duration_seconds(self) -> float:
        return max(0.0, self.end_seconds - self.start_seconds)


def detect_speech_intervals(audio_path: Path) -> list[SpeechInterval]:
    """Detect voiced regions in generated TTS audio.

    This intentionally does not attempt ASR. We already know the narration
    text. The goal is to remove real pauses from the caption timing budget so
    captions advance with the 1.5x narration instead of drifting through
    silence.
    """
    if not audio_path.exists():
        return []

    audio, sample_rate = sf.read(str(audio_path), always_2d=True, dtype="float32")
    if audio.size == 0 or sample_rate <= 0:
        return []

    mono = np.mean(audio, axis=1)
    duration_seconds = len(mono) / float(sample_rate)
    if duration_seconds <= 0:
        return []

    frame_size = max(1, int(round(FRAME_SECONDS * sample_rate)))
    hop_size = max(1, int(round(HOP_SECONDS * sample_rate)))

    rms_values: list[float] = []
    frame_starts: list[int] = []

    for start in range(0, len(mono), hop_size):
        end = min(len(mono), start + frame_size)
        frame = mono[start:end]
        if frame.size == 0:
            continue
        rms = float(np.sqrt(np.mean(np.square(frame), dtype=np.float64)))
        rms_values.append(rms)
        frame_starts.append(start)
        if end >= len(mono):
            break

    if not rms_values:
        return [SpeechInterval(0.0, duration_seconds)]

    rms_array = np.asarray(rms_values, dtype=np.float32)
    reference = float(np.percentile(rms_array, 95))
    threshold = max(MIN_ABSOLUTE_RMS, reference * RELATIVE_RMS_RATIO)
    active = rms_array >= threshold

    raw_intervals: list[SpeechInterval] = []
    active_start: int | None = None

    for index, is_active in enumerate(active):
        if is_active and active_start is None:
            active_start = index
        elif not is_active and active_start is not None:
            raw_intervals.append(
                _interval_from_frames(
                    active_start,
                    index - 1,
                    frame_starts,
                    frame_size,
                    sample_rate,
                    duration_seconds,
                )
            )
            active_start = None

    if active_start is not None:
        raw_intervals.append(
            _interval_from_frames(
                active_start,
                len(active) - 1,
                frame_starts,
                frame_size,
                sample_rate,
                duration_seconds,
            )
        )

    if not raw_intervals:
        return [SpeechInterval(0.0, duration_seconds)]

    padded = [
        SpeechInterval(
            max(0.0, interval.start_seconds - EDGE_PADDING_SECONDS),
            min(duration_seconds, interval.end_seconds + EDGE_PADDING_SECONDS),
        )
        for interval in raw_intervals
    ]

    merged: list[SpeechInterval] = []
    for interval in padded:
        if not merged:
            merged.append(interval)
            continue

        previous = merged[-1]
        gap = interval.start_seconds - previous.end_seconds
        if gap <= MAX_MERGE_GAP_SECONDS:
            merged[-1] = SpeechInterval(
                previous.start_seconds,
                max(previous.end_seconds, interval.end_seconds),
            )
        else:
            merged.append(interval)

    return merged



def locate_active_offset(
    intervals: list[SpeechInterval],
    active_offset_seconds: float,
    prefer_next_interval_at_boundary: bool = False,
) -> tuple[int, float]:
    """Resolve cumulative voiced-time offset to interval index + wall-clock time."""
    if not intervals:
        return 0, max(0.0, active_offset_seconds)

    remaining = max(0.0, active_offset_seconds)
    epsilon = 1e-9

    for index, interval in enumerate(intervals):
        duration = interval.duration_seconds
        at_boundary = abs(remaining - duration) <= epsilon
        if remaining < duration - epsilon:
            return index, interval.start_seconds + remaining
        if at_boundary:
            if prefer_next_interval_at_boundary and index + 1 < len(intervals):
                return index + 1, intervals[index + 1].start_seconds
            return index, interval.end_seconds
        remaining -= duration

    return len(intervals) - 1, intervals[-1].end_seconds


def active_offset_to_wall_time(
    intervals: list[SpeechInterval],
    active_offset_seconds: float,
) -> float:
    if not intervals:
        return max(0.0, active_offset_seconds)

    remaining = max(0.0, active_offset_seconds)
    for interval in intervals:
        duration = interval.duration_seconds
        if remaining <= duration:
            return interval.start_seconds + remaining
        remaining -= duration

    return intervals[-1].end_seconds


def total_active_duration(intervals: list[SpeechInterval]) -> float:
    return sum(interval.duration_seconds for interval in intervals)


def _interval_from_frames(
    first_index: int,
    last_index: int,
    frame_starts: list[int],
    frame_size: int,
    sample_rate: int,
    duration_seconds: float,
) -> SpeechInterval:
    start_sample = frame_starts[first_index]
    end_sample = min(
        int(round(duration_seconds * sample_rate)),
        frame_starts[last_index] + frame_size,
    )
    return SpeechInterval(
        start_sample / float(sample_rate),
        end_sample / float(sample_rate),
    )


def trim_audio_to_speech(
    input_path: Path,
    output_path: Path,
    preserve_edge_seconds: float = 0.015,
) -> None:
    """Trim generated TTS edge silence while preserving internal expression.

    Explicit pause plans need deterministic gaps between beats. Kokoro can add
    its own leading/trailing silence, so each beat is trimmed to detected speech
    before the requested pause is inserted. A tiny edge pad protects consonants.
    """
    audio, sample_rate = sf.read(
        str(input_path),
        always_2d=True,
        dtype="float32",
    )
    if audio.size == 0 or sample_rate <= 0:
        raise ValueError(f"Cannot trim empty audio: {input_path}")

    intervals = detect_speech_intervals(input_path)
    if not intervals:
        sf.write(str(output_path), audio, sample_rate)
        return

    trim_padding = max(
        0.0,
        EDGE_PADDING_SECONDS - max(0.0, preserve_edge_seconds),
    )
    start_seconds = min(
        intervals[-1].end_seconds,
        intervals[0].start_seconds + trim_padding,
    )
    end_seconds = max(
        start_seconds,
        intervals[-1].end_seconds - trim_padding,
    )

    start_sample = max(
        0,
        int(round(start_seconds * sample_rate)),
    )
    end_sample = min(
        len(audio),
        int(round(end_seconds * sample_rate)),
    )

    if end_sample <= start_sample:
        sf.write(str(output_path), audio, sample_rate)
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(
        str(output_path),
        audio[start_sample:end_sample],
        sample_rate,
    )


def concatenate_audio_with_pauses(
    audio_paths: list[Path],
    pause_after_seconds: list[float],
    output_path: Path,
) -> None:
    """Concatenate narration beats with deterministic silence between them."""
    if not audio_paths:
        raise ValueError("At least one narration beat is required")
    if len(audio_paths) != len(pause_after_seconds):
        raise ValueError(
            "pause_after_seconds must match the narration beat count"
        )

    chunks: list[np.ndarray] = []
    expected_sample_rate: int | None = None
    expected_channels: int | None = None

    for index, (audio_path, pause_seconds) in enumerate(
        zip(audio_paths, pause_after_seconds, strict=True)
    ):
        if pause_seconds < 0:
            raise ValueError("Narration pauses cannot be negative")

        audio, sample_rate = sf.read(
            str(audio_path),
            always_2d=True,
            dtype="float32",
        )
        if audio.size == 0:
            raise ValueError(f"Empty narration beat: {audio_path}")

        channels = audio.shape[1]
        if expected_sample_rate is None:
            expected_sample_rate = sample_rate
            expected_channels = channels
        elif (
            sample_rate != expected_sample_rate
            or channels != expected_channels
        ):
            raise ValueError(
                "Narration beats must share sample rate and channel count"
            )

        chunks.append(audio)

        if pause_seconds > 0:
            pause_samples = int(
                round(pause_seconds * expected_sample_rate)
            )
            chunks.append(
                np.zeros(
                    (pause_samples, expected_channels),
                    dtype=np.float32,
                )
            )

    combined = np.concatenate(chunks, axis=0)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(
        str(output_path),
        combined,
        expected_sample_rate,
    )
