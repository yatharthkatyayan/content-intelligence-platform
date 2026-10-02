from __future__ import annotations

import argparse
from pathlib import Path

from .main import MEDIA_ROOT, generate_voiceover
from .tts_engine import release_tts_resources


DEFAULT_VOICES = (
    "am_michael",
    "am_puck",
    "am_fenrir",
)

DEFAULT_TEXT = (
    "My boy Toji did NOT just outclass Gojo. "
    "Bro pre-installed the debuffs... then queued the one-v-one. "
    "Meanwhile? My boy wasn't training. "
    "He was watching boats... outsourcing the boss fight. "
    "And when Gojo came back? His plan said leave. "
    "His ego said stay."
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render short Kokoro voice auditions for roast narration."
    )
    parser.add_argument(
        "--voices",
        nargs="+",
        default=list(DEFAULT_VOICES),
        help="Kokoro voice IDs to audition.",
    )
    parser.add_argument(
        "--playback-rate",
        type=float,
        default=1.15,
        help="Final narration playback rate.",
    )
    parser.add_argument(
        "--text",
        default=DEFAULT_TEXT,
        help="Text to render for every voice.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(MEDIA_ROOT / "audio" / "voice-auditions"),
        help="Directory for generated WAV files.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        for voice in args.voices:
            output_path = output_dir / f"toji-roast-{voice}.wav"
            print(
                f"[VOICE-AUDITION] rendering voice={voice} "
                f"playbackRate={args.playback_rate:.2f}",
                flush=True,
            )
            generate_voiceover(
                args.text,
                output_path,
                args.playback_rate,
                voice,
            )
            print(
                f"[VOICE-AUDITION] wrote {output_path}",
                flush=True,
            )
    finally:
        release_tts_resources()


if __name__ == "__main__":
    main()
