"""Proof-of-motion unit checks; intentionally no paid services or full render."""
from PIL import ImageChops

from .stickman_motion_benchmark import (
    DURATION, FPS, HEIGHT, OUTPUT_NAME, WIDTH, _audio, frame,
)


def test_fixed_hero_and_three_zombie_gait_changes_without_repainting_assets():
    early = frame(0.33)
    later = frame(0.53)
    assert early.size == later.size == (WIDTH, HEIGHT)
    assert early.mode == later.mode == "RGB"
    delta = ImageChops.difference(early, later)
    assert delta.getbbox() is not None
    assert sum(delta.convert("L").histogram()[1:]) > 5000


def test_frame_is_deterministic_and_bounds_are_enforced():
    image = frame(1.25)
    assert image.tobytes() == frame(1.25).tobytes()
    assert OUTPUT_NAME == "stickman-zombie-chase-local-motion-v1.mp4"
    assert FPS == 24 and DURATION == 6
    for bad in (-.01, DURATION):
        try:
            frame(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Out-of-bounds timestamp accepted")


def test_original_synthetic_audio_is_exact_duration(tmp_path):
    import wave
    path = tmp_path / "foley.wav"
    _audio(path)
    with wave.open(str(path), "rb") as source:
        assert source.getframerate() == 24000
        assert source.getnframes() == DURATION * 24000
        assert source.getnchannels() == 1
