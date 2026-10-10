from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any


WHISPERX_ENGINE = "WHISPER_X"
WHISPERX_PACKAGE_VERSION = "3.8.6"
DEFAULT_MODEL = "large-v3"
DEFAULT_LANGUAGE = "en"
DEFAULT_VAD_METHOD = "silero"
DEFAULT_CONFIG_VERSION = "v1"
DEFAULT_SUBPROCESS_TIMEOUT_SECONDS = 2 * 60 * 60
_SUBPROCESS_MODE = "--whisperx-subprocess-worker"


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


def resolve_runtime_config(
    language: str | None = None,
    model_override: str | None = None,
) -> WhisperXRuntimeConfig:
    # This function is intentionally called only inside the ephemeral child
    # process. Keeping torch out of the long-lived FastAPI process is part of
    # the memory-lifecycle boundary.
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
        model=(model_override or os.getenv("WHISPERX_MODEL", DEFAULT_MODEL)).strip(),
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
    model_override: str | None = None,
) -> WhisperXTranscriptResult:
    """Run WhisperX in an ephemeral Python child process.

    The FastAPI/media-worker process intentionally never loads torch, WhisperX,
    faster-whisper, the ASR model, or the alignment model. The operating system
    owns reclamation: when the child exits, all model/native allocator memory is
    released before rendering/TTS continues in the parent worker.
    """
    audio_path = Path(audio_path).resolve()
    if not audio_path.is_file():
        raise FileNotFoundError(f"WhisperX audio input does not exist: {audio_path}")

    timeout_seconds = _subprocess_timeout_seconds()
    with tempfile.TemporaryDirectory(prefix="whisperx-job-") as temp_dir:
        temp_root = Path(temp_dir)
        request_path = temp_root / "request.json"
        result_path = temp_root / "result.json"

        request_path.write_text(
            json.dumps(
                {
                    "audioPath": str(audio_path),
                    "language": language,
                    "modelOverride": model_override,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        command = [
            sys.executable,
            str(Path(__file__).resolve()),
            _SUBPROCESS_MODE,
            str(request_path),
            str(result_path),
        ]

        print(
            f"[WHISPERX] Launching isolated subprocess. timeoutSeconds={timeout_seconds}",
            flush=True,
        )
        started = time.monotonic()

        try:
            completed = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                timeout=timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                f"WhisperX subprocess exceeded {timeout_seconds} seconds and was terminated"
            ) from exc

        # An OS-killed/native-crashed child may exit before it can write JSON.
        # Preserve its actual return code: -9 often means SIGKILL, but the
        # code alone does not establish an out-of-memory root cause.
        if not result_path.is_file():
            raise RuntimeError(
                "WhisperX subprocess exited without writing a result payload"
                f" (childReturnCode={completed.returncode})"
            )
        payload = _read_subprocess_payload(result_path)
        if completed.returncode != 0 or not payload.get("ok", False):
            error = payload.get("error") or {}
            message = str(error.get("message") or "WhisperX subprocess failed")
            # Preserve the exact original RuntimeError message. In particular,
            # main.py already treats "WhisperX alignment returned no timed words"
            # as a valid silent/action-only window and caches an empty transcript.
            raise RuntimeError(message)

        print(
            f"[WHISPERX] Isolated subprocess exited cleanly in "
            f"{time.monotonic() - started:.1f}s; heavy model memory reclaimed by OS",
            flush=True,
        )
        return _transcript_from_payload(payload["result"])


def force_align_caption_cues(
    audio_path: Path,
    cues: list[dict[str, Any]],
    language: str = "en",
) -> dict[str, Any]:
    """Align source-CC candidate words to real dub audio without running ASR.

    Explicit review-only, score-gated, <=30s CPU audio. The WhisperX English
    alignment model is the *only* model loaded in the ephemeral child.
    Missing/low-scored candidate words are reported, never fabricated.
    """
    audio_path = Path(audio_path).resolve()
    if not audio_path.is_file():
        raise FileNotFoundError("Local dub audio file does not exist")
    if language != "en" or not isinstance(cues, list) or not 1 <= len(cues) <= 50:
        raise ValueError("English forced alignment requires 1..50 source cues")
    with tempfile.TemporaryDirectory(prefix="whisperx-cc-align-") as folder:
        temp = Path(folder)
        req = temp / "request.json"
        result = temp / "result.json"
        req.write_text(json.dumps({
            "mode": "cc_forced_alignment",
            "audioPath": str(audio_path),
            "language": "en",
            "cues": cues,
        }, ensure_ascii=False), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()),
             _SUBPROCESS_MODE, str(req), str(result)],
            stdin=subprocess.DEVNULL, timeout=_subprocess_timeout_seconds(),
            check=False,
        )
        payload = _read_subprocess_payload(result)
        if proc.returncode or not payload.get("ok"):
            error = payload.get("error") or {}
            raise RuntimeError(str(error.get("message") or "CC alignment subprocess failed"))
        return payload["result"]


def _force_align_caption_cues_in_process(
    audio_path: Path, cues: list[dict[str, Any]], language: str,
) -> dict[str, Any]:
    """Align CC hint segments to actual waveform, dropping unscored words.

    The original captions are only lexical/time hints. Scored WhisperX
    alignment is independent evidence, not acoustic proof of every word.
    """
    import math
    import whisperx

    if language != "en" or not 1 <= len(cues) <= 50:
        raise ValueError("English-only 1..50 cues required")
    config = resolve_runtime_config("en")
    if config.device != "cpu":
        # The user's source95 recovery path is strictly CPU-only.
        raise RuntimeError("Local CC forced alignment is CPU-only")
    audio = whisperx.load_audio(str(audio_path))
    audio_length = len(audio) / 16000.0
    if audio_length <= 0 or audio_length > 30.15:
        raise ValueError("Forced-alignment audio window must be <=30 seconds")
    segments: list[dict[str, Any]] = []
    last_start = -1.0
    for cue in cues:
        start = float(cue["start"])
        end = float(cue["end"])
        content = str(cue["text"]).strip()
        if (not math.isfinite(start) or not math.isfinite(end)
                or start < 0 or end <= start
                or end > audio_length + 0.15
                or start < last_start or not content):
            raise ValueError("Invalid or unsorted source cue timing")
        segments.append({"start": start, "end": min(end, audio_length),
                         "text": content})
        last_start = start
    with _inference_lock:
        with _model_lock:
            model, metadata = _load_alignment_model("en", "cpu", config.model_dir)
        aligned = whisperx.align(
            segments, model, metadata, audio, "cpu",
            interpolate_method="nearest", return_char_alignments=False,
            print_progress=False,
        )
    accepted = []
    rejected = []
    for raw in aligned.get("word_segments") or []:
        word = str(raw.get("word") or "").strip()
        start, end, score = raw.get("start"), raw.get("end"), raw.get("score")
        if not word:
            continue
        if (start is None or end is None or score is None
                or not all(math.isfinite(float(v)) for v in (start, end, score))
                or float(end) <= float(start)
                or float(start) < 0
                or float(end) > audio_length + 0.15
                or float(score) < 0.45):
            rejected.append({"word": word, "reason": "unscored_or_low_score"})
            continue
        accepted.append({
            "wordIndex": len(accepted), "text": word,
            "startTimeSeconds": round(float(start), 3),
            "endTimeSeconds": round(float(end), 3),
            "confidence": round(float(score), 4),
        })
    if not accepted:
        raise RuntimeError("CC forced alignment returned no sufficiently scored timed words")
    return {
        "words": accepted, "rejectedWordCount": len(rejected),
        "rejectedWords": rejected[:80], "alignedCandidateWordCount": len(accepted),
        "cueCount": len(cues), "alignmentMethod": "CC_GUIDED_FORCED_ALIGNMENT",
        "model": "medium.en", "language": "en",
        "reviewRequired": True,
    }


def _subprocess_timeout_seconds() -> int:
    raw = os.getenv(
        "WHISPERX_SUBPROCESS_TIMEOUT_SECONDS",
        str(DEFAULT_SUBPROCESS_TIMEOUT_SECONDS),
    ).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(
            "WHISPERX_SUBPROCESS_TIMEOUT_SECONDS must be an integer"
        ) from exc
    if value <= 0:
        raise ValueError("WHISPERX_SUBPROCESS_TIMEOUT_SECONDS must be > 0")
    return value


def _read_subprocess_payload(result_path: Path) -> dict[str, Any]:
    if not result_path.is_file():
        return {
            "ok": False,
            "error": {
                "message": "WhisperX subprocess exited without writing a result payload"
            },
        }
    try:
        payload = json.loads(result_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("WhisperX subprocess wrote an invalid result payload") from exc
    if not isinstance(payload, dict):
        raise RuntimeError("WhisperX subprocess result payload must be a JSON object")
    return payload


def _transcript_to_payload(result: WhisperXTranscriptResult) -> dict[str, Any]:
    return {
        "language": result.language,
        "model": result.model,
        "text": result.text,
        "words": [asdict(word) for word in result.words],
    }


def _transcript_from_payload(payload: dict[str, Any]) -> WhisperXTranscriptResult:
    raw_words = payload.get("words") or []
    words = [
        AlignedWordResult(
            word_index=int(raw["word_index"]),
            text=str(raw["text"]),
            start_time_seconds=float(raw["start_time_seconds"]),
            end_time_seconds=float(raw["end_time_seconds"]),
            confidence=(
                float(raw["confidence"])
                if raw.get("confidence") is not None
                else None
            ),
        )
        for raw in raw_words
    ]
    return WhisperXTranscriptResult(
        language=str(payload["language"]),
        model=str(payload["model"]),
        text=str(payload.get("text") or ""),
        words=words,
    )


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    temp_path = path.with_suffix(path.suffix + ".tmp")
    temp_path.write_text(
        json.dumps(payload, ensure_ascii=False),
        encoding="utf-8",
    )
    os.replace(temp_path, path)


def _subprocess_main(request_path: Path, result_path: Path) -> int:
    try:
        request = json.loads(request_path.read_text(encoding="utf-8"))
        audio_path = Path(str(request["audioPath"])).resolve()
        language = request.get("language")
        model_override = request.get("modelOverride")

        if request.get("mode") == "cc_forced_alignment":
            result_payload = _force_align_caption_cues_in_process(
                audio_path, request["cues"], language,
            )
        else:
            result = _transcribe_aligned_in_process(
                audio_path, language, model_override,
            )
            result_payload = _transcript_to_payload(result)
        _write_json_atomic(
            result_path,
            {
                "ok": True,
                "result": result_payload,
            },
        )
        return 0
    except BaseException as exc:
        try:
            _write_json_atomic(
                result_path,
                {
                    "ok": False,
                    "error": {
                        "type": type(exc).__name__,
                        "message": str(exc),
                        "traceback": traceback.format_exc(),
                    },
                },
            )
        except BaseException:
            traceback.print_exc()
        return 1


def _transcribe_aligned_in_process(
    audio_path: Path,
    language: str | None = None,
    model_override: str | None = None,
) -> WhisperXTranscriptResult:
    """Heavy WhisperX path. This must run only in the ephemeral child process."""
    import whisperx

    config = resolve_runtime_config(language, model_override)

    # The child currently handles one selected audio window at a time. Keep the
    # lock/cache semantics so this function remains safe if the subprocess is
    # extended later to process several missing windows before exiting.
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
        print(
            f"[WHISPERX] Loading alignment model for language={detected_language}...",
            flush=True,
        )
        with _model_lock:
            align_model, align_metadata = _load_alignment_model(
                detected_language,
                config.device,
                config.model_dir,
            )
        print(
            f"[WHISPERX] Alignment model ready in "
            f"{time.monotonic() - align_model_started:.1f}s",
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
        f"[WHISPERX] COMPLETE totalSeconds={time.monotonic() - started:.1f} "
        f"words={len(words)}",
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


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == _SUBPROCESS_MODE:
        raise SystemExit(_subprocess_main(Path(sys.argv[2]), Path(sys.argv[3])))
    raise SystemExit("whisperx_transcriber.py is not a standalone CLI")
