from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Protocol


class TextToSpeechEngine(Protocol):
    name: str

    def synthesize(self, text: str, output_path: Path) -> None:
        ...


class EspeakTtsEngine:
    name = "espeak"

    def synthesize(self, text: str, output_path: Path) -> None:
        voice = os.getenv("ESPEAK_VOICE", "en")
        speed = os.getenv("ESPEAK_SPEED", "165")
        completed = subprocess.run(
            ["espeak-ng", "-v", voice, "-s", speed, "-w", str(output_path), text],
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr.strip() or "espeak-ng failed")


class KokoroTtsEngine:
    name = "kokoro"

    def __init__(self) -> None:
        self.lang_code = os.getenv("KOKORO_LANG_CODE", "a")
        self.voice = os.getenv("KOKORO_VOICE", "af_heart")
        self.speed = float(os.getenv("KOKORO_SPEED", "1.0"))

    @staticmethod
    @lru_cache(maxsize=4)
    def _pipeline(lang_code: str):
        from kokoro import KPipeline
        return KPipeline(lang_code=lang_code)

    def synthesize(self, text: str, output_path: Path) -> None:
        import numpy as np
        import soundfile as sf

        pipeline = self._pipeline(self.lang_code)
        chunks = []
        for _, _, audio in pipeline(text, voice=self.voice, speed=self.speed):
            if hasattr(audio, "detach"):
                audio = audio.detach().cpu().numpy()
            chunks.append(np.asarray(audio, dtype=np.float32).reshape(-1))

        if not chunks:
            raise RuntimeError("Kokoro produced no audio")

        combined = np.concatenate(chunks)
        sf.write(str(output_path), combined, 24000)


@lru_cache(maxsize=1)
def get_tts_engine() -> TextToSpeechEngine:
    engine_name = os.getenv("TTS_ENGINE", "espeak").strip().lower()
    if engine_name == "espeak":
        return EspeakTtsEngine()
    if engine_name == "kokoro":
        return KokoroTtsEngine()
    raise RuntimeError(f"Unsupported TTS_ENGINE: {engine_name}")


def synthesize_speech(text: str, output_path: Path) -> str:
    engine = get_tts_engine()
    engine.synthesize(text, output_path)
    return engine.name
