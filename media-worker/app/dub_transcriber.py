from __future__ import annotations

import hashlib
import os
from pathlib import Path

from .groq_transcriber import (
    GROQ_ENGINE,
    configured_model as groq_configured_model,
    transcribe_aligned as groq_transcribe_aligned,
)
from .whisperx_transcriber import (
    WHISPERX_ENGINE,
    source_fingerprint,
    transcription_config_fingerprint as whisperx_config_fingerprint,
    transcribe_aligned as whisperx_transcribe_aligned,
)


LOCAL_WHISPERX_PROVIDER = "local_whisperx"
GROQ_PROVIDER = "groq"
DEFAULT_PROVIDER = LOCAL_WHISPERX_PROVIDER
GROQ_CONFIG_VERSION = "groq-v4-quality-wav-3chunk"


def transcription_provider() -> str:
    value = os.getenv(
        "ANIME_DUB_TRANSCRIPTION_PROVIDER",
        DEFAULT_PROVIDER,
    ).strip().lower()
    if value not in {LOCAL_WHISPERX_PROVIDER, GROQ_PROVIDER}:
        raise ValueError(
            "ANIME_DUB_TRANSCRIPTION_PROVIDER must be one of: local_whisperx, groq"
        )
    return value


def transcription_engine() -> str:
    return GROQ_ENGINE if transcription_provider() == GROQ_PROVIDER else WHISPERX_ENGINE


def transcription_model() -> str:
    if transcription_provider() == GROQ_PROVIDER:
        return groq_configured_model()
    return os.getenv("WHISPERX_MODEL", "large-v3").strip()


def transcription_config_fingerprint() -> str:
    provider = transcription_provider()
    if provider == LOCAL_WHISPERX_PROVIDER:
        return whisperx_config_fingerprint()

    values = [
        "engine=GROQ_WHISPER",
        f"model={groq_configured_model()}",
        f"language={os.getenv('WHISPERX_LANGUAGE', 'en').strip()}",
        "response=verbose_json",
        "timestamps=word",
        f"full_episode_preferred_chunks={os.getenv('GROQ_FULL_EPISODE_PREFERRED_CHUNKS', '3').strip()}",
        f"full_episode_single_request_max_seconds={os.getenv('GROQ_FULL_EPISODE_SINGLE_REQUEST_MAX_SECONDS', '600.0').strip()}",
        f"full_episode_overlap_seconds={os.getenv('GROQ_FULL_EPISODE_OVERLAP_SECONDS', '6.0').strip()}",
        "full_episode_audio_format=wav_pcm_s16le",
        f"config={os.getenv('GROQ_TRANSCRIPTION_CONFIG_VERSION', GROQ_CONFIG_VERSION).strip()}",
    ]
    return hashlib.sha256("|".join(values).encode("utf-8")).hexdigest()


def transcribe_aligned(
    audio_path: Path,
    language: str | None = None,
    context_prompt: str | None = None,
):
    if transcription_provider() == GROQ_PROVIDER:
        if context_prompt is not None:
            return groq_transcribe_aligned(audio_path, language, context_prompt=context_prompt)
        return groq_transcribe_aligned(audio_path, language)
    if context_prompt is not None:
        raise ValueError("Context prompt is supported only by Groq transcription")
    return whisperx_transcribe_aligned(audio_path, language)


def is_empty_timed_words_error(exc: BaseException) -> bool:
    message = str(exc).lower()
    return (
        "alignment returned no timed words" in message
        or "groq transcription returned no timed words" in message
    )
