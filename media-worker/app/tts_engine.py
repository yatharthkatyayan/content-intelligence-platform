from __future__ import annotations

import gc
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from typing import Protocol


class TextToSpeechEngine(Protocol):
    name: str

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: str | None = None,
    ) -> None:
        ...


class EspeakTtsEngine:
    name = "espeak"

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: str | None = None,
    ) -> None:
        selected_voice = voice or os.getenv("ESPEAK_VOICE", "en")
        speed = os.getenv("ESPEAK_SPEED", "165")
        completed = subprocess.run(
            [
                "espeak-ng",
                "-v",
                selected_voice,
                "-s",
                speed,
                "-w",
                str(output_path),
                text,
            ],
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
        self.voice = os.getenv("KOKORO_VOICE", "am_michael")
        self.speed = float(os.getenv("KOKORO_SPEED", "1.0"))

    @staticmethod
    @lru_cache(maxsize=4)
    def _pipeline(lang_code: str):
        from kokoro import KPipeline
        return KPipeline(lang_code=lang_code)

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: str | None = None,
    ) -> None:
        import numpy as np
        import soundfile as sf

        pipeline = self._pipeline(self.lang_code)
        selected_voice = (voice or self.voice).strip()
        chunks = []
        for _, _, audio in pipeline(
            text,
            voice=selected_voice,
            speed=self.speed,
        ):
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


def synthesize_speech(
    text: str,
    output_path: Path,
    voice: str | None = None,
) -> str:
    engine = get_tts_engine()
    engine.synthesize(text, output_path, voice=voice)
    return engine.name


def release_tts_resources() -> None:
    """Release cached TTS model state after a creative render job.

    Kokoro is intentionally cached while a single render job is producing its
    narration clips, but on the 8 GB local worker we do not want those model
    weights competing with the next WhisperX subprocess. Clearing both caches
    drops the long-lived references; garbage collection then releases Python
    objects and framework tensors. On Linux/glibc workers, malloc_trim asks the
    allocator to return releasable free heap pages to the operating system.
    """
    KokoroTtsEngine._pipeline.cache_clear()
    get_tts_engine.cache_clear()

    gc.collect()

    # Do not import torch just for cleanup. If Kokoro loaded it already, release
    # any cached CUDA allocator blocks as well. This is harmless on CPU-only
    # development machines.
    torch = sys.modules.get("torch")
    if torch is not None:
        cuda = getattr(torch, "cuda", None)
        if cuda is not None:
            try:
                if cuda.is_available():
                    cuda.empty_cache()
            except Exception:
                # Cleanup must never turn a successful render into a failure.
                pass

    # Python/native libraries may use glibc arenas that remain mapped after the
    # objects are freed. malloc_trim is Linux/glibc-specific, so use it only
    # opportunistically and keep cleanup portable.
    if sys.platform.startswith("linux"):
        try:
            import ctypes

            libc = ctypes.CDLL(None)
            malloc_trim = getattr(libc, "malloc_trim", None)
            if malloc_trim is not None:
                malloc_trim(0)
        except Exception:
            pass
