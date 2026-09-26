from __future__ import annotations

import hashlib
import os
import shutil
import threading
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any


WHISPERX_ENGINE = "WHISPER_X"
WHISPERX_PACKAGE_VERSION = "3.8.6"
DEFAULT_MODEL = "large-v3"
DEFAULT_LANGUAGE = "en"
DEFAULT_VAD_METHOD = "silero"
DEFAULT_CONFIG_VERSION = "v1"


@dataclass(frozen=True)
class WhisperXRuntimeConfig:
    model: str
    language: str
    device: str
    compute_type: str
    batch_size: int
    vad_method: str
    config_version: str
    model_dir: str | None


@dataclass(frozen=True)
class AlignedWordResult:
    word_index: int
    text: str
    start_time_seconds: float
    end_time_seconds: float
    confidence: float | None


@dataclass(frozen=True)
class WhisperXTranscriptResult:
    language: str
    model: str
    text: str
    words: list[AlignedWordResult]


_model_lock = threading.Lock()
_inference_lock = threading.Lock()


def transcription_config_fingerprint() -> str:
    """Stable cache key for settings that can change transcription output.

    Device/compute settings are included because they are part of the worker
    configuration we want to invalidate deliberately when the transcription
    runtime changes. The version suffix lets us invalidate old cache entries
    if our extraction/alignment semantics change without changing WhisperX.
    """
    values = [
        f"engine={WHISPERX_ENGINE}",
        f"package={WHISPERX_PACKAGE_VERSION}",
        f"model={os.getenv('WHISPERX_MODEL', DEFAULT_MODEL)}",
        f"language={os.getenv('WHISPERX_LANGUAGE', DEFAULT_LANGUAGE)}",
        f"device={os.getenv('WHISPERX_DEVICE', 'auto')}",
        f"compute={os.getenv('WHISPERX_COMPUTE_TYPE', 'auto')}",
        f"batch={os.getenv('WHISPERX_BATCH_SIZE', '8')}",
        f"vad={os.getenv('WHISPERX_VAD_METHOD', DEFAULT_VAD_METHOD)}",
        f"config={os.getenv('WHISPERX_CONFIG_VERSION', DEFAULT_CONFIG_VERSION)}",
    ]
    return hashlib.sha256("|".join(values).encode("utf-8")).hexdigest()


def source_fingerprint(path: Path) -> str:
    """Cheap local-media invalidation fingerprint.

    We intentionally avoid hashing a multi-gigabyte episode on every cache
    lookup. A local file replacement changes size and/or nanosecond mtime in
    normal workflows, while the relative path remains part of the fingerprint.
    """
    stat = path.stat()
    payload = f"{path.name}|{stat.st_size}|{stat.st_mtime_ns}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def resolve_runtime_config(language: str | None = None) -> WhisperXRuntimeConfig:
    import torch

    requested_device = os.getenv("WHISPERX_DEVICE", "auto").strip().lower()
    if requested_device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    else:
        device = requested_device

    requested_compute = os.getenv("WHISPERX_COMPUTE_TYPE", "auto").strip().lower()
    if requested_compute == "auto":
        compute_type = "float16" if device == "cuda" else "int8"
    else:
        compute_type = requested_compute

    batch_size = max(1, int(os.getenv("WHISPERX_BATCH_SIZE", "8")))
    model_dir = os.getenv("WHISPERX_MODEL_DIR") or os.getenv("HF_HOME")
    if model_dir:
        Path(model_dir).mkdir(parents=True, exist_ok=True)

    return WhisperXRuntimeConfig(
        model=os.getenv("WHISPERX_MODEL", DEFAULT_MODEL).strip(),
        language=(language or os.getenv("WHISPERX_LANGUAGE", DEFAULT_LANGUAGE)).strip(),
        device=device,
        compute_type=compute_type,
        batch_size=batch_size,
        vad_method=os.getenv("WHISPERX_VAD_METHOD", DEFAULT_VAD_METHOD).strip(),
        config_version=os.getenv("WHISPERX_CONFIG_VERSION", DEFAULT_CONFIG_VERSION).strip(),
        model_dir=model_dir,
    )


@lru_cache(maxsize=2)
def _load_asr_model(
    model_name: str,
    device: str,
    compute_type: str,
    language: str,
    vad_method: str,
    model_dir: str | None,
):
    import whisperx

    return whisperx.load_model(
        model_name,
        device,
        compute_type=compute_type,
        language=language,
        vad_method=vad_method,
        download_root=model_dir,
    )


@lru_cache(maxsize=4)
def _load_alignment_model(
    language: str,
    device: str,
    model_dir: str | None,
):
    import whisperx

    return whisperx.load_align_model(
        language_code=language,
        device=device,
        model_dir=model_dir,
    )


def _is_corrupt_asr_model_error(exc: BaseException) -> bool:
    """Return True only for model-cache corruption/read failures we can repair.

    We deliberately keep this narrow. CUDA/OOM/configuration/network errors are
    not fixed by deleting a model cache and should propagate unchanged.
    """
    message = str(exc).lower()
    corruption_markers = (
        "model.bin is incomplete",
        "file model.bin is incomplete",
        "failed to read a buffer",
        "unexpected end of file",
        "unexpected eof",
    )
    return "model.bin" in message and any(marker in message for marker in corruption_markers)


def _find_faster_whisper_repo_cache(snapshot_path: Path) -> Path | None:
    """Find the Hugging Face repo cache containing a faster-whisper snapshot.

    faster-whisper downloads through huggingface_hub.snapshot_download when a
    cache directory is supplied. The returned model path normally looks like:

      <cache>/models--Systran--faster-whisper-large-v3/snapshots/<revision>

    Removing the repo cache (rather than just the snapshot symlink) also removes
    a truncated blob, allowing Hugging Face to perform a clean re-download.
    """
    current = snapshot_path.resolve(strict=False)
    for candidate in (current, *current.parents):
        if candidate.name.startswith("models--"):
            return candidate
    return None


def _purge_corrupt_asr_model_cache(model_name: str, model_dir: str | None) -> Path | None:
    """Delete only the cache repository for the affected faster-whisper model."""
    if not model_dir:
        return None

    cache_root = Path(model_dir)
    if not cache_root.exists():
        return None

    try:
        from faster_whisper.utils import download_model

        snapshot = Path(
            download_model(
                model_name,
                cache_dir=str(cache_root),
                local_files_only=True,
            )
        )
        repo_cache = _find_faster_whisper_repo_cache(snapshot)
        if repo_cache is not None and repo_cache.exists():
            shutil.rmtree(repo_cache)
            return repo_cache
    except Exception:
        # If the local Hugging Face metadata is itself damaged, fall through to
        # a conservative repository-directory lookup instead of deleting the
        # entire shared model cache.
        pass

    # Conservative fallback for standard faster-whisper Hugging Face caches.
    # Match only repositories whose name contains the requested model name.
    normalized_model = model_name.lower().replace("/", "--")
    candidates = [
        path
        for path in cache_root.glob("models--*")
        if normalized_model in path.name.lower()
    ]
    if len(candidates) == 1:
        shutil.rmtree(candidates[0])
        return candidates[0]

    return None


def _load_asr_model_with_repair(config: WhisperXRuntimeConfig):
    try:
        return _load_asr_model(
            config.model,
            config.device,
            config.compute_type,
            config.language,
            config.vad_method,
            config.model_dir,
        )
    except Exception as exc:
        if not _is_corrupt_asr_model_error(exc):
            raise

        # Failed lru_cache calls are not cached, but clear successful entries as
        # well so a retry can never reuse stale state after the on-disk repair.
        _load_asr_model.cache_clear()
        purged = _purge_corrupt_asr_model_cache(config.model, config.model_dir)
        if purged is None:
            raise RuntimeError(
                "Detected a corrupt faster-whisper model cache, but the affected "
                "model repository could not be isolated safely."
            ) from exc

        # Retry exactly once. If the second download/load fails, propagate the
        # real failure rather than entering a delete/retry loop.
        return _load_asr_model(
            config.model,
            config.device,
            config.compute_type,
            config.language,
            config.vad_method,
            config.model_dir,
        )


def transcribe_aligned(
    audio_path: Path,
    language: str | None = None,
) -> WhisperXTranscriptResult:
    import whisperx

    config = resolve_runtime_config(language)

    # WhisperX is expensive enough that parallel episode transcription only
    # increases memory pressure on the single local worker. Serialize inference
    # while still retaining loaded ASR/alignment models between episodes.
    with _inference_lock:
        started = time.monotonic()
        print(
            f"[WHISPERX] START model={config.model} device={config.device} "
            f"compute={config.compute_type} batch={config.batch_size}",
            flush=True,
        )

        audio = whisperx.load_audio(str(audio_path))
        audio_seconds = len(audio) / 16000.0
        print(f"[WHISPERX] Audio loaded. durationSeconds={audio_seconds:.1f}", flush=True)

        model_started = time.monotonic()
        print("[WHISPERX] Loading ASR model...", flush=True)
        with _model_lock:
            asr_model = _load_asr_model_with_repair(config)
        print(
            f"[WHISPERX] ASR model ready in {time.monotonic() - model_started:.1f}s",
            flush=True,
        )

        asr_started = time.monotonic()
        print("[WHISPERX] Transcribing dubbed audio...", flush=True)
        result = asr_model.transcribe(
            audio,
            batch_size=config.batch_size,
            print_progress=False,
        )
        print(
            f"[WHISPERX] ASR complete in {time.monotonic() - asr_started:.1f}s. "
            f"segments={len(result.get('segments', []))}",
            flush=True,
        )

        detected_language = (result.get("language") or config.language).strip()

        align_model_started = time.monotonic()
        print(f"[WHISPERX] Loading alignment model for language={detected_language}...", flush=True)
        with _model_lock:
            align_model, align_metadata = _load_alignment_model(
                detected_language,
                config.device,
                config.model_dir,
            )
        print(
            f"[WHISPERX] Alignment model ready in {time.monotonic() - align_model_started:.1f}s",
            flush=True,
        )

        align_started = time.monotonic()
        print("[WHISPERX] Aligning words...", flush=True)
        aligned = whisperx.align(
            result.get("segments", []),
            align_model,
            align_metadata,
            audio,
            config.device,
            interpolate_method="nearest",
            return_char_alignments=False,
            print_progress=False,
        )
        print(
            f"[WHISPERX] Alignment complete in {time.monotonic() - align_started:.1f}s",
            flush=True,
        )

    words = extract_aligned_words(aligned)
    if not words:
        raise RuntimeError("WhisperX alignment returned no timed words")

    transcript_text = " ".join(
        str(segment.get("text", "")).strip()
        for segment in aligned.get("segments", [])
        if str(segment.get("text", "")).strip()
    ).strip()

    print(
        f"[WHISPERX] COMPLETE totalSeconds={time.monotonic() - started:.1f} words={len(words)}",
        flush=True,
    )

    return WhisperXTranscriptResult(
        language=detected_language,
        model=config.model,
        text=transcript_text,
        words=words,
    )


def extract_aligned_words(aligned_result: dict[str, Any]) -> list[AlignedWordResult]:
    raw_words = aligned_result.get("word_segments") or []
    result: list[AlignedWordResult] = []

    for raw in raw_words:
        text = str(raw.get("word", "")).strip()
        start = raw.get("start")
        end = raw.get("end")

        if not text or start is None or end is None:
            continue

        start_value = float(start)
        end_value = float(end)
        if end_value <= start_value:
            continue

        score = raw.get("score")
        confidence = float(score) if score is not None else None

        result.append(
            AlignedWordResult(
                word_index=len(result),
                text=text,
                start_time_seconds=round(start_value, 3),
                end_time_seconds=round(end_value, 3),
                confidence=round(confidence, 4) if confidence is not None else None,
            )
        )

    return result
