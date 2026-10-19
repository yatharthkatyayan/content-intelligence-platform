from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


GROQ_ENGINE = "GROQ_WHISPER"
DEFAULT_GROQ_API_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_GROQ_MODEL = "whisper-large-v3"
DEFAULT_LANGUAGE = "en"
DEFAULT_TIMEOUT_SECONDS = 600
FREE_TIER_MAX_FILE_BYTES = 25 * 1024 * 1024
FREE_TIER_SAFE_FILE_BYTES = 24 * 1024 * 1024


@dataclass(frozen=True)
class GroqAlignedWordResult:
    word_index: int
    text: str
    start_time_seconds: float
    end_time_seconds: float
    confidence: float | None = None


@dataclass(frozen=True)
class GroqTranscriptResult:
    language: str
    model: str
    text: str
    words: list[GroqAlignedWordResult]


def configured_model() -> str:
    return os.getenv("GROQ_TRANSCRIPTION_MODEL", DEFAULT_GROQ_MODEL).strip()


def _api_key() -> str:
    value = os.getenv("GROQ_API_KEY", "").strip()
    if not value:
        raise RuntimeError(
            "GROQ_API_KEY is required when ANIME_DUB_TRANSCRIPTION_PROVIDER=groq"
        )
    return value


def _api_base_url() -> str:
    return os.getenv(
        "GROQ_API_BASE_URL",
        DEFAULT_GROQ_API_BASE_URL,
    ).rstrip("/")


def _timeout_seconds() -> int:
    raw = os.getenv(
        "GROQ_TRANSCRIPTION_TIMEOUT_SECONDS",
        str(DEFAULT_TIMEOUT_SECONDS),
    ).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(
            "GROQ_TRANSCRIPTION_TIMEOUT_SECONDS must be an integer"
        ) from exc
    if value <= 0:
        raise ValueError("GROQ_TRANSCRIPTION_TIMEOUT_SECONDS must be > 0")

    # Long-form quality mode uses ~8-minute chunks. Keep a 10-minute minimum
    # request ceiling even if an older local .env still contains the original
    # 180-second value; this is a timeout ceiling, not an artificial delay.
    return max(DEFAULT_TIMEOUT_SECONDS, value)


def transcribe_aligned(
    audio_path: Path,
    language: str | None = None,
    context_prompt: str | None = None,
) -> GroqTranscriptResult:
    audio_path = Path(audio_path).resolve()
    if not audio_path.is_file():
        raise FileNotFoundError(f"Groq audio input does not exist: {audio_path}")

    if audio_path.stat().st_size > FREE_TIER_MAX_FILE_BYTES:
        raise RuntimeError(
            "Groq Free transcription input exceeds the 25 MB direct-upload limit; "
            "reduce the transcription window size"
        )

    model = configured_model()
    requested_language = (language or DEFAULT_LANGUAGE).strip()
    boundary = f"----content-platform-{uuid.uuid4().hex}"
    fields = {
        "model": model,
        "language": requested_language,
        "response_format": "verbose_json",
        "temperature": "0",
        "timestamp_granularities[]": "word",
    }
    # A short vocabulary/context hint is diagnostic-only, never a verified
    # transcription or a substitute for listening to the real source audio.
    if context_prompt is not None:
        if not context_prompt.strip() or len(context_prompt) > 480 or len(context_prompt.split()) > 75:
            raise ValueError("Groq context prompt must be 1..480 chars and <=75 words")
        fields["prompt"] = context_prompt.strip()
    body = _multipart_body(boundary, fields, audio_path)

    request = Request(
        f"{_api_base_url()}/audio/transcriptions",
        data=body,
        headers={
            "Authorization": f"Bearer {_api_key()}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Accept": "application/json",
            "User-Agent": "content-platform-media-worker/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=_timeout_seconds()) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = _http_error_detail(exc)
        if exc.code == 429:
            raise RuntimeError(
                "Groq Free transcription quota/rate limit reached; defer instead "
                f"of switching to paid usage. detail={detail}"
            ) from exc
        raise RuntimeError(
            f"Groq transcription failed with HTTP {exc.code}: {detail}"
        ) from exc
    except URLError as exc:
        raise RuntimeError(
            f"Groq transcription request failed: {exc.reason}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("Groq transcription returned invalid JSON") from exc

    return _parse_transcription_payload(payload, requested_language, model)


def _multipart_body(
    boundary: str,
    fields: dict[str, str],
    audio_path: Path,
) -> bytes:
    chunks: list[bytes] = []
    for name, value in fields.items():
        chunks.extend([
            f"--{boundary}\r\n".encode("utf-8"),
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"),
            str(value).encode("utf-8"),
            b"\r\n",
        ])

    chunks.extend([
        f"--{boundary}\r\n".encode("utf-8"),
        (
            'Content-Disposition: form-data; name="file"; '
            f'filename="{audio_path.name}"\r\n'
        ).encode("utf-8"),
        f"Content-Type: {_content_type(audio_path)}\r\n\r\n".encode("utf-8"),
        audio_path.read_bytes(),
        b"\r\n",
        f"--{boundary}--\r\n".encode("utf-8"),
    ])
    return b"".join(chunks)


def _content_type(audio_path: Path) -> str:
    suffix = audio_path.suffix.lower()
    return {
        ".flac": "audio/flac",
        ".mp3": "audio/mpeg",
        ".m4a": "audio/mp4",
        ".mp4": "audio/mp4",
        ".mpeg": "audio/mpeg",
        ".mpga": "audio/mpeg",
        ".ogg": "audio/ogg",
        ".wav": "audio/wav",
        ".webm": "audio/webm",
    }.get(suffix, "application/octet-stream")


def _parse_transcription_payload(
    payload: dict,
    requested_language: str,
    model: str,
) -> GroqTranscriptResult:
    words: list[GroqAlignedWordResult] = []
    for raw in payload.get("words") or []:
        if not isinstance(raw, dict):
            continue
        text = str(raw.get("word") or "").strip()
        start = raw.get("start")
        end = raw.get("end")
        if not text or start is None or end is None:
            continue

        start_value = float(start)
        end_value = float(end)
        if end_value <= start_value:
            continue

        words.append(
            GroqAlignedWordResult(
                word_index=len(words),
                text=text,
                start_time_seconds=round(start_value, 3),
                end_time_seconds=round(end_value, 3),
                confidence=None,
            )
        )

    text = str(payload.get("text") or "").strip()
    if not words:
        if not text:
            raise RuntimeError("Groq transcription returned no timed words")
        raise RuntimeError("Groq transcription returned text without word timestamps")

    return GroqTranscriptResult(
        language=str(payload.get("language") or requested_language).strip(),
        model=model,
        text=text,
        words=words,
    )


def _http_error_detail(exc: HTTPError) -> str:
    try:
        body = exc.read().decode("utf-8", errors="replace").strip()
    except Exception:
        body = ""
    if not body:
        return str(exc.reason or exc)

    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return body[:1000]

    error = payload.get("error")
    if isinstance(error, dict) and error.get("message"):
        return str(error["message"])[:1000]
    return body[:1000]
