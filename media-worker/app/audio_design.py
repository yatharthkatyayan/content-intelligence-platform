from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf


DEFAULT_SAMPLE_RATE = 48000


def _stereo(mono: np.ndarray) -> np.ndarray:
    return np.column_stack([mono, mono]).astype(np.float32)


def _fade(audio: np.ndarray, sample_rate: int, seconds: float = 0.08) -> np.ndarray:
    if audio.size == 0:
        return audio
    fade_samples = min(len(audio) // 2, int(round(seconds * sample_rate)))
    if fade_samples <= 0:
        return audio
    envelope = np.ones(len(audio), dtype=np.float32)
    envelope[:fade_samples] = np.linspace(0.0, 1.0, fade_samples, dtype=np.float32)
    envelope[-fade_samples:] = np.linspace(1.0, 0.0, fade_samples, dtype=np.float32)
    return audio * envelope


def _tone(
    frequency_hz: float,
    duration_seconds: float,
    sample_rate: int,
    amplitude: float,
    decay: float | None = None,
) -> np.ndarray:
    count = max(1, int(round(duration_seconds * sample_rate)))
    t = np.arange(count, dtype=np.float32) / float(sample_rate)
    wave = np.sin(2.0 * np.pi * frequency_hz * t).astype(np.float32)
    if decay is not None:
        wave *= np.exp(-decay * t).astype(np.float32)
    return wave * amplitude


def _multi_tone(
    frequencies_hz: tuple[float, ...],
    duration_seconds: float,
    sample_rate: int,
    amplitude: float,
    decay: float | None = None,
) -> np.ndarray:
    layers = [
        _tone(
            frequency,
            duration_seconds,
            sample_rate,
            amplitude / max(1, len(frequencies_hz)),
            decay,
        )
        for frequency in frequencies_hz
    ]
    return np.sum(np.vstack(layers), axis=0).astype(np.float32)


def _pitch_sweep(
    start_hz: float,
    end_hz: float,
    duration_seconds: float,
    sample_rate: int,
    amplitude: float,
    decay: float | None = None,
) -> np.ndarray:
    count = max(1, int(round(duration_seconds * sample_rate)))
    t = np.arange(count, dtype=np.float32) / float(sample_rate)
    phase = 2.0 * np.pi * (
        start_hz * t
        + 0.5 * (end_hz - start_hz) * (t * t / duration_seconds)
    )
    wave = np.sin(phase).astype(np.float32)
    if decay is not None:
        wave *= np.exp(-decay * t).astype(np.float32)
    return wave * amplitude


def generate_roast_bed(
    duration_seconds: float,
    output_path: Path,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
) -> None:
    """Generate a subtle original percussive roast bed.

    It is intentionally non-melodic and low-density so narration/source audio
    stays dominant. This is a prototype bed that can later be replaced by a
    curated music asset without changing the mixing API.
    """
    if duration_seconds <= 0:
        raise ValueError("Background bed duration must be positive")

    total = int(round(duration_seconds * sample_rate))
    audio = np.zeros(total, dtype=np.float32)
    bpm = 92.0
    beat_seconds = 60.0 / bpm
    rng = np.random.default_rng(AML_AUDIO_SEED)

    beat = 0
    while True:
        beat_time = beat * beat_seconds
        if beat_time >= duration_seconds:
            break
        start = int(round(beat_time * sample_rate))

        # Soft low kick on beats 1/3.
        if beat % 2 == 0:
            kick = _tone(56.0, 0.22, sample_rate, 0.24, decay=14.0)
            end = min(total, start + len(kick))
            audio[start:end] += kick[: end - start]

        # Short dry click on every beat.
        click_len = int(round(0.035 * sample_rate))
        if start + click_len <= total:
            click = rng.normal(0.0, 0.035, click_len).astype(np.float32)
            click *= np.exp(
                -np.linspace(0.0, 5.0, click_len, dtype=np.float32)
            )
            audio[start : start + click_len] += click

        # Tiny off-beat hat.
        off_time = beat_time + beat_seconds * 0.5
        off_start = int(round(off_time * sample_rate))
        hat_len = int(round(0.045 * sample_rate))
        if off_start + hat_len <= total:
            hat = rng.normal(0.0, 0.025, hat_len).astype(np.float32)
            hat *= np.exp(
                -np.linspace(0.0, 7.0, hat_len, dtype=np.float32)
            )
            audio[off_start : off_start + hat_len] += hat
        beat += 1

    # Very low bass pulse every four beats.
    bar_seconds = beat_seconds * 4.0
    bar_time = 0.0
    while bar_time < duration_seconds:
        start = int(round(bar_time * sample_rate))
        bass = _tone(82.0, 0.34, sample_rate, 0.09, decay=7.0)
        end = min(total, start + len(bass))
        audio[start:end] += bass[: end - start]
        bar_time += bar_seconds

    audio = np.clip(audio, -0.85, 0.85)
    audio = _fade(audio, sample_rate, seconds=0.45)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(output_path), _stereo(audio), sample_rate)


def generate_roast_bed_v2(
    duration_seconds: float,
    output_path: Path,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
) -> None:
    """Generate a warmer, more musical low-key roast bed for final-polish tests."""
    if duration_seconds <= 0:
        raise ValueError("Background bed duration must be positive")

    total = int(round(duration_seconds * sample_rate))
    audio = np.zeros(total, dtype=np.float32)
    rng = np.random.default_rng(AML_AUDIO_SEED + 11)

    bpm = 88.0
    beat_seconds = 60.0 / bpm
    bar_seconds = beat_seconds * 4.0

    # Muted kick / rim / hat groove.
    beat_index = 0
    while True:
        beat_time = beat_index * beat_seconds
        if beat_time >= duration_seconds:
            break

        start = int(round(beat_time * sample_rate))

        if beat_index % 4 in (0, 2):
            kick = _pitch_sweep(
                86.0,
                48.0,
                0.26,
                sample_rate,
                0.18,
                decay=11.0,
            )
            end = min(total, start + len(kick))
            audio[start:end] += kick[: end - start]

        if beat_index % 4 in (1, 3):
            rim_len = int(round(0.055 * sample_rate))
            rim = rng.normal(0.0, 0.020, rim_len).astype(np.float32)
            rim *= np.exp(
                -np.linspace(0.0, 8.0, rim_len, dtype=np.float32)
            )
            rim += _tone(
                720.0,
                0.055,
                sample_rate,
                0.055,
                decay=35.0,
            )
            end = min(total, start + len(rim))
            audio[start:end] += rim[: end - start]

        off_start = int(round((beat_time + beat_seconds * 0.5) * sample_rate))
        hat_len = int(round(0.035 * sample_rate))
        if off_start < total:
            hat = rng.normal(0.0, 0.012, hat_len).astype(np.float32)
            hat *= np.exp(
                -np.linspace(0.0, 10.0, hat_len, dtype=np.float32)
            )
            end = min(total, off_start + len(hat))
            audio[off_start:end] += hat[: end - off_start]

        beat_index += 1

    # A restrained minor-key sub motif every bar. Kept low so it reads as
    # musical glue, not foreground melody.
    motif = (55.0, 55.0, 49.0, 46.25)
    bar_index = 0
    bar_time = 0.0
    while bar_time < duration_seconds:
        root = motif[bar_index % len(motif)]
        for step, multiplier in enumerate((1.0, 1.5, 2.0)):
            note_time = bar_time + beat_seconds * step
            if note_time >= duration_seconds:
                break
            start = int(round(note_time * sample_rate))
            bass = _tone(
                root * multiplier,
                min(0.38, beat_seconds * 0.58),
                sample_rate,
                0.035 if multiplier > 1.0 else 0.060,
                decay=5.5,
            )
            end = min(total, start + len(bass))
            audio[start:end] += bass[: end - start]
        bar_index += 1
        bar_time += bar_seconds

    audio = np.clip(audio, -0.80, 0.80)
    audio = _fade(audio, sample_rate, seconds=0.65)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(output_path), _stereo(audio), sample_rate)


AML_AUDIO_SEED = 20261003


def generate_sfx(
    effect_type: str,
    output_path: Path,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
) -> None:
    effect = effect_type.upper().strip()

    if effect == "CASH_STING":
        coin = _multi_tone(
            (1320.0, 1760.0, 2410.0),
            0.17,
            sample_rate,
            0.38,
            decay=18.0,
        )
        sparkle = _pitch_sweep(
            1800.0,
            2950.0,
            0.13,
            sample_rate,
            0.14,
            decay=16.0,
        )
        gap = np.zeros(int(round(0.045 * sample_rate)), dtype=np.float32)
        mono = np.concatenate([coin, gap, sparkle])

    elif effect == "CLOCK_DOUBLE":
        tick = _multi_tone(
            (980.0, 1470.0),
            0.065,
            sample_rate,
            0.28,
            decay=30.0,
        )
        gap = np.zeros(int(round(0.085 * sample_rate)), dtype=np.float32)
        tock = _multi_tone(
            (760.0, 1140.0),
            0.075,
            sample_rate,
            0.24,
            decay=28.0,
        )
        mono = np.concatenate([tick, gap, tock])

    elif effect == "IMPACT_DROP":
        body = _pitch_sweep(
            92.0,
            42.0,
            0.52,
            sample_rate,
            0.55,
            decay=7.0,
        )
        click = _multi_tone(
            (210.0, 420.0),
            0.08,
            sample_rate,
            0.16,
            decay=22.0,
        )
        mono = np.zeros(max(len(body), len(click)), dtype=np.float32)
        mono[: len(body)] += body
        mono[: len(click)] += click

    elif effect == "EQUIP_GLINT":
        sweep = _pitch_sweep(
            680.0,
            2300.0,
            0.30,
            sample_rate,
            0.20,
            decay=5.0,
        )
        shine = _multi_tone(
            (1560.0, 2340.0, 3120.0),
            0.24,
            sample_rate,
            0.16,
            decay=13.0,
        )
        mono = np.zeros(max(len(sweep), len(shine)), dtype=np.float32)
        mono[: len(sweep)] += sweep
        mono[: len(shine)] += shine

    elif effect == "VICTORY_TAG":
        notes: list[np.ndarray] = []
        for frequency, amplitude in (
            (349.23, 0.10),
            (440.00, 0.11),
            (523.25, 0.12),
        ):
            notes.append(
                _multi_tone(
                    (frequency, frequency * 2.0),
                    0.18,
                    sample_rate,
                    amplitude,
                    decay=5.5,
                )
            )
            notes.append(
                np.zeros(
                    int(round(0.028 * sample_rate)),
                    dtype=np.float32,
                )
            )
        mono = np.concatenate(notes)

    elif effect == "CASH_TICK":
        first = _tone(1450.0, 0.08, sample_rate, 0.32, decay=22.0)
        second = _tone(1900.0, 0.10, sample_rate, 0.25, decay=20.0)
        gap = np.zeros(int(round(0.055 * sample_rate)), dtype=np.float32)
        mono = np.concatenate([first, gap, second])

    elif effect == "TIMER_TICK":
        mono = _tone(1050.0, 0.075, sample_rate, 0.30, decay=28.0)

    elif effect == "BASS_HIT":
        low = _tone(58.0, 0.48, sample_rate, 0.55, decay=8.0)
        harmonic = _tone(116.0, 0.25, sample_rate, 0.16, decay=11.0)
        mono = np.zeros(max(len(low), len(harmonic)), dtype=np.float32)
        mono[: len(low)] += low
        mono[: len(harmonic)] += harmonic

    elif effect == "EQUIP_STING":
        a = _tone(520.0, 0.11, sample_rate, 0.20, decay=12.0)
        b = _tone(780.0, 0.13, sample_rate, 0.22, decay=12.0)
        c = _tone(1170.0, 0.18, sample_rate, 0.24, decay=10.0)
        gap = np.zeros(int(round(0.035 * sample_rate)), dtype=np.float32)
        mono = np.concatenate([a, gap, b, gap, c])

    elif effect == "MOCK_VICTORY":
        notes = []
        for frequency in (392.0, 523.25, 659.25):
            notes.append(_tone(frequency, 0.16, sample_rate, 0.16, decay=6.0))
            notes.append(np.zeros(int(round(0.025 * sample_rate)), dtype=np.float32))
        mono = np.concatenate(notes)

    elif effect == "LOW_HIT":
        mono = _tone(46.0, 0.60, sample_rate, 0.50, decay=6.0)

    else:
        raise ValueError(f"Unsupported sound effect type: {effect_type}")

    mono = np.asarray(mono, dtype=np.float32)
    mono = _fade(mono, sample_rate, seconds=0.01)
    mono = np.clip(mono, -0.90, 0.90)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(output_path), _stereo(mono), sample_rate)
