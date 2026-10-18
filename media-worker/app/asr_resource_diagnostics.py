"""Read-only, no-inference cgroup memory diagnostics for audio verifier crashes.

Never starts a model, touches media files or reveals host paths/secrets.
Kernel counters are container-wide, not proof that any named task OOMed.
"""
from __future__ import annotations

import os
from pathlib import Path


def _read(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")[:4096]
    except (OSError, UnicodeError):
        return ""


def _number(value: str) -> int | None:
    try:
        n = int(str(value).strip())
        return n if n >= 0 else None
    except (ValueError, TypeError):
        return None


def _events(contents: str) -> dict[str, int]:
    values = {}
    for line in contents.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] in {
            "oom", "oom_kill", "oom_group_kill", "max", "high",
        }:
            number = _number(parts[1])
            if number is not None:
                values[parts[0]] = number
    return values


def audio_asr_runtime_diagnostics() -> dict[str, object]:
    """Bounded kernel stats, safe for low-RAM worker and GitHub control."""
    event_counters = _events(_read("/sys/fs/cgroup/memory.events"))
    memory_limit = _number(_read("/sys/fs/cgroup/memory.max"))
    memory_usage = _number(_read("/sys/fs/cgroup/memory.current"))
    peak = _number(_read("/sys/fs/cgroup/memory.peak"))
    if memory_limit is None:
        # Read-only v1 cgroup fallback; 'unlimited' sentinel stays None.
        val = _number(_read("/sys/fs/cgroup/memory/memory.limit_in_bytes"))
        memory_limit = val if val is not None and val < (1 << 60) else None
        if memory_usage is None:
            memory_usage = _number(_read("/sys/fs/cgroup/memory/memory.usage_in_bytes"))
        if peak is None:
            peak = _number(_read("/sys/fs/cgroup/memory/memory.max_usage_in_bytes"))
        if not event_counters:
            failures = _number(_read("/sys/fs/cgroup/memory/memory.failcnt"))
            if failures is not None:
                event_counters["max"] = failures
    available_bytes = None
    for line in _read("/proc/meminfo").splitlines():
        if line.startswith("MemAvailable:"):
            value = _number(line.split()[1] if len(line.split()) > 1 else "")
            available_bytes = value * 1024 if value is not None else None
            break
    return {
        "diagnosticKind": "READ_ONLY_LINUX_CGROUP_ASR_MEMORY",
        "asrModelConfigured": os.getenv("WHISPERX_MODEL", "large-v3"),
        "deviceRequested": os.getenv("WHISPERX_DEVICE", "auto"),
        "computeTypeRequested": os.getenv("WHISPERX_COMPUTE_TYPE", "auto"),
        "batchSizeConfigured": _number(os.getenv("WHISPERX_BATCH_SIZE", "8")),
        "groqFreeKeyConfigured": bool(os.getenv("GROQ_API_KEY", "").strip()),
        "dubTranscriptionProviderConfigured": os.getenv("ANIME_DUB_TRANSCRIPTION_PROVIDER", "local_whisperx").strip().lower(),
        "cgroupMemoryLimitBytes": memory_limit,
        "cgroupMemoryCurrentBytes": memory_usage,
        "cgroupMemoryPeakBytes": peak,
        "cgroupCounters": event_counters,
        "hostMemAvailableBytes": available_bytes,
        "taskAttribution": "NONE_CONTAINER_WIDE_COUNTERS_ONLY",
        "startedTranscription": False,
        "readMedia": False,
        "sideEffects": False,
    }
