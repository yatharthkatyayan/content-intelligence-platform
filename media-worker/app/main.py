import os
import http.client
import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

from fastapi import Body, FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator

from .anime_shot_analyzer import analyze_shots, sample_visual_context
from .groq_transcriber import (
    FREE_TIER_SAFE_FILE_BYTES,
    GroqAlignedWordResult,
    GroqTranscriptResult,
)
from .audio_design import (
    generate_roast_bed,
    generate_roast_bed_v2,
    generate_sfx,
)
from .caption_renderer import (
    CaptionCue,
    build_speech_aware_caption_cues,
    escape_ffmpeg_filter_path,
    stabilize_caption_cues,
    write_caption_ass,
    write_caption_ass_cues,
    write_source_dialogue_ass,
)
from .tts_engine import release_tts_resources, synthesize_speech
from .speech_timing import (
    concatenate_audio_with_pauses,
    trim_audio_to_speech,
)
from .whisperx_transcriber import (
    transcribe_aligned as local_whisperx_transcribe_aligned,
    transcription_config_fingerprint as local_whisperx_config_fingerprint,
    force_align_caption_cues as local_whisperx_force_align_caption_cues,
)
from .cc_alignment_cues import select_caption_candidate_segments, load_pinned_jjk_season2_cc

from .meme_short_renderer import MemeRenderRequest, render_meme_short

from .dub_transcriber import (
    is_empty_timed_words_error,
    source_fingerprint,
    transcription_config_fingerprint,
    transcription_engine,
    transcription_model,
    transcription_provider,
    transcribe_aligned,
)


app = FastAPI(
    title="Content Platform Media Worker",
    version="1.0.0"
)


MEDIA_ROOT = Path(
    os.getenv("MEDIA_ROOT", "/app/generated")
)

SOURCE_DIR = MEDIA_ROOT / "media"
VIDEO_DIR = MEDIA_ROOT / "videos"
IMAGE_DIR = MEDIA_ROOT / "images"
FINISH_MASTER_DIR = MEDIA_ROOT / "finish-masters"
LOCAL_MEDIA_ROOT = Path(
    os.getenv("LOCAL_MEDIA_ROOT", "/app/local-media")
).resolve()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_API_BASE_URL = os.getenv(
    "GEMINI_API_BASE_URL",
    "https://generativelanguage.googleapis.com",
).rstrip("/")
GEMINI_VIDEO_PROXY_HEIGHT = int(
    os.getenv("GEMINI_VIDEO_PROXY_HEIGHT", "720")
)
GEMINI_VIDEO_PROXY_CRF = os.getenv("GEMINI_VIDEO_PROXY_CRF", "26")
GEMINI_VIDEO_PROXY_PRESET = os.getenv(
    "GEMINI_VIDEO_PROXY_PRESET",
    "veryfast",
)
GEMINI_FILE_POLL_SECONDS = float(
    os.getenv("GEMINI_FILE_POLL_SECONDS", "5")
)
GEMINI_FILE_PROCESSING_TIMEOUT_SECONDS = int(
    os.getenv("GEMINI_FILE_PROCESSING_TIMEOUT_SECONDS", "1800")
)
GEMINI_FILE_MAX_BYTES = 2 * 1024 * 1024 * 1024

SOURCE_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
FINISH_MASTER_DIR.mkdir(parents=True, exist_ok=True)

# Source transcript timings are estimates. A short visual handle avoids cuts
# exactly on a spoken word; a minimum prevents accidental micro-shot edits.
SOURCE_BOUNDARY_PADDING_SECONDS = 0.20
MIN_SOURCE_CLIP_SECONDS = 1.00
MAX_SILENT_FREEZE_SECONDS = 1.25

# Creative-render quality defaults. Scene renders are encoded once at a high
# visual quality, then concatenated without another video transcode. Audio is
# mastered in a final pass using FFmpeg's EBU R128 loudnorm filter.
CREATIVE_VIDEO_PRESET = os.getenv("CREATIVE_VIDEO_PRESET", "veryfast")
CREATIVE_VIDEO_CRF = os.getenv("CREATIVE_VIDEO_CRF", "18")
CREATIVE_VIDEO_ENCODER = os.getenv(
    "CREATIVE_VIDEO_ENCODER",
    "libx264",
).strip().lower()
CREATIVE_NVENC_PRESET = os.getenv("CREATIVE_NVENC_PRESET", "p6").strip()
CREATIVE_NVENC_TUNE = os.getenv("CREATIVE_NVENC_TUNE", "hq").strip()
CREATIVE_NVENC_CQ = os.getenv("CREATIVE_NVENC_CQ", "18").strip()
CREATIVE_PREMIUM_4K_VIDEO_PRESET = os.getenv(
    "CREATIVE_PREMIUM_4K_VIDEO_PRESET",
    "veryfast",
).strip()
CREATIVE_PREMIUM_4K_X264_THREADS = os.getenv(
    "CREATIVE_PREMIUM_4K_X264_THREADS",
    "2",
).strip()
CREATIVE_PREMIUM_4K_VIDEO_CRF = os.getenv(
    "CREATIVE_PREMIUM_4K_VIDEO_CRF",
    "17",
).strip()
CREATIVE_PREMIUM_4K_NVENC_CQ = os.getenv(
    "CREATIVE_PREMIUM_4K_NVENC_CQ",
    "17",
).strip()
CREATIVE_AUDIO_BITRATE = os.getenv("CREATIVE_AUDIO_BITRATE", "192k")
CREATIVE_MASTER_LUFS = float(os.getenv("CREATIVE_MASTER_LUFS", "-14.0"))
CREATIVE_MASTER_TRUE_PEAK_DBTP = float(
    os.getenv("CREATIVE_MASTER_TRUE_PEAK_DBTP", "-1.5")
)
CREATIVE_MASTER_LRA = float(os.getenv("CREATIVE_MASTER_LRA", "11.0"))
# AAC can overshoot the PCM true-peak ceiling after encode. Keep a small
# codec headroom margin internally so the measured encoded MP4 lands near the
# public CREATIVE_MASTER_TRUE_PEAK_DBTP target instead of above it.
CREATIVE_MASTER_CODEC_HEADROOM_DB = float(
    os.getenv("CREATIVE_MASTER_CODEC_HEADROOM_DB", "0.5")
)

# Bounded post-render visual-finishing benchmark. This is intentionally
# separate from the production creative-render contract until the profile is
# visually accepted on representative source94 ranges.
VISUAL_FINISH_BENCHMARK_WIDTH = 2160
VISUAL_FINISH_BENCHMARK_HEIGHT = 3840
VISUAL_FINISH_BENCHMARK_CRF = int(
    os.getenv("VISUAL_FINISH_BENCHMARK_CRF", "15")
)
VISUAL_FINISH_BENCHMARK_PRESET = os.getenv(
    "VISUAL_FINISH_BENCHMARK_PRESET",
    "veryfast",
).strip()
VISUAL_FINISH_BENCHMARK_MAX_RANGE_SECONDS = 12.0
VISUAL_FINISH_BENCHMARK_MAX_TOTAL_SECONDS = 60.0
# Review-only, square-native 1080 output. Historical portrait 4K defaults
# are unchanged. lanczos is the pixel-identity control at native size.
NATIVE_SQUARE_BENCHMARK_FILTERS = {
    "lanczos": "format=yuv420p",
    # Model inference is performed in an isolated CPU subprocess helper,
    # not an FFmpeg filter. Research-only and restricted to <=0.25s clips.
    "esrgan_animev3": None,
    "esrgan_animev3_fullres": None,
    "cas018": "cas=strength=0.18,format=yuv420p",
    "cas028": "cas=strength=0.28,format=yuv420p",
    "deband_cas018": (
        "deband=1thr=0.012:2thr=0.012:3thr=0.012:"
        "range=8:blur=true,"
        "cas=strength=0.18,format=yuv420p"
    ),
}

VISUAL_FINISH_BENCHMARK_FILTERS = {
    "lanczos": (
        f"scale={VISUAL_FINISH_BENCHMARK_WIDTH}:"
        f"{VISUAL_FINISH_BENCHMARK_HEIGHT}:flags=lanczos,"
        "format=yuv420p"
    ),
    "cas018": (
        f"scale={VISUAL_FINISH_BENCHMARK_WIDTH}:"
        f"{VISUAL_FINISH_BENCHMARK_HEIGHT}:flags=lanczos,"
        "cas=strength=0.18,format=yuv420p"
    ),
    "cas028": (
        f"scale={VISUAL_FINISH_BENCHMARK_WIDTH}:"
        f"{VISUAL_FINISH_BENCHMARK_HEIGHT}:flags=lanczos,"
        "cas=strength=0.28,format=yuv420p"
    ),
    "deband_cas018": (
        f"scale={VISUAL_FINISH_BENCHMARK_WIDTH}:"
        f"{VISUAL_FINISH_BENCHMARK_HEIGHT}:flags=lanczos,"
        "deband=1thr=0.012:2thr=0.012:3thr=0.012:"
        "range=8:blur=true,"
        "cas=strength=0.18,format=yuv420p"
    ),
}

# Full-length derived visual-finish masters remain isolated from authoritative
# generated-video outputs. Phase 4 uses only profiles that passed bounded A/B.
VISUAL_FINISH_MASTER_CRF = int(
    os.getenv("VISUAL_FINISH_MASTER_CRF", "15")
)
VISUAL_FINISH_MASTER_PRESET = os.getenv(
    "VISUAL_FINISH_MASTER_PRESET",
    "veryfast",
).strip()
VISUAL_FINISH_MASTER_ALLOWED_PROFILES = {
    "lanczos",
    "cas018",
    # Review-only format experiment: genuine 1:1 OUTPUT, not an active
    # square window inside 9:16. Source MUST be a square-window review.
    "native_square_review",
}


# Named, deterministic SDR picture grades. These are applied to the source
# picture before framing/composition and before ASS caption burn so subtitle /
# creator-caption colors remain authoritative.
PICTURE_GRADE_FILTERS = {
    "NONE": None,
    "PREMIUM_SDR_LIGHT": (
        "curves=all='0/0 0.18/0.15 0.50/0.52 0.82/0.86 1/1',"
        "eq=saturation=1.055"
    ),
    "PREMIUM_SDR_CINEMATIC": (
        "curves=all='0/0 0.18/0.13 0.50/0.525 0.82/0.885 1/1',"
        "eq=saturation=1.085"
    ),
    "PREMIUM_SDR_RICH": (
        "curves=all='0/0 0.18/0.11 0.50/0.535 0.82/0.900 1/1',"
        "eq=saturation=1.110"
    ),
    "PREMIUM_SDR_BOLD": (
        "curves=all='0/0 0.18/0.085 0.50/0.550 0.82/0.920 1/1',"
        "eq=contrast=1.025:saturation=1.165"
    ),
    "PREMIUM_SDR_DEEP": (
        "curves=all='0/0 0.16/0.065 0.42/0.445 0.72/0.790 0.90/0.950 1/1',"
        "eq=contrast=1.035:saturation=1.135"
    ),
    "PREMIUM_SDR_VIVID": (
        "curves=all='0/0 0.18/0.105 0.50/0.545 0.82/0.905 1/1',"
        "eq=contrast=1.015:saturation=1.220"
    ),
    "PREMIUM_SDR_COOL_DRAMA": (
        "curves=all='0/0 0.18/0.095 0.50/0.545 0.82/0.910 1/1',"
        "eq=contrast=1.020:saturation=1.150,"
        "colorbalance=rs=-0.015:bs=0.025:rh=0.020:bh=-0.012:pl=1"
    ),
    "PREMIUM_SDR_WARM_DRAMA": (
        "curves=all='0/0 0.18/0.095 0.50/0.545 0.82/0.910 1/1',"
        "eq=contrast=1.020:saturation=1.150,"
        "colorbalance=rs=0.020:bs=-0.012:rh=0.030:bh=-0.018:pl=1"
    ),
    "PREMIUM_SDR_MAX_RICH": (
        "curves=all='0/0 0.18/0.070 0.50/0.560 0.82/0.930 1/1',"
        "eq=contrast=1.035:saturation=1.260"
    ),
    # Special split/bright-bloom graph handled in _picture_grade_source_prefix.
    # Fishing owner-supplied 720p viral footage: gentle compression/noise cleanup,
    # natural warm-neutral skin/wood tones, protected white highlights, and
    # restrained detail recovery before quality upscale to portrait 1080p.
    # Distinct from anime SDR BOLD; never apply to all anime source scenes.
    # Fishing-owned hook uploads may contain hard black letterboxes baked into
    # their 9:16 pixels. Crop only the center 70% source-height and retain 100%
    # source width before portrait COVER_CROP. This removes ~15% hard bars on
    # both ends and leaves the act/cleaver inside the central frame. The post
    # crop finishing is the same restrained hook grade as FISHING_HOOK_HD.
    "FISHING_HOOK_HD_FULLBLEED": (
        "crop=iw:trunc(ih*0.70/2)*2:0:trunc(ih*0.15/2)*2,"
        "hqdn3d=1.2:1.0:2.5:2.0,"
        "curves=all='0/0 0.16/0.135 0.48/0.495 0.80/0.855 1/1',"
        "eq=contrast=1.035:saturation=1.12:brightness=0.004,"
        "unsharp=5:5:0.22:3:3:0.0"
    ),
    "FISHING_HOOK_HD": (
        "hqdn3d=1.2:1.0:2.5:2.0,"
        "curves=all='0/0 0.16/0.135 0.48/0.495 0.80/0.855 1/1',"
        "eq=contrast=1.035:saturation=1.12:brightness=0.004,"
        "unsharp=5:5:0.22:3:3:0.0"
    ),
    # The owner's original portrait viral hook has letterbox bars baked into
    # its H.264 pixels (roughly top/bottom 12–14%). Remove ONLY these inert
    # bands before portrait COVER_CROP: native hook action becomes full-bleed
    # and mobile readable. Never use for another hook without inspecting bars.
    "FISHING_CLEAVER_FULLBLEED_HD": (
        "crop=iw:floor(ih*0.72/2)*2:0:floor(ih*0.125/2)*2,"
        "hqdn3d=1.2:1.0:2.5:2.0,"
        "curves=all='0/0 0.16/0.135 0.48/0.495 0.80/0.855 1/1',"
        "eq=contrast=1.035:saturation=1.12:brightness=0.004,"
        "unsharp=5:5:0.22:3:3:0.0"
    ),
    "AMV_V2_NEON_CRISP": "__AMV_V2_GRAPH__",
}

# Named creative-render profiles keep the legacy 1080 contract unchanged while
# allowing bounded technical-quality experiments to opt into a deterministic
# native 4K path. CAS is deliberately applied after final-canvas composition
# and before ASS burn so line/detail enhancement never sharpens caption glyphs.
CREATIVE_RENDER_PROFILES = {
    "STANDARD_1080": {
        "width": 1080,
        "height": 1920,
        "finishFilter": None,
        "x264Preset": CREATIVE_VIDEO_PRESET,
        "x264Crf": CREATIVE_VIDEO_CRF,
        "x264Threads": None,
        "nvencCq": CREATIVE_NVENC_CQ,
    },
    "PREMIUM_4K_CAS018": {
        "width": 2160,
        "height": 3840,
        "finishFilter": "cas=strength=0.18,format=yuv420p",
        "x264Preset": CREATIVE_PREMIUM_4K_VIDEO_PRESET,
        "x264Crf": CREATIVE_PREMIUM_4K_VIDEO_CRF,
        "x264Threads": CREATIVE_PREMIUM_4K_X264_THREADS,
        "nvencCq": CREATIVE_PREMIUM_4K_NVENC_CQ,
    },
    # Native 1:1 compositing: crop/refocus source at its real shot cuts,
    # then add measured TTS and square-safe ASS without post-cropping captions.
    # The final selector may use CAS018 after compositing but before subtitles.
    # Fishing vertical phone-screen final; gentle CAS after 1080×1920
    # composition, before source dialogue ASS burn-in. No false 4K upscaling.
    "FISHING_VERTICAL_1080_HD": {
        "width": 1080,
        "height": 1920,
        "finishFilter": "cas=strength=0.12,format=yuv420p",
        "x264Preset": CREATIVE_VIDEO_PRESET,
        "x264Crf": CREATIVE_VIDEO_CRF,
        "x264Threads": None,
        "nvencCq": CREATIVE_NVENC_CQ,
    },
    # Identical 9:16 visual finish with a post-loudnorm peak-safety limiter.
    # Separate opt-in profile preserves r3's historical render semantics.
    "FISHING_VERTICAL_1080_HD_SAFE": {
        "width": 1080,
        "height": 1920,
        "finishFilter": "cas=strength=0.12,format=yuv420p",
        "x264Preset": CREATIVE_VIDEO_PRESET,
        "x264Crf": CREATIVE_VIDEO_CRF,
        "x264Threads": None,
        "nvencCq": CREATIVE_NVENC_CQ,
    },
    "NATIVE_SQUARE_1080": {
        "width": 1080,
        "height": 1080,
        "finishFilter": None,
        "x264Preset": CREATIVE_VIDEO_PRESET,
        "x264Crf": CREATIVE_VIDEO_CRF,
        "x264Threads": None,
        "nvencCq": CREATIVE_NVENC_CQ,
    },
    "NATIVE_SQUARE_1080_CAS018": {
        "width": 1080,
        "height": 1080,
        "finishFilter": "cas=strength=0.18,format=yuv420p",
        "x264Preset": CREATIVE_VIDEO_PRESET,
        "x264Crf": CREATIVE_VIDEO_CRF,
        "x264Threads": None,
        "nvencCq": CREATIVE_NVENC_CQ,
    },
}


PLATFORM_NOTIFICATION_URL = os.getenv(
    "PLATFORM_NOTIFICATION_URL",
    "",
).strip()
PLATFORM_NOTIFICATION_TIMEOUT_SECONDS = float(
    os.getenv("PLATFORM_NOTIFICATION_TIMEOUT_SECONDS", "5")
)
PLATFORM_NOTIFICATION_MAX_ATTEMPTS = max(
    1,
    int(os.getenv("PLATFORM_NOTIFICATION_MAX_ATTEMPTS", "4")),
)
PLATFORM_NOTIFICATION_EXECUTOR = ThreadPoolExecutor(
    max_workers=max(
        2,
        int(os.getenv("PLATFORM_NOTIFICATION_WORKERS", "2")),
    ),
    thread_name_prefix="media-notify",
)

# Routine read-only discovery/inspection tasks stay in logs but do not generate
# phone notifications. These are intentionally quiet because ChatGPT may call
# them frequently while exploring sources.
SILENT_NOTIFICATION_TASK_TYPES = {
    # Read-only discovery/review and transcript primitives are intentionally
    # quiet. Episode-level workflow notifications own preprocessing milestones
    # so internal calls do not spam the phone.
    "LOCAL_EPISODE_INSPECT",
    "ANIME_ANALYSIS_PROXY",
    "REVIEW_ARTIFACT_LIST",
    "REVIEW_ARTIFACT_METADATA",
    "REVIEW_ARTIFACT_LOUDNESS",
    "REVIEW_ARTIFACT_MASTERING_PREVIEW",
    "REVIEW_ARTIFACT_FRAMES",
    "REVIEW_ARTIFACT_AUDIO",
    "REVIEW_ARTIFACT_AUDIO_TRANSCRIPT",
    "REVIEW_ARTIFACT_SHOTS",
    "VISUAL_CONTEXT",
    "SHOT_ANALYSIS",
    "VISUAL_FINISH_BENCHMARK",
    "VISUAL_FINISH_MASTER",
    "SUBTITLE_TRANSCRIPT",
    "WHISPERX_CACHE_KEY",
    "WHISPERX_WINDOW",
    "WHISPERX_FULL_EPISODE",
    "DUB_TRANSCRIPT_CACHE_KEY",
    "DUB_TRANSCRIPT_WINDOW",
    "DUB_TRANSCRIPT_FULL_EPISODE",
    "GEMINI_VIDEO_UPLOAD",
}


# ============================================================
# Existing media assembly models
# ============================================================

class Segment(BaseModel):
    startTimeSeconds: int = Field(ge=0)
    endTimeSeconds: int = Field(gt=0)


class AssembleRequest(BaseModel):
    sourceUrl: str
    segments: List[Segment] = Field(
        min_length=1,
        max_length=20
    )
    outputName: str


class AssembleResponse(BaseModel):
    filePath: str
    durationSeconds: int


# ============================================================
# Creative rendering models
# ============================================================

class CreativeVisual(BaseModel):
    type: str
    source: Optional[str] = None
    framing: Optional[str] = "FIT_BLUR"
    motion: Optional[str] = "STATIC"
    focusX: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    focusY: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    # Subject-aware final center of an eased full-bleed COVER_CROP pan.
    focusEndX: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    zoomScale: Optional[float] = Field(default=None, ge=1.0, le=1.15)
    # Optional scene/editorial choice; absent retains the request-wide grade.
    pictureGrade: Optional[str] = None


class NarrationBeat(BaseModel):
    text: str = Field(min_length=1)
    pauseAfterSeconds: float = Field(default=0.0, ge=0.0, le=2.0)


class NarrationVideoBeat(BaseModel):
    """One source-true muted VIDEO shot under uninterrupted creator narration."""

    sourceStartTimeSeconds: float = Field(ge=0)
    sourceEndTimeSeconds: float = Field(gt=0)
    motion: str = "STATIC"
    focusX: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    focusY: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    focusEndX: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    zoomScale: Optional[float] = Field(default=None, ge=1.0, le=1.15)


from .amv_v3_camera import V3CameraKeyframe, v3_camera_video_filter, validate_camera_beats


class CreativeScene(BaseModel):
    order: int
    type: str

    durationSeconds: Optional[float] = None

    sourceSegmentId: Optional[int] = None

    voiceoverText: Optional[str] = None
    captionText: Optional[str] = None

    blurBackground: Optional[bool] = False
    captionStyle: Optional[str] = "NORMAL"
    narrationPlaybackRate: Optional[float] = Field(
        default=None,
        ge=0.5,
        le=2.0,
    )
    narrationBeats: Optional[List[NarrationBeat]] = Field(
        default=None,
        min_length=1,
        max_length=12,
    )
    # Opt-in source shot montage under ONE measured, synced narrator track.
    # Beats stay inside the scene's authoritative source window.
    narrationVideoBeats: Optional[List[NarrationVideoBeat]] = Field(
        default=None, min_length=2, max_length=8,
    )

    sourceStartTimeSeconds: Optional[float] = None
    sourceEndTimeSeconds: Optional[float] = None

    freezeTimeSeconds: Optional[float] = None

    # V3 only: select a safe fixed caption band per shot, never jitter each
    # token across a speaking face. AI/editor chooses after source-frame review.
    v3CaptionAnchor: str = Field(
        default="CENTER", pattern=r"^(UPPER|CENTER|LOWER)$"
    )
    v3CameraKeyframes: Optional[list["V3CameraKeyframe"]] = Field(
        default=None, min_length=2, max_length=8,
    )
    visual: Optional[CreativeVisual] = None


class SourceDialogueWord(BaseModel):
    # Existing indexed P03 WhisperX originals retain their authoritative index.
    # P03 also approves supplementary actor words with NO raw WhisperX index.
    # Those must carry an explicit unique provenance key, not a fake wordIndex.
    wordIndex: Optional[int] = Field(default=None, ge=0)
    supplementaryTokenId: Optional[str] = Field(
        default=None, min_length=1, max_length=160
    )
    text: str
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    confidence: Optional[float] = None
    verified: bool = False

    @model_validator(mode="after")
    def validate_source_identity(self):
        if (self.wordIndex is None) == (self.supplementaryTokenId is None):
            raise ValueError(
                "Source dialogue must use exactly one provenance identity: "
                "original wordIndex or supplementaryTokenId"
            )
        if self.supplementaryTokenId is not None and not self.verified:
            raise ValueError(
                "Unindexed supplementary actor words require verified=true "
                "and a source-backed supplementaryTokenId"
            )
        if self.endTimeSeconds <= self.startTimeSeconds:
            raise ValueError(
                "Aligned source-dialogue word end must follow its start"
            )
        return self


class VideoShotEdit(BaseModel):
    sceneOrder: int
    startTimeSeconds: float
    endTimeSeconds: float
    framing: str
    motion: str = "STATIC"
    faceCount: Optional[int] = None
    focusX: Optional[float] = None
    confidence: Optional[float] = None


from .amv_v3_transitions import (
    V3ReactionTransition,
    reaction_layer_filter,
    parent_camera_finish,
    validate_timing as validate_v3_reaction_timing,
)


class SourceVideoReactionInsert(BaseModel):
    # Only the VIDEO of a PLAY_SOURCE scene is replaced over this interval.
    # The original source AUDIO and immutable dialogue captions remain tied
    # to the original scene timeline without any retiming or split.
    sceneOrder: int = Field(ge=0)
    destinationStartTimeSeconds: float = Field(ge=0)
    destinationEndTimeSeconds: float = Field(gt=0)
    visualSourceStartTimeSeconds: float = Field(ge=0)
    framing: str = "PORTRAIT_CENTER"
    # Optional full-bleed square reaction instead of a blurred portrait inset.
    motion: str = "STATIC"
    focusX: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    focusEndX: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    zoomScale: Optional[float] = Field(default=None, ge=1.0, le=1.15)
    # Explicitly opt-in. None/HARD preserves old instantaneous insertion.
    transition: Optional[V3ReactionTransition] = None


class BackgroundBedConfig(BaseModel):
    type: str = "ROAST_BED"
    source: Optional[str] = None
    volume: float = Field(default=0.10, ge=0.0, le=1.0)
    startSceneOrder: int = Field(default=1, ge=1)
    endBeforeSceneOrder: Optional[int] = Field(default=None, ge=1)


class SoundEffectCue(BaseModel):
    sceneOrder: int = Field(ge=1)
    offsetSeconds: float = Field(default=0.0, ge=0.0, le=30.0)
    type: str
    source: Optional[str] = None
    volume: float = Field(default=0.35, ge=0.0, le=2.0)


class CreativeAudioDesign(BaseModel):
    backgroundBed: Optional[BackgroundBedConfig] = None
    soundEffects: List[SoundEffectCue] = Field(
        default_factory=list,
        max_length=24,
    )


class CreativeRenderRequest(BaseModel):
    # Owner's latest native-square Shorts default to one global SDR BOLD look.
    # Preserve legacy explicit grade choices (V7, V8, previous recaps) and
    # the older non-square/portrait local-anime grade behavior.
    @model_validator(mode="before")
    @classmethod
    def default_approved_anime_grade(cls, raw):
        if not isinstance(raw, dict) or "pictureGrade" in raw:
            return raw
        profile = raw.get("renderProfile", "STANDARD_1080")
        if profile in {"NATIVE_SQUARE_1080", "NATIVE_SQUARE_1080_CAS018"}:
            return {**raw, "pictureGrade": "PREMIUM_SDR_BOLD"}
        source = raw.get("sourceUrl")
        if isinstance(source, str) and source.lower().startswith("local-media:"):
            return {**raw, "pictureGrade": "PREMIUM_SDR_MAX_RICH"}
        return raw

    sourceUrl: Optional[str] = None

    scenes: List[CreativeScene] = Field(
        min_length=1,
        max_length=30
    )

    outputName: str
    imageFramingPolicy: str = "FIT_BLUR"
    videoFramingPolicy: str = "FIT_BLUR"
    outputFrameRate: str = "30"
    narrationPlaybackRate: float = Field(default=1.0, ge=0.5, le=2.0)
    narrationVoice: Optional[str] = None
    audioDesign: Optional[CreativeAudioDesign] = None
    pictureGrade: str = "NONE"
    renderProfile: str = "STANDARD_1080"
    diagnoseAudioHandoff: bool = False
    # Optional native-square six-part recap identity; no impact on older renders.
    recapPartNumber: Optional[int] = Field(default=None, ge=1, le=12)
    # Only set by NEW episode recap render plans; legacy Sendai branding remains.
    recapSeriesTitle: Optional[str] = Field(default=None, min_length=3, max_length=28)
    recapTotalParts: Optional[int] = Field(default=None, ge=2, le=12)
    # Preserve previous recap identity by default; meaning-first cinematic
    # hooks may retain white top-left series/part headers without the 3.5s
    # animated centered AML ident hiding source faces/action.
    recapShowCenterIdent: bool = True
    # Standalone source-first Highlight/AMV only: small persistent upper-right
    # channel watermark. Old manifests default False and are not altered.
    channelBrand: bool = False
    # Explicit opt-in: original-dub text animation without changing word timing.
    sourceDialogueCaptionPreset: str = Field(
        default="DEFAULT", pattern=r"^(DEFAULT|AMV_V2_KINETIC_CENTER|AMV_V2_FREDOKA_GLOW|AMV_V3_KINETIC_EMPHASIS|AMV_V3_CAMERA_ONLY)$"
    )
    # Binding style identifier for NEW owner-approved AMV V2 videos. Historical
    # standalone Fredoka/Montserrat experiments with no style ID remain valid.
    # AMV V2 is the owner's uploaded r6 Montserrat style over AMV V1 picture.
    amvStyle: str = Field(default="DEFAULT", pattern=r"^(DEFAULT|AMV_V2|AMV_V3)$")
    # Editorial selection happens in P04/P05; renderer only executes approved
    # source-clocked shots and effects. Dialogue can be engaging with ONE episode.
    amvV3Mode: str = Field(
        default="DIALOGUE_KINETIC",
        pattern=r"^(DIALOGUE_KINETIC|ACTION_KINETIC)$",
    )
    # Named, SHA-pinned owner original image only. Never upgrade the tiny preview.
    watermarkStyle: str = Field(
        default="NONE", pattern=r"^(NONE|AML_NEON_BRUSH_GLITCH)$"
    )
    # Narration is deliberately absent from the AMV V2 template. A new V2 edit
    # may add a minimal voiceover only after its editor documents what exact
    # causal context native actor dialogue and video fail to communicate.
    amvV2NarrationJustification: Optional[str] = Field(
        default=None, max_length=1500,
    )

    @model_validator(mode="after")
    def lock_owner_approved_amv_v2(self):
        if self.amvStyle != "AMV_V2":
            return self
        if self.renderProfile != "NATIVE_SQUARE_1080_CAS018":
            raise ValueError(
                "AMV_V2 requires NATIVE_SQUARE_1080_CAS018 (uploaded r6)"
            )
        if self.pictureGrade != "PREMIUM_SDR_BOLD":
            raise ValueError(
                "AMV_V2 uses AMV V1 pictureGrade PREMIUM_SDR_BOLD only"
            )
        if self.videoFramingPolicy not in {"SCENE", "COVER_CROP"}:
            raise ValueError(
                "AMV_V2 requires full-bleed actor-safe SCENE or COVER_CROP framing"
            )
        if self.sourceDialogueCaptionPreset not in {
            "DEFAULT", "AMV_V2_KINETIC_CENTER",
        }:
            raise ValueError(
                "AMV_V2 uses uploaded r6 Montserrat kinetic caption style, "
                "not an unrelated Fredoka or neon experimental preset"
            )
        for scene in self.scenes:
            if (
                scene.visual is not None
                and scene.visual.pictureGrade not in {None, "PREMIUM_SDR_BOLD"}
            ):
                raise ValueError(
                    f"AMV_V2 scene {scene.order} overrides AMV V1 global SDR BOLD"
                )
        # Owner-locked AMV V2 (Episode 2 H05 r2, approved 2026-10-23):
        # 40px Montserrat original-dub captions and the 390px / 60%-opacity
        # SHA-pinned Glitch Shift logo at 5-9s. Existing non-V2 requests are
        # unaffected. The image resolver still fails closed if PNG is absent.
        narrated = [
            scene for scene in self.scenes
            if scene.type in {"NARRATION", "NARRATION_OVER_SOURCE", "END"}
            and (scene.voiceoverText or "").strip()
        ]
        if narrated and len((self.amvV2NarrationJustification or "").strip()) < 80:
            raise ValueError(
                "AMV_V2 defaults to no narration. A narrated AMV V2 requires "
                "amvV2NarrationJustification of at least 80 characters "
                "describing the missing original-dub causal context"
            )
        self.sourceDialogueCaptionPreset = "AMV_V2_KINETIC_CENTER"
        if self.watermarkStyle == "NONE":
            self.watermarkStyle = "AML_NEON_BRUSH_GLITCH"
        if self.channelBrand:
            raise ValueError(
                "AMV_V2 uses the brief bottom-center Neon Brush logo, "
                "not persistent channelBrand"
            )
        return self

    @model_validator(mode="after")
    def lock_amv_v3_kinetic_pilot(self):
        """Keep AMV V3 opt-in, validated, and separate from locked AMV V2."""
        if self.amvStyle != "AMV_V3":
            return self
        if self.renderProfile != "NATIVE_SQUARE_1080_CAS018":
            raise ValueError("AMV_V3 requires 1080-square CAS018")
        if self.pictureGrade != "PREMIUM_SDR_BOLD":
            raise ValueError("AMV_V3 requires whole-film PREMIUM_SDR_BOLD")
        if self.videoFramingPolicy not in {"SCENE", "COVER_CROP"}:
            raise ValueError("AMV_V3 requires full-bleed scene framing")
        if self.watermarkStyle != "NONE":
            raise ValueError("AMV_V3 uses one subtle corner brand, not the V2 animated logo")
        if not self.channelBrand:
            raise ValueError("AMV_V3 requires the subtle Anime Moment Lab corner identity")
        if self.sourceDialogueCaptionPreset not in {
            "DEFAULT", "AMV_V3_KINETIC_EMPHASIS", "AMV_V3_CAMERA_ONLY",
        }:
            raise ValueError("AMV_V3 only supports its own kinetic or camera-only preset")
        for scene in self.scenes:
            if scene.v3CameraKeyframes:
                if scene.type != "PLAY_SOURCE":
                    raise ValueError("V3 camera keyframes require PLAY_SOURCE moving actor video")
                if scene.sourceStartTimeSeconds is None or scene.sourceEndTimeSeconds is None:
                    raise ValueError("V3 camera keyframes require exact original source window")
                if scene.visual is None or scene.visual.motion != "STATIC":
                    raise ValueError("V3 camera timeline replaces, not stacks, scene camera motion")
                validate_camera_beats(
                    scene.v3CameraKeyframes,
                    scene.sourceEndTimeSeconds - scene.sourceStartTimeSeconds,
                )
            if scene.type not in {"PLAY_SOURCE", "NARRATION_OVER_SOURCE"}:
                raise ValueError("AMV_V3 square pilot needs moving-source scenes")
            if scene.visual is not None and (
                scene.visual.framing != "COVER_CROP"
                or scene.visual.pictureGrade not in {None, "PREMIUM_SDR_BOLD"}
            ):
                raise ValueError(
                    f"AMV_V3 scene {scene.order} must use source-safe COVER_CROP and inherit grade"
                )
        if any(
            (scene.voiceoverText or "").strip()
            for scene in self.scenes
        ):
            raise ValueError(
                "AMV_V3 pilot preserves original dub with no narration. "
                "Add a separately reviewed narrated edition only if needed."
            )
        if not self.sourceDialogueWords and not self.sourceDialogueWordsBySource:
            raise ValueError("AMV_V3 requires source-aligned verified dub captions")
        all_words = list(self.sourceDialogueWords or [])
        for source_words in (self.sourceDialogueWordsBySource or {}).values():
            all_words.extend(source_words)
        if not all_words or any(not item.verified for item in all_words):
            raise ValueError("AMV_V3 needs verified source word timestamps")
        if self.sourceDialogueCaptionPreset == "DEFAULT":
            self.sourceDialogueCaptionPreset = "AMV_V3_KINETIC_EMPHASIS"
        return self

    # None preserves legacy subtitle-track fallback for older callers.
    # Java supplies explicit aligned words when source-dialogue captions are enabled.
    # GPT-final anime requests send GPT-verified lexical text on authoritative
    # WhisperX word timings; legacy callers may still send raw cached WhisperX words.
    sourceDialogueWords: Optional[List[SourceDialogueWord]] = None
    sourceDialogueWordsBySource: Optional[
        dict[str, List[SourceDialogueWord]]
    ] = None
    videoShotEdits: Optional[List[VideoShotEdit]] = None
    # Bounded one-off source-visual reaction cut over continuous native audio.
    videoReactionInserts: Optional[List[SourceVideoReactionInsert]] = Field(
        default=None, max_length=8,
    )


class CreativeRenderResponse(BaseModel):
    filePath: str
    durationSeconds: int
    audioHandoffDiagnostics: Optional[dict] = None


class VisualFinishBenchmarkRange(BaseModel):
    label: str = Field(min_length=1, max_length=48)
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)


class VisualFinishBenchmarkRequest(BaseModel):
    inputName: str
    # Keeps prior 4K portrait behavior unless square is explicitly requested.
    outputGeometry: str = "portrait_4k"
    ranges: List[VisualFinishBenchmarkRange] = Field(
        min_length=1,
        max_length=8,
    )
    candidates: List[str] = Field(
        default_factory=lambda: [
            "lanczos",
            "cas018",
            "cas028",
            "deband_cas018",
        ],
        min_length=1,
        max_length=4,
    )


class VisualFinishBenchmarkClip(BaseModel):
    candidate: str
    label: str
    filePath: str
    durationSeconds: float
    sizeBytes: int


class VisualFinishBenchmarkResponse(BaseModel):
    inputName: str
    width: int
    height: int
    clips: List[VisualFinishBenchmarkClip]


class VisualFinishMasterRequest(BaseModel):
    inputName: str
    outputName: str
    profile: str = "cas018"
    expectedInputSha256: str = Field(min_length=64, max_length=64)


class VisualFinishMasterResponse(BaseModel):
    inputName: str
    outputName: str
    profile: str
    filePath: str
    inputSha256: str
    outputSha256: str
    durationSeconds: float
    sizeBytes: int
    width: int
    height: int
    frameRate: str
    audioPresent: bool
    elapsedSeconds: float
    reusedExisting: bool = False


# ============================================================
# Local episode ingestion models
# ============================================================

class LocalEpisodeRequest(BaseModel):
    relativePath: str


class ShotAnalysisSceneRequest(BaseModel):
    sceneOrder: int
    startTimeSeconds: float
    endTimeSeconds: float


class LocalEpisodeShotAnalysisRequest(LocalEpisodeRequest):
    scenes: List[ShotAnalysisSceneRequest] = Field(min_length=1, max_length=30)


class LocalEpisodeShotAnalysisResponse(BaseModel):
    relativePath: str
    edits: List[VideoShotEdit]


class LocalEpisodeVisualContextRequest(LocalEpisodeRequest):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    maxSamples: int = Field(default=18, ge=1, le=18)


class VisualContextSample(BaseModel):
    shotStartTimeSeconds: float
    shotEndTimeSeconds: float
    sampleTimeSeconds: float
    mimeType: str
    base64Data: str


class LocalEpisodeVisualContextResponse(BaseModel):
    relativePath: str
    samples: List[VisualContextSample]


class LocalEpisodeTranscriptRequest(LocalEpisodeRequest):
    subtitleStreamIndex: Optional[int] = Field(
        default=None,
        ge=0
    )


class LocalEpisodeDubTranscriptRequest(LocalEpisodeRequest):
    audioStreamIndex: Optional[int] = Field(
        default=None,
        ge=0
    )
    language: str = "en"


class LocalEpisodeDubTranscriptWindowRequest(LocalEpisodeDubTranscriptRequest):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    # Diagnostic-only, bypasses the globally configured Groq provider. This
    # short CPU probe never persists a partial transcript as an episode baseline.
    localWhisperxOnly: bool = False
    modelOverride: Optional[str] = None
    contextPrompt: Optional[str] = Field(default=None, max_length=480)

    @model_validator(mode="after")
    def validate_local_probe(self):
        if self.localWhisperxOnly:
            if not 0 < self.endTimeSeconds - self.startTimeSeconds <= 30.0:
                raise ValueError("Local WhisperX CPU probe must be 0-30 seconds")
            if self.modelOverride not in {None, "small.en", "medium.en", "large-v3"}:
                raise ValueError("Unsupported local WhisperX diagnostic model")
        elif self.modelOverride is not None:
            raise ValueError("modelOverride requires localWhisperxOnly=true")
        if self.contextPrompt is not None:
            if self.localWhisperxOnly:
                raise ValueError("contextPrompt is not supported for local WhisperX")
            if self.language != "en" or not self.contextPrompt.strip() or len(self.contextPrompt.split()) > 75:
                raise ValueError("contextPrompt requires English and 1..75 words")
            if not 0 < self.endTimeSeconds - self.startTimeSeconds <= 30.0:
                raise ValueError("Context-guided transcription must be <=30 seconds")
        return self



class LocalMediaTrack(BaseModel):
    index: int
    type: str
    codec: Optional[str] = None
    language: Optional[str] = None
    title: Optional[str] = None


class LocalEpisodeInspectionResponse(BaseModel):
    relativePath: str
    durationSeconds: float
    width: int
    height: int
    frameRate: str
    sourceFingerprint: str
    transcriptionConfigFingerprint: str
    tracks: List[LocalMediaTrack]


class LocalEpisodeGeminiUploadResponse(BaseModel):
    relativePath: str
    sourceFingerprint: str
    episodeDurationSeconds: float
    geminiFileName: str
    geminiVideoUri: str
    mimeType: str
    state: str
    expirationTime: Optional[str] = None
    sizeBytes: Optional[int] = None


class TranscriptCue(BaseModel):
    startTimeSeconds: float
    endTimeSeconds: float
    text: str


class LocalEpisodeTranscriptResponse(BaseModel):
    relativePath: str
    subtitleStreamIndex: int
    language: Optional[str] = None
    title: Optional[str] = None
    cues: List[TranscriptCue]


class AlignedDubWord(BaseModel):
    wordIndex: int
    text: str
    startTimeSeconds: float
    endTimeSeconds: float
    confidence: Optional[float] = None


class LocalEpisodeDubTranscriptResponse(BaseModel):
    relativePath: str
    sourceFingerprint: str
    transcriptionConfigFingerprint: str
    windowStartTimeSeconds: Optional[float] = None
    windowEndTimeSeconds: Optional[float] = None
    audioStreamIndex: int
    language: str
    engine: str
    model: str
    text: str
    words: List[AlignedDubWord]

class LocalDubForcedAlignmentWindowRequest(LocalEpisodeRequest):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    subtitleStreamIndex: int = Field(ge=0)
    audioStreamIndex: Optional[int] = Field(default=None, ge=0)
    language: str = "en"
    cueEndSlackSeconds: float = Field(default=0.0, ge=0.0, le=1.25)

    @model_validator(mode="after")
    def validate_review_only_window(self):
        if not math.isfinite(self.cueEndSlackSeconds):
            raise ValueError("Cue-end slack must be finite")
        if self.language != "en":
            raise ValueError("CC-guided alignment only supports English dub")
        if not 0 < self.endTimeSeconds - self.startTimeSeconds <= 30.0:
            raise ValueError("Local CC-guided forced alignment is bounded to 30s")
        return self


class LocalJjkSeason2SrtAlignmentRequest(LocalEpisodeRequest):
    ccRelativePath: str
    ccSha256: str
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    audioStreamIndex: Optional[int] = Field(default=None, ge=0)
    language: str = "en"
    cueEndSlackSeconds: float = Field(default=0.0, ge=0.0, le=1.25)

    @model_validator(mode="after")
    def validate_bounded_srt_alignment(self):
        if self.language != "en":
            raise ValueError("Original English dub alignment only")
        if not all(math.isfinite(v) for v in (
            self.startTimeSeconds, self.endTimeSeconds, self.cueEndSlackSeconds
        )) or not 0 < self.endTimeSeconds - self.startTimeSeconds <= 30:
            raise ValueError("Review-only S02 CC source window must be <=30s")
        return self


class LocalJjkSeason2SrtAlignmentResponse(LocalEpisodeDubTranscriptResponse):
    ccRelativePath: str
    ccSha256: str
    alignmentMethod: str = "DOWNLOADED_S02_CC_AUDIO_FORCED_ALIGNMENT_REVIEW"
    cueCount: int
    skippedCues: List[dict] = Field(default_factory=list)
    candidateWordEstimate: int
    rejectedWordCount: int
    rejectedWords: List[dict] = Field(default_factory=list)
    reviewRequired: bool = True
    cacheHit: bool = False


class LocalDubForcedAlignmentResponse(LocalEpisodeDubTranscriptResponse):
    alignmentMethod: str
    cueEndSlackSeconds: float = 0.0
    sourceCaptionStreamIndex: int
    cueCount: int
    skippedCues: List[dict] = Field(default_factory=list)
    candidateWordEstimate: int
    rejectedWordCount: int
    rejectedWords: List[dict] = Field(default_factory=list)
    reviewRequired: bool = True


GROQ_FULL_EPISODE_OVERLAP_SECONDS = float(
    os.getenv("GROQ_FULL_EPISODE_OVERLAP_SECONDS", "6.0")
)
GROQ_FULL_EPISODE_MAX_CHUNKS = 3
GROQ_FULL_EPISODE_MAX_PARALLEL_REQUESTS = 3
GROQ_FULL_EPISODE_PREFERRED_CHUNKS = int(
    os.getenv("GROQ_FULL_EPISODE_PREFERRED_CHUNKS", "3")
)
GROQ_FULL_EPISODE_SINGLE_REQUEST_MAX_SECONDS = float(
    os.getenv("GROQ_FULL_EPISODE_SINGLE_REQUEST_MAX_SECONDS", "600.0")
)


def _groq_equal_overlap_windows(
    episode_duration_seconds: float,
    chunk_count: int,
    overlap_seconds: float = GROQ_FULL_EPISODE_OVERLAP_SECONDS,
) -> list[tuple[float, float]]:
    if not float(episode_duration_seconds) > 0.0:
        raise ValueError("Episode duration must be positive")
    if chunk_count < 1 or chunk_count > GROQ_FULL_EPISODE_MAX_CHUNKS:
        raise ValueError("Groq full-episode chunk count must be between 1 and 3")
    if overlap_seconds < 0.0:
        raise ValueError("Groq overlap must be non-negative")
    if chunk_count == 1:
        return [(0.0, round(float(episode_duration_seconds), 3))]

    duration = float(episode_duration_seconds)
    chunk_span = (
        duration + overlap_seconds * (chunk_count - 1)
    ) / chunk_count
    stride = chunk_span - overlap_seconds
    if stride <= 0.0:
        raise ValueError("Groq chunk overlap is too large for the episode")

    windows: list[tuple[float, float]] = []
    for index in range(chunk_count):
        start = round(index * stride, 3)
        end = (
            round(duration, 3)
            if index == chunk_count - 1
            else round(min(duration, start + chunk_span), 3)
        )
        windows.append((start, end))
    return windows


def _extract_groq_chunk_wav(
    episode_path: Path,
    audio_stream_index: int,
    work_dir: Path,
    start_time_seconds: float,
    end_time_seconds: float,
    chunk_index: int,
) -> Path:
    audio_path = work_dir / f"dub-audio-part-{chunk_index + 1}.wav"
    run_command(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(episode_path),
            "-ss",
            f"{start_time_seconds:.3f}",
            "-t",
            f"{end_time_seconds - start_time_seconds:.3f}",
            "-map",
            f"0:{audio_stream_index}",
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(audio_path),
        ],
        (
            "EXTRACT GROQ ENGLISH DUB WAV PCM "
            f"PART {chunk_index + 1}"
        ),
    )
    return audio_path


def _prepare_groq_full_episode_audio(
    episode_path: Path,
    audio_stream_index: int,
    episode_duration_seconds: float,
    work_dir: Path,
) -> tuple[list[tuple[float, float]], list[Path], str]:
    duration = float(episode_duration_seconds)
    if not duration > 0.0:
        raise ValueError("Episode duration must be positive")

    preferred_chunks = max(
        1,
        min(
            GROQ_FULL_EPISODE_MAX_CHUNKS,
            GROQ_FULL_EPISODE_PREFERRED_CHUNKS,
        ),
    )

    if duration <= GROQ_FULL_EPISODE_SINGLE_REQUEST_MAX_SECONDS:
        full_audio_path = work_dir / "dub-audio.wav"
        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(episode_path),
                "-map",
                f"0:{audio_stream_index}",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(full_audio_path),
            ],
            "EXTRACT FULL ENGLISH DUB AUDIO FOR GROQ WAV PCM",
        )

        if full_audio_path.stat().st_size <= FREE_TIER_SAFE_FILE_BYTES:
            return (
                [(0.0, round(duration, 3))],
                [full_audio_path],
                "single_wav_pcm",
            )

        full_audio_path.unlink(missing_ok=True)
        first_chunk_count = 2
    else:
        # Quality-first long-form policy:
        # normal anime episodes skip one-shot transcription entirely and
        # begin with the configured preferred chunk count (default: 3).
        first_chunk_count = max(2, preferred_chunks)

    for chunk_count in range(
        first_chunk_count,
        GROQ_FULL_EPISODE_MAX_CHUNKS + 1,
    ):
        windows = _groq_equal_overlap_windows(
            duration,
            chunk_count,
        )
        chunk_paths = [
            _extract_groq_chunk_wav(
                episode_path,
                audio_stream_index,
                work_dir,
                start,
                end,
                index,
            )
            for index, (start, end) in enumerate(windows)
        ]

        if all(
            path.stat().st_size <= FREE_TIER_SAFE_FILE_BYTES
            for path in chunk_paths
        ):
            return (
                windows,
                chunk_paths,
                f"{chunk_count}_chunk_wav_pcm",
            )

        for path in chunk_paths:
            path.unlink(missing_ok=True)

    raise HTTPException(
        status_code=413,
        detail=(
            "Groq Free full-episode audio still exceeds the safe upload "
            "limit after 3 PCM WAV chunks"
        ),
    )


def _merge_groq_chunk_transcripts(
    windows: list[tuple[float, float]],
    transcripts: list[GroqTranscriptResult],
) -> GroqTranscriptResult:
    if not transcripts or len(windows) != len(transcripts):
        raise ValueError("Groq chunk windows/transcripts do not match")

    ownership_left: list[float] = []
    ownership_right: list[float] = []
    for index, (start, end) in enumerate(windows):
        if index == 0:
            ownership_left.append(float("-inf"))
        else:
            previous_end = windows[index - 1][1]
            ownership_left.append(
                (start + previous_end) / 2.0
            )

        if index == len(windows) - 1:
            ownership_right.append(float("inf"))
        else:
            next_start = windows[index + 1][0]
            ownership_right.append(
                (end + next_start) / 2.0
            )

    merged_words: list[GroqAlignedWordResult] = []
    for index, transcript in enumerate(transcripts):
        window_start, window_end = windows[index]
        left = ownership_left[index]
        right = ownership_right[index]

        for word in transcript.words:
            start = round(
                window_start + word.start_time_seconds,
                3,
            )
            end = round(
                window_start + word.end_time_seconds,
                3,
            )
            start = max(window_start, min(window_end, start))
            end = max(window_start, min(window_end, end))
            if end <= start:
                continue

            midpoint = (start + end) / 2.0
            if midpoint < left:
                continue
            if index < len(windows) - 1 and midpoint >= right:
                continue

            merged_words.append(
                GroqAlignedWordResult(
                    word_index=len(merged_words),
                    text=word.text,
                    start_time_seconds=start,
                    end_time_seconds=end,
                    confidence=word.confidence,
                )
            )

    merged_words.sort(
        key=lambda word: (
            word.start_time_seconds,
            word.end_time_seconds,
            word.word_index,
        )
    )
    reindexed_words = [
        GroqAlignedWordResult(
            word_index=index,
            text=word.text,
            start_time_seconds=word.start_time_seconds,
            end_time_seconds=word.end_time_seconds,
            confidence=word.confidence,
        )
        for index, word in enumerate(merged_words)
    ]

    if not reindexed_words:
        raise RuntimeError(
            "Groq chunked full-episode transcription returned no timed words"
        )

    first = transcripts[0]
    return GroqTranscriptResult(
        language=first.language,
        model=first.model,
        text=" ".join(word.text for word in reindexed_words),
        words=reindexed_words,
    )


def _transcribe_groq_full_episode_audio(
    audio_paths: list[Path],
    windows: list[tuple[float, float]],
    language: str,
) -> GroqTranscriptResult:
    if len(audio_paths) == 1:
        return transcribe_aligned(audio_paths[0], language)

    workers = min(
        len(audio_paths),
        GROQ_FULL_EPISODE_MAX_PARALLEL_REQUESTS,
    )
    with ThreadPoolExecutor(max_workers=workers) as executor:
        transcripts = list(
            executor.map(
                lambda path: transcribe_aligned(path, language),
                audio_paths,
            )
        )

    return _merge_groq_chunk_transcripts(
        windows,
        transcripts,
    )


class LocalEpisodeDubTranscriptCacheKeyResponse(BaseModel):
    relativePath: str
    sourceFingerprint: str
    transcriptionConfigFingerprint: str
    provider: str
    fullEpisodePreferred: bool


# ============================================================
# Media task observability
# ============================================================

def _notification_metadata(details: dict) -> dict:
    safe: dict[str, object] = {}
    for key, value in details.items():
        if value is None:
            continue
        if isinstance(value, (str, int, float, bool)):
            text_value = value
            if isinstance(value, str) and len(value) > 500:
                text_value = value[:497] + "..."
            safe[key] = text_value
    return safe


def _task_notification_message(
    task_type: str,
    details: dict,
) -> Optional[str]:
    for key in (
        "outputName",
        "artifactId",
        "source",
        "relativePath",
    ):
        value = details.get(key)
        if isinstance(value, str) and value.strip():
            text = Path(value.strip()).name
            if len(text) > 90:
                text = text[:87] + "..."
            return text
    return None


def _send_platform_task_notification(
    payload: dict,
    task_id: str,
    task_type: str,
    task_status: str,
) -> None:
    request = Request(
        PLATFORM_NOTIFICATION_URL,
        data=json.dumps(
            payload,
            ensure_ascii=False,
            default=str,
        ).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    last_error: Optional[Exception] = None
    for attempt in range(1, PLATFORM_NOTIFICATION_MAX_ATTEMPTS + 1):
        try:
            with urlopen(
                request,
                timeout=PLATFORM_NOTIFICATION_TIMEOUT_SECONDS,
            ) as response:
                response.read()
            return
        except Exception as exception:
            last_error = exception
            if attempt < PLATFORM_NOTIFICATION_MAX_ATTEMPTS:
                time.sleep(min(2 ** (attempt - 1), 4))

    print(
        "[MEDIA-NOTIFY] callback failed after retries "
        f"taskId={task_id} taskType={task_type} "
        f"status={task_status} error={last_error}",
        flush=True,
    )


def _notify_platform_task(
    task_id: str,
    task_type: str,
    task_status: str,
    elapsed_seconds: Optional[float] = None,
    **details,
) -> None:
    if (
        not PLATFORM_NOTIFICATION_URL
        or task_type in SILENT_NOTIFICATION_TASK_TYPES
    ):
        return

    payload = {
        "notificationKind": "TASK",
        "sourceSystem": "media-worker",
        "taskId": task_id,
        "taskType": task_type,
        "taskStatus": task_status,
        "message": _task_notification_message(
            task_type,
            details,
        ),
        "elapsedSeconds": elapsed_seconds,
        "metadata": _notification_metadata(details),
    }

    try:
        PLATFORM_NOTIFICATION_EXECUTOR.submit(
            _send_platform_task_notification,
            payload,
            task_id,
            task_type,
            task_status,
        )
    except Exception as exception:
        # Notification enqueue failure is observable but must never block/fail
        # the actual media task.
        print(
            "[MEDIA-NOTIFY] enqueue failed "
            f"taskId={task_id} taskType={task_type} "
            f"status={task_status} error={exception}",
            flush=True,
        )



def _media_task_log(
    event: str,
    task_id: str,
    task_type: str,
    **details
) -> None:
    payload = {
        "event": event,
        "taskId": task_id,
        "taskType": task_type,
        **{key: value for key, value in details.items() if value is not None},
    }
    print(
        "[MEDIA-TASK] " + json.dumps(payload, ensure_ascii=False, default=str),
        flush=True
    )


def start_media_task(
    task_type: str,
    **details
) -> tuple[str, float]:
    task_id = uuid.uuid4().hex[:12]
    started_at = time.monotonic()
    _media_task_log(
        "START",
        task_id,
        task_type,
        **details
    )
    _notify_platform_task(
        task_id,
        task_type,
        "STARTED",
        **details,
    )
    return task_id, started_at


def media_task_progress(
    task_id: str,
    task_type: str,
    stage: str,
    **details
) -> None:
    _media_task_log(
        "PROGRESS",
        task_id,
        task_type,
        stage=stage,
        **details
    )


def complete_media_task(
    task_id: str,
    task_type: str,
    started_at: float,
    **details
) -> None:
    elapsed_seconds = round(
        time.monotonic() - started_at,
        3,
    )
    _media_task_log(
        "COMPLETE",
        task_id,
        task_type,
        elapsedSeconds=elapsed_seconds,
        **details
    )
    _notify_platform_task(
        task_id,
        task_type,
        "COMPLETED",
        elapsed_seconds,
        **details,
    )


def fail_media_task(
    task_id: str,
    task_type: str,
    started_at: float,
    exception: Exception
) -> None:
    detail = getattr(exception, "detail", None)
    elapsed_seconds = round(
        time.monotonic() - started_at,
        3,
    )
    error_value = (
        detail
        if detail is not None
        else str(exception)
    )
    _media_task_log(
        "FAILED",
        task_id,
        task_type,
        elapsedSeconds=elapsed_seconds,
        errorType=type(exception).__name__,
        error=error_value,
    )
    _notify_platform_task(
        task_id,
        task_type,
        "FAILED",
        elapsed_seconds,
        errorType=type(exception).__name__,
        error=str(error_value),
    )


# ============================================================
# Generic command execution
# ============================================================

def run_command(
    command: list[str],
    label: str
) -> subprocess.CompletedProcess:

    command_started_at = time.monotonic()

    print(
        f"[MEDIA] START: {label}",
        flush=True
    )

    print(
        f"[MEDIA] COMMAND: {' '.join(command)}",
        flush=True
    )

    try:

        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True
        )

        if result.stdout:
            print(
                result.stdout[-4000:],
                flush=True
            )

        if result.stderr:
            print(
                result.stderr[-4000:],
                flush=True
            )

        print(
            f"[MEDIA] COMPLETE: {label} "
            f"elapsedSeconds={time.monotonic() - command_started_at:.3f}",
            flush=True
        )

        return result

    except subprocess.CalledProcessError as exception:

        print(
            f"[MEDIA] FAILED: {label} "
            f"elapsedSeconds={time.monotonic() - command_started_at:.3f}",
            flush=True
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Media processing command failed",
                "returnCode": exception.returncode,
                "stderr": exception.stderr[-4000:]
            }
        )


# ============================================================
# Validation
# ============================================================

def validate_source_url(
    source_url: str
) -> None:

    allowed_hosts = {
        "youtube.com",
        "www.youtube.com",
        "youtu.be",
        "www.youtu.be"
    }

    parsed = urlparse(source_url)

    hostname = (
        parsed.hostname or ""
    ).lower()

    if hostname not in allowed_hosts:

        raise HTTPException(
            status_code=400,
            detail="Only supported YouTube URLs are allowed"
        )


def validate_output_name(
    output_name: str
) -> None:

    if not output_name.endswith(".mp4"):

        raise HTTPException(
            status_code=400,
            detail="Output name must end with .mp4"
        )

    if (
        "/" in output_name
        or "\\" in output_name
        or ".." in output_name
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid output name"
        )


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_visual_finish_master_output(
    output_name: str,
    allow_existing: bool = False,
    review_output: bool = False,
) -> Path:
    validate_output_name(output_name)

    root = (VIDEO_DIR if review_output else FINISH_MASTER_DIR).resolve()
    root.mkdir(parents=True, exist_ok=True)
    resolved = (root / output_name).resolve()

    try:
        resolved.relative_to(root)
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail="Visual finish output escapes its designated directory",
        ) from exception

    if resolved.exists() and not allow_existing:
        raise HTTPException(
            status_code=409,
            detail="Visual finish master output already exists",
        )

    return resolved


def validate_visual_finish_master_request(
    request: VisualFinishMasterRequest,
) -> None:
    validate_output_name(request.inputName)
    validate_output_name(request.outputName)

    if request.inputName == request.outputName:
        raise HTTPException(
            status_code=400,
            detail="Visual finish master outputName must differ from inputName",
        )

    if request.profile not in VISUAL_FINISH_MASTER_ALLOWED_PROFILES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported visual finish master profile: "
                f"{request.profile}"
            ),
        )

    if not re.fullmatch(r"[0-9a-fA-F]{64}", request.expectedInputSha256):
        raise HTTPException(
            status_code=400,
            detail="expectedInputSha256 must be a 64-character SHA-256 hex value",
        )


def stable_file_sha256(
    path: Path,
    attempts: int = 6,
    delay_seconds: float = 0.5,
) -> str:
    last_error: Optional[Exception] = None
    for attempt in range(1, attempts + 1):
        try:
            return file_sha256(path)
        except OSError as exception:
            last_error = exception
            if attempt < attempts:
                time.sleep(delay_seconds)

    assert last_error is not None
    raise last_error


def stable_probe_local_episode(
    path: Path,
    attempts: int = 6,
    delay_seconds: float = 0.5,
) -> dict:
    last_error: Optional[Exception] = None
    for attempt in range(1, attempts + 1):
        try:
            return probe_local_episode(path)
        except Exception as exception:
            last_error = exception
            if attempt < attempts:
                time.sleep(delay_seconds)

    assert last_error is not None
    raise last_error


def build_visual_finish_master_response(
    request: VisualFinishMasterRequest,
    source_probe: dict,
    output_path: Path,
    input_sha256: str,
    wall_started_at: float,
    reused_existing: bool,
) -> VisualFinishMasterResponse:
    output_probe = stable_probe_local_episode(output_path)
    output_streams = output_probe.get("streams") or []
    output_video = next(
        (
            stream
            for stream in output_streams
            if stream.get("codec_type") == "video"
        ),
        None,
    )
    output_audio_present = any(
        stream.get("codec_type") == "audio"
        for stream in output_streams
    )
    if output_video is None:
        raise HTTPException(
            status_code=500,
            detail="Visual finish master output contains no video stream",
        )
    if not output_audio_present:
        raise HTTPException(
            status_code=500,
            detail="Visual finish master output lost the audio stream",
        )

    duration = float(
        (output_probe.get("format") or {}).get("duration") or 0.0
    )
    source_duration = float(
        (source_probe.get("format") or {}).get("duration") or 0.0
    )
    if duration <= 0:
        raise HTTPException(
            status_code=500,
            detail="Visual finish master output duration is unavailable",
        )
    if source_duration > 0 and abs(duration - source_duration) > 0.05:
        raise HTTPException(
            status_code=500,
            detail=(
                "Visual finish master duration differs from the source "
                f"({duration:.3f}s vs {source_duration:.3f}s)"
            ),
        )

    source_video = next(
        (
            stream
            for stream in (source_probe.get("streams") or [])
            if stream.get("codec_type") == "video"
        ),
        None,
    )
    source_frame_rate = (
        str(source_video.get("r_frame_rate") or "")
        if source_video is not None
        else ""
    )
    output_frame_rate = str(output_video.get("r_frame_rate") or "")
    if source_frame_rate and output_frame_rate != source_frame_rate:
        raise HTTPException(
            status_code=500,
            detail=(
                "Visual finish master frame rate differs from the source "
                f"({output_frame_rate} vs {source_frame_rate})"
            ),
        )

    width = int(output_video.get("width") or 0)
    height = int(output_video.get("height") or 0)
    expected_width = (
        1080 if request.profile == "native_square_review"
        else VISUAL_FINISH_BENCHMARK_WIDTH
    )
    expected_height = (
        1080 if request.profile == "native_square_review"
        else VISUAL_FINISH_BENCHMARK_HEIGHT
    )
    if width != expected_width or height != expected_height:
        raise HTTPException(
            status_code=500,
            detail=(
                "Visual finish master resolution is unexpected: "
                f"{width}x{height}"
            ),
        )

    elapsed = round(time.monotonic() - wall_started_at, 3)
    return VisualFinishMasterResponse(
        inputName=request.inputName,
        outputName=request.outputName,
        profile=request.profile,
        filePath=str(
            output_path.relative_to(MEDIA_ROOT)
        ).replace("\\", "/"),
        inputSha256=input_sha256,
        outputSha256=stable_file_sha256(output_path),
        durationSeconds=round(duration, 3),
        sizeBytes=output_path.stat().st_size,
        width=width,
        height=height,
        frameRate=output_frame_rate,
        audioPresent=output_audio_present,
        elapsedSeconds=elapsed,
        reusedExisting=reused_existing,
    )


def resolve_visual_finish_benchmark_input(
    input_name: str
) -> Path:
    validate_output_name(input_name)

    video_root = VIDEO_DIR.resolve()
    resolved = (video_root / input_name).resolve()

    try:
        resolved.relative_to(video_root)
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail="Visual finish benchmark input escapes VIDEO_DIR",
        ) from exception

    if not resolved.is_file():
        raise HTTPException(
            status_code=404,
            detail="Visual finish benchmark input was not found",
        )

    return resolved


def validate_visual_finish_benchmark_request(
    request: VisualFinishBenchmarkRequest,
    source_duration_seconds: float,
) -> None:
    total_duration = 0.0

    if request.outputGeometry not in {
        "portrait_4k",
        "native_square_1080",
    }:
        raise HTTPException(
            status_code=400,
            detail="Unsupported visual-finish benchmark outputGeometry",
        )
    candidate_filters = (
        NATIVE_SQUARE_BENCHMARK_FILTERS
        if request.outputGeometry == "native_square_1080"
        else VISUAL_FINISH_BENCHMARK_FILTERS
    )
    unknown_candidates = [
        candidate
        for candidate in request.candidates
        if candidate not in candidate_filters
    ]
    if unknown_candidates:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported visual finish candidate(s): "
                + ", ".join(unknown_candidates)
            ),
        )
    neural_candidates = {
        "esrgan_animev3",
        "esrgan_animev3_fullres",
    }
    if neural_candidates.intersection(request.candidates):
        if request.outputGeometry != "native_square_1080":
            raise HTTPException(
                status_code=400,
                detail="ESRGAN trial requires native_square_1080",
            )
        max_neural_seconds = (
            0.125 if "esrgan_animev3_fullres" in request.candidates
            else 0.25
        )
        if len(request.ranges) > 2 or any(
            (r.endTimeSeconds - r.startTimeSeconds) > max_neural_seconds + 1e-8
            for r in request.ranges
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "CPU ESRGAN trial is limited to 2 clips of "
                    f"<= {max_neural_seconds:.3f}s"
                ),
            )

    for clip_range in request.ranges:
        if clip_range.endTimeSeconds <= clip_range.startTimeSeconds:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Visual finish range {clip_range.label} "
                    "must have endTimeSeconds > startTimeSeconds"
                ),
            )

        duration = (
            clip_range.endTimeSeconds
            - clip_range.startTimeSeconds
        )
        if duration > VISUAL_FINISH_BENCHMARK_MAX_RANGE_SECONDS:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Visual finish range {clip_range.label} exceeds "
                    f"{VISUAL_FINISH_BENCHMARK_MAX_RANGE_SECONDS:.0f}s"
                ),
            )

        if clip_range.endTimeSeconds > source_duration_seconds + 0.05:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Visual finish range {clip_range.label} exceeds "
                    "the source duration"
                ),
            )

        total_duration += duration

    if total_duration > VISUAL_FINISH_BENCHMARK_MAX_TOTAL_SECONDS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Combined visual finish benchmark duration exceeds "
                f"{VISUAL_FINISH_BENCHMARK_MAX_TOTAL_SECONDS:.0f}s"
            ),
        )


def visual_finish_benchmark_label(value: str) -> str:
    normalized = re.sub(
        r"[^A-Za-z0-9_-]+",
        "-",
        (value or "").strip(),
    ).strip("-_")

    if not normalized:
        raise HTTPException(
            status_code=400,
            detail="Visual finish benchmark label is empty after sanitization",
        )

    return normalized[:48]


def resolve_local_episode(
    relative_path: str
) -> Path:

    if not relative_path or not relative_path.strip():
        raise HTTPException(
            status_code=400,
            detail="relativePath is required"
        )

    candidate_path = Path(relative_path.strip())

    if candidate_path.is_absolute():
        raise HTTPException(
            status_code=400,
            detail="relativePath must be relative to LOCAL_MEDIA_ROOT"
        )

    resolved = (
        LOCAL_MEDIA_ROOT / candidate_path
    ).resolve()

    try:
        resolved.relative_to(LOCAL_MEDIA_ROOT)
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail="Episode path escapes LOCAL_MEDIA_ROOT"
        ) from exception

    if resolved.suffix.lower() not in {
        ".mkv",
        ".mp4",
        ".mov",
        ".webm"
    }:
        raise HTTPException(
            status_code=400,
            detail="Unsupported local episode container"
        )

    if not resolved.exists() or not resolved.is_file():
        raise HTTPException(
            status_code=404,
            detail="Local episode was not found"
        )

    return resolved


def probe_local_episode(
    episode_path: Path
) -> dict:

    result = run_command(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            (
                "format=duration:"
                "stream=index,codec_type,codec_name,width,height,r_frame_rate,"
                "start_time,duration,start_pts,duration_ts,nb_frames:"
                "stream_tags=language,title"
            ),
            "-of",
            "json",
            str(episode_path)
        ],
        "INSPECT LOCAL EPISODE"
    )

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exception:
        raise HTTPException(
            status_code=500,
            detail="ffprobe returned invalid episode metadata"
        ) from exception


def build_episode_inspection(
    relative_path: str,
    episode_path: Path,
    probe: dict
) -> LocalEpisodeInspectionResponse:

    streams = probe.get("streams", [])
    video_stream = next(
        (
            stream
            for stream in streams
            if stream.get("codec_type") == "video"
        ),
        None
    )

    if video_stream is None:
        raise HTTPException(
            status_code=400,
            detail="Local episode contains no video stream"
        )

    tracks = []

    for stream in streams:
        tags = stream.get("tags") or {}
        tracks.append(
            LocalMediaTrack(
                index=stream["index"],
                type=stream.get("codec_type", "unknown"),
                codec=stream.get("codec_name"),
                language=tags.get("language"),
                title=tags.get("title")
            )
        )

    return LocalEpisodeInspectionResponse(
        relativePath=relative_path,
        durationSeconds=float(
            (probe.get("format") or {}).get("duration", 0.0)
        ),
        width=int(video_stream.get("width", 0)),
        height=int(video_stream.get("height", 0)),
        frameRate=video_stream.get("r_frame_rate", "0/0"),
        sourceFingerprint=source_fingerprint(episode_path),
        transcriptionConfigFingerprint=transcription_config_fingerprint(),
        tracks=tracks
    )


def require_gemini_api_key() -> str:
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not configured in the media worker",
        )
    return GEMINI_API_KEY


def prepare_gemini_video_proxy(
    episode_path: Path,
    proxy_path: Path,
    audio_stream_index: int,
) -> None:
    if GEMINI_VIDEO_PROXY_HEIGHT <= 0:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_VIDEO_PROXY_HEIGHT must be positive",
        )

    run_command(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(episode_path),
            "-map",
            "0:v:0",
            "-map",
            f"0:{audio_stream_index}",
            "-sn",
            "-vf",
            f"scale=-2:{GEMINI_VIDEO_PROXY_HEIGHT}:flags=lanczos",
            "-c:v",
            "libx264",
            "-preset",
            GEMINI_VIDEO_PROXY_PRESET,
            "-crf",
            GEMINI_VIDEO_PROXY_CRF,
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(proxy_path),
        ],
        "PREPARE GEMINI EPISODE VIDEO PROXY",
    )

    if not proxy_path.exists() or proxy_path.stat().st_size <= 0:
        raise HTTPException(
            status_code=500,
            detail="Gemini video proxy was not created",
        )

    if proxy_path.stat().st_size > GEMINI_FILE_MAX_BYTES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Gemini video proxy exceeds the 2 GB Files API limit. "
                f"sizeBytes={proxy_path.stat().st_size}"
            ),
        )


def _gemini_json_request(
    url: str,
    method: str = "GET",
    body: Optional[bytes] = None,
    headers: Optional[dict] = None,
    timeout_seconds: int = 60,
) -> tuple[dict, dict]:
    request_headers = {
        "x-goog-api-key": require_gemini_api_key(),
        "Accept": "application/json",
    }
    if headers:
        request_headers.update(headers)

    request = Request(
        url,
        data=body,
        headers=request_headers,
        method=method,
    )

    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            response_body = response.read()
            payload = json.loads(response_body.decode("utf-8")) if response_body else {}
            return payload, dict(response.headers.items())
    except HTTPError as exception:
        response_text = exception.read().decode("utf-8", errors="replace")
        status_code = exception.code
        if status_code == 429:
            raise HTTPException(
                status_code=429,
                detail=f"Gemini Files API rate limited the upload: {response_text}",
            ) from exception
        if 500 <= status_code <= 599:
            raise HTTPException(
                status_code=503,
                detail=f"Gemini Files API temporarily unavailable: {response_text}",
            ) from exception
        raise HTTPException(
            status_code=502,
            detail=f"Gemini Files API request failed with HTTP {status_code}: {response_text}",
        ) from exception
    except URLError as exception:
        raise HTTPException(
            status_code=503,
            detail=f"Could not reach Gemini Files API: {exception}",
        ) from exception
    except json.JSONDecodeError as exception:
        raise HTTPException(
            status_code=502,
            detail="Gemini Files API returned invalid JSON",
        ) from exception


def start_gemini_resumable_upload(
    file_path: Path,
    display_name: str,
    mime_type: str,
) -> str:
    size_bytes = file_path.stat().st_size
    body = json.dumps(
        {"file": {"display_name": display_name}},
        ensure_ascii=False,
    ).encode("utf-8")

    _, response_headers = _gemini_json_request(
        f"{GEMINI_API_BASE_URL}/upload/v1beta/files",
        method="POST",
        body=body,
        headers={
            "Content-Type": "application/json",
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(size_bytes),
            "X-Goog-Upload-Header-Content-Type": mime_type,
        },
        timeout_seconds=60,
    )

    upload_url = next(
        (
            value
            for key, value in response_headers.items()
            if key.lower() == "x-goog-upload-url"
        ),
        None,
    )
    if not upload_url:
        raise HTTPException(
            status_code=502,
            detail="Gemini Files API did not return X-Goog-Upload-URL",
        )
    return upload_url


def upload_gemini_file_bytes(
    upload_url: str,
    file_path: Path,
) -> dict:
    parsed = urlparse(upload_url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise HTTPException(
            status_code=502,
            detail="Gemini Files API returned an invalid upload URL",
        )

    request_path = parsed.path or "/"
    if parsed.query:
        request_path += f"?{parsed.query}"

    connection = http.client.HTTPSConnection(
        parsed.hostname,
        parsed.port or 443,
        timeout=600,
    )

    try:
        with file_path.open("rb") as file_handle:
            connection.request(
                "POST",
                request_path,
                body=file_handle,
                headers={
                    "Content-Length": str(file_path.stat().st_size),
                    "Content-Type": "video/mp4",
                    "X-Goog-Upload-Offset": "0",
                    "X-Goog-Upload-Command": "upload, finalize",
                },
                encode_chunked=False,
            )
            response = connection.getresponse()
            response_body = response.read().decode("utf-8", errors="replace")

        if response.status == 429:
            raise HTTPException(
                status_code=429,
                detail=f"Gemini Files API rate limited the file upload: {response_body}",
            )
        if response.status >= 500:
            raise HTTPException(
                status_code=503,
                detail=f"Gemini Files API upload temporarily failed: {response_body}",
            )
        if response.status < 200 or response.status >= 300:
            raise HTTPException(
                status_code=502,
                detail=(
                    "Gemini Files API upload failed with HTTP "
                    f"{response.status}: {response_body}"
                ),
            )

        try:
            return json.loads(response_body)
        except json.JSONDecodeError as exception:
            raise HTTPException(
                status_code=502,
                detail="Gemini Files API upload returned invalid JSON",
            ) from exception
    except OSError as exception:
        raise HTTPException(
            status_code=503,
            detail=f"Gemini Files API upload connection failed: {exception}",
        ) from exception
    finally:
        connection.close()


def wait_for_gemini_file_active(file_name: str) -> dict:
    if not file_name or not file_name.startswith("files/"):
        raise HTTPException(
            status_code=502,
            detail="Gemini Files API returned an invalid file name",
        )

    deadline = time.monotonic() + GEMINI_FILE_PROCESSING_TIMEOUT_SECONDS

    while True:
        payload, _ = _gemini_json_request(
            f"{GEMINI_API_BASE_URL}/v1beta/{file_name}",
            timeout_seconds=60,
        )
        state = str(payload.get("state") or "").upper()

        if state == "ACTIVE":
            return payload
        if state == "FAILED":
            raise HTTPException(
                status_code=502,
                detail=f"Gemini failed to process uploaded video: {payload.get('error')}",
            )
        if time.monotonic() >= deadline:
            raise HTTPException(
                status_code=504,
                detail=(
                    "Timed out waiting for Gemini to process the uploaded episode video"
                ),
            )

        time.sleep(max(1.0, GEMINI_FILE_POLL_SECONDS))


def upload_video_to_gemini(
    file_path: Path,
    display_name: str,
) -> dict:
    upload_url = start_gemini_resumable_upload(
        file_path,
        display_name,
        "video/mp4",
    )
    finalized = upload_gemini_file_bytes(upload_url, file_path)
    file_info = finalized.get("file") or {}
    file_name = file_info.get("name")

    if not file_name:
        raise HTTPException(
            status_code=502,
            detail="Gemini Files API upload response did not include file.name",
        )

    state = str(file_info.get("state") or "").upper()
    if state == "ACTIVE":
        return file_info

    return wait_for_gemini_file_active(file_name)


def select_english_subtitle_stream(
    probe: dict,
    requested_stream_index: Optional[int] = None
) -> dict:

    subtitle_streams = [
        stream
        for stream in probe.get("streams", [])
        if stream.get("codec_type") == "subtitle"
    ]

    if requested_stream_index is not None:
        selected = next(
            (
                stream
                for stream in subtitle_streams
                if stream.get("index") == requested_stream_index
            ),
            None
        )

        if selected is None:
            raise HTTPException(
                status_code=400,
                detail="Requested subtitleStreamIndex does not exist"
            )

        return selected

    english_streams = [
        stream
        for stream in subtitle_streams
        if (stream.get("tags") or {}).get("language", "").lower()
        in {"en", "eng", "english"}
    ]

    candidates = english_streams or subtitle_streams

    if not candidates:
        raise HTTPException(
            status_code=404,
            detail="Local episode contains no subtitle stream"
        )

    def subtitle_priority(stream: dict) -> tuple[int, int, int, int]:
        title = ((stream.get("tags") or {}).get("title") or "").lower()
        signs_or_forced = any(
            token in title
            for token in ("sign", "song", "forced")
        )
        explicit_dialogue = any(
            token in title
            for token in ("closed caption", "captions", "dialogue")
        )
        sdh = "sdh" in title
        return (
            1 if signs_or_forced else 0,
            0 if explicit_dialogue else 1,
            1 if sdh else 0,
            stream.get("index", 0),
        )

    return min(candidates, key=subtitle_priority)


def select_english_audio_stream(
    probe: dict,
    requested_stream_index: Optional[int] = None
) -> dict:
    audio_streams = [
        stream
        for stream in probe.get("streams", [])
        if stream.get("codec_type") == "audio"
    ]

    if requested_stream_index is not None:
        selected = next(
            (
                stream
                for stream in audio_streams
                if stream.get("index") == requested_stream_index
            ),
            None
        )
        if selected is None:
            raise HTTPException(
                status_code=400,
                detail="Requested audioStreamIndex does not exist"
            )
        return selected

    english_streams = [
        stream
        for stream in audio_streams
        if (stream.get("tags") or {}).get("language", "").lower()
        in {"en", "eng", "english"}
    ]

    candidates = english_streams or audio_streams
    if not candidates:
        raise HTTPException(
            status_code=404,
            detail="Local episode contains no audio stream"
        )

    def audio_priority(stream: dict) -> tuple[int, int, int]:
        title = ((stream.get("tags") or {}).get("title") or "").lower()
        commentary_or_descriptive = any(
            token in title
            for token in {"commentary", "descriptive", "description", "director"}
        )
        explicit_dub = "dub" in title or "english" in title
        return (
            1 if commentary_or_descriptive else 0,
            0 if explicit_dub else 1,
            stream.get("index", 0),
        )

    return min(candidates, key=audio_priority)


def _parse_srt_timestamp(value: str) -> float:

    hours, minutes, seconds = value.split(":")
    whole_seconds, milliseconds = seconds.split(",")

    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(whole_seconds)
        + int(milliseconds) / 1000.0
    )


def parse_srt_cues(
    content: str
) -> List[TranscriptCue]:

    normalized = content.replace("\r\n", "\n").strip()

    if not normalized:
        return []

    cues = []

    for block in re.split(r"\n\s*\n", normalized):
        lines = [
            line.strip()
            for line in block.splitlines()
            if line.strip()
        ]

        timing_index = next(
            (
                index
                for index, line in enumerate(lines)
                if " --> " in line
            ),
            None
        )

        if timing_index is None:
            continue

        start_value, end_value = lines[timing_index].split(
            " --> ",
            1
        )

        text = " ".join(
            lines[timing_index + 1:]
        )
        text = re.sub(r"<[^>]+>", "", text).strip()

        if not text:
            continue

        cues.append(
            TranscriptCue(
                startTimeSeconds=_parse_srt_timestamp(start_value),
                endTimeSeconds=_parse_srt_timestamp(end_value),
                text=text
            )
        )

    return cues


def load_source_dialogue_cues(
    source_file: Path,
    work_dir: Path
) -> List[TranscriptCue]:
    """Extract the best English subtitle track when the source carries one.

    Local dubbed anime episodes already include subtitle timing, so reuse that
    authoritative timing instead of estimating dialogue words in Java. Sources
    without subtitles simply render without source-dialogue captions.
    """
    try:
        probe = probe_local_episode(source_file)
        subtitle_stream = select_english_subtitle_stream(probe, None)
    except HTTPException as exception:
        if exception.status_code in {400, 404}:
            return []
        raise

    source_digest = hashlib.sha256(
        str(source_file).encode("utf-8")
    ).hexdigest()[:12]
    subtitle_path = work_dir / f"source-dialogue-{source_digest}.srt"
    try:
        run_command(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(source_file),
                "-map",
                f"0:{subtitle_stream['index']}",
                "-c:s",
                "srt",
                str(subtitle_path),
            ],
            "EXTRACT SOURCE DIALOGUE SUBTITLES"
        )
    except HTTPException:
        return []

    if not subtitle_path.exists():
        return []

    return parse_srt_cues(
        subtitle_path.read_text(encoding="utf-8", errors="replace")
    )


def source_dialogue_cues_for_scene(
    cues: List[TranscriptCue],
    start_time_seconds: float,
    end_time_seconds: float
) -> List[CaptionCue]:
    relative: List[CaptionCue] = []
    for cue in cues:
        overlap_start = max(cue.startTimeSeconds, start_time_seconds)
        overlap_end = min(cue.endTimeSeconds, end_time_seconds)
        if overlap_end <= overlap_start:
            continue
        relative.append(
            CaptionCue(
                text=cue.text,
                start_seconds=max(0.0, overlap_start - start_time_seconds),
                end_seconds=max(0.0, overlap_end - start_time_seconds),
            )
        )
    return relative


def _source_dialogue_token_key(text: str) -> str:
    """Return a conservative lexical key for overlap de-duplication."""
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def _source_dialogue_overlap_ratio(
    first: SourceDialogueWord,
    second: SourceDialogueWord,
) -> float:
    overlap = min(first.endTimeSeconds, second.endTimeSeconds) - max(
        first.startTimeSeconds,
        second.startTimeSeconds,
    )
    if overlap <= 0:
        return 0.0

    first_duration = max(0.001, first.endTimeSeconds - first.startTimeSeconds)
    second_duration = max(0.001, second.endTimeSeconds - second.startTimeSeconds)
    return overlap / min(first_duration, second_duration)


def _source_dialogue_words_are_duplicate_alternatives(
    first: SourceDialogueWord,
    second: SourceDialogueWord,
) -> bool:
    """Detect overlapping WhisperX alternatives without collapsing real speech.

    WhisperX can occasionally emit two competing tokens over nearly the same
    audio (for example ``people`` and ``people's``).  We only de-duplicate
    strongly overlapping, lexically related tokens so normal adjacent words or
    overlapping speakers are not discarded accidentally.
    """
    first_key = _source_dialogue_token_key(first.text)
    second_key = _source_dialogue_token_key(second.text)
    if not first_key or not second_key:
        return False

    lexical_match = first_key == second_key
    lexical_variant = (
        min(len(first_key), len(second_key)) >= 3
        and (first_key.startswith(second_key) or second_key.startswith(first_key))
    )
    if not (lexical_match or lexical_variant):
        return False

    return _source_dialogue_overlap_ratio(first, second) >= 0.45


def _prefer_source_dialogue_word(
    first: SourceDialogueWord,
    second: SourceDialogueWord,
) -> SourceDialogueWord:
    first_confidence = first.confidence if first.confidence is not None else -1.0
    second_confidence = second.confidence if second.confidence is not None else -1.0
    if second_confidence != first_confidence:
        return second if second_confidence > first_confidence else first

    first_key = _source_dialogue_token_key(first.text)
    second_key = _source_dialogue_token_key(second.text)
    if len(second_key) != len(first_key):
        return second if len(second_key) > len(first_key) else first

    first_index = first.wordIndex if first.wordIndex is not None else 2**31 - 1
    second_index = second.wordIndex if second.wordIndex is not None else 2**31 - 1
    return first if first_index <= second_index else second


def _deduplicate_aligned_source_words(
    words: List[SourceDialogueWord],
) -> List[SourceDialogueWord]:
    deduplicated: List[SourceDialogueWord] = []
    for word in words:
        if deduplicated and _source_dialogue_words_are_duplicate_alternatives(
            deduplicated[-1], word
        ):
            deduplicated[-1] = _prefer_source_dialogue_word(
                deduplicated[-1], word
            )
        else:
            deduplicated.append(word)
    return deduplicated


def _rebalance_source_dialogue_phrases(
    phrases: List[List[SourceDialogueWord]],
    max_words_per_phrase: int,
    max_gap_seconds: float,
) -> List[List[SourceDialogueWord]]:
    """Avoid accidental one-word fragments without destroying intentional beats."""
    balanced = [list(phrase) for phrase in phrases if phrase]
    index = 0
    while index < len(balanced):
        phrase = balanced[index]
        if len(phrase) != 1:
            index += 1
            continue

        only = phrase[0]

        if index > 0:
            previous = balanced[index - 1]
            gap = max(0.0, only.startTimeSeconds - previous[-1].endTimeSeconds)
            previous_terminal = bool(re.search(r"[.!?]$", previous[-1].text.strip()))
            previous_clause = bool(re.search(r"[,;:]$", previous[-1].text.strip()))

            # If the word limit alone produced a one-word tail, move the last
            # word from the previous phrase forward. This turns e.g.
            # "The other faction uses" / "money." into the more natural
            # "The other faction" / "uses money." while preserving timings.
            if (
                len(previous) >= 3
                and gap <= max_gap_seconds
                and not previous_terminal
                and not previous_clause
                and len(previous) >= max_words_per_phrase
            ):
                carried = previous.pop()
                balanced[index] = [carried, only]
                index += 1
                continue

            if (
                len(previous) + 1 <= max_words_per_phrase
                and gap <= max_gap_seconds
                and not previous_terminal
            ):
                previous.append(only)
                balanced.pop(index)
                continue

        if re.search(r"[.!?]$", only.text.strip()):
            index += 1
            continue

        if index + 1 < len(balanced):
            following = balanced[index + 1]
            gap = max(0.0, following[0].startTimeSeconds - only.endTimeSeconds)
            if len(following) + 1 <= max_words_per_phrase and gap <= max_gap_seconds:
                balanced[index] = [only, *following]
                balanced.pop(index + 1)
                index += 1
                continue

        index += 1

    return balanced


def aligned_source_dialogue_cues_for_scene(
    words: List[SourceDialogueWord],
    start_time_seconds: float,
    end_time_seconds: float,
    max_words_per_phrase: int = 4,
    max_gap_seconds: float = 0.55,
    max_hold_seconds: float = 0.65,
) -> List[CaptionCue]:
    """Build stable phrase captions from WhisperX word timings.

    Source dialogue used to render as a karaoke-style cumulative sentence where
    every arriving word changed the visible caption.  That made captions resize,
    jitter, and disappear through small speech pauses.  Instead we now:

    * conservatively de-duplicate overlapping WhisperX token alternatives;
    * group aligned words into stable phrases of at most four words;
    * show each complete phrase once, from its first spoken word;
    * hold a phrase through short pauses until the next phrase begins, while
      capping the hold so long silent/action gaps do not retain stale text.

    WhisperX timing remains authoritative. For GPT-final editorial requests the
    incoming word text has already passed the Java-side lexical verification
    gate, so this function must preserve that verified wording and only change
    presentation/timing.
    """
    if end_time_seconds <= start_time_seconds:
        return []

    selected = [
        word
        for word in words
        if word.endTimeSeconds > start_time_seconds
        and word.startTimeSeconds < end_time_seconds
        and word.text.strip()
    ]
    selected.sort(
        key=lambda word: (
            word.startTimeSeconds,
            word.wordIndex if word.wordIndex is not None else 2**31 - 1,
            word.supplementaryTokenId or "",
        )
    )

    # GPT-final words have already been explicitly verified against WhisperX
    # timing in Java. Do not let the legacy ASR alternative-token heuristic
    # rewrite or drop them after approval. Raw WhisperX callers retain the
    # conservative deduplication behavior.
    if not all(word.verified for word in selected):
        selected = _deduplicate_aligned_source_words(selected)
    if not selected:
        return []

    phrases: List[List[SourceDialogueWord]] = []
    current: List[SourceDialogueWord] = []

    for word in selected:
        if current:
            previous = current[-1]
            gap = word.startTimeSeconds - previous.endTimeSeconds
            previous_text = previous.text.strip()
            previous_ends_sentence = bool(re.search(r"[.!?]$", previous_text))
            previous_ends_clause = bool(re.search(r"[,;:]$", previous_text))
            if (
                len(current) >= max_words_per_phrase
                or gap > max_gap_seconds
                or previous_ends_sentence
                or (previous_ends_clause and len(current) >= 2)
            ):
                phrases.append(current)
                current = []

        current.append(word)

        text = word.text.strip()
        if re.search(r"[.!?]$", text) or (
            re.search(r"[,;:]$", text) and len(current) >= 2
        ):
            phrases.append(current)
            current = []

    if current:
        phrases.append(current)

    phrases = _rebalance_source_dialogue_phrases(
        phrases,
        max_words_per_phrase=max_words_per_phrase,
        max_gap_seconds=max_gap_seconds,
    )

    cues: List[CaptionCue] = []
    for index, phrase_words in enumerate(phrases):
        first_word = phrase_words[0]
        last_word = phrase_words[-1]
        cue_start = max(start_time_seconds, first_word.startTimeSeconds)
        spoken_end = min(end_time_seconds, last_word.endTimeSeconds)

        next_phrase_start = None
        if index + 1 < len(phrases):
            next_phrase_start = max(
                start_time_seconds,
                phrases[index + 1][0].startTimeSeconds,
            )

        if next_phrase_start is not None:
            silence_until_next = max(0.0, next_phrase_start - spoken_end)
            if silence_until_next <= max_hold_seconds:
                cue_end = min(end_time_seconds, next_phrase_start)
            else:
                cue_end = min(end_time_seconds, spoken_end + max_hold_seconds)
        else:
            cue_end = min(end_time_seconds, spoken_end + max_hold_seconds)

        if cue_end <= cue_start:
            cue_end = min(
                end_time_seconds,
                max(cue_start + 0.04, spoken_end),
            )
        if cue_end <= cue_start:
            continue

        cues.append(
            CaptionCue(
                text=" ".join(item.text.strip() for item in phrase_words),
                start_seconds=max(0.0, cue_start - start_time_seconds),
                end_seconds=max(0.0, cue_end - start_time_seconds),
            )
        )

    return cues


def get_duration(
    file_path: Path
) -> int:

    result = run_command(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ],
        "READ VIDEO DURATION"
    )

    try:

        return round(
            float(result.stdout.strip())
        )

    except ValueError:

        raise HTTPException(
            status_code=500,
            detail="Unable to determine generated video duration"
        )


def get_audio_duration(
    file_path: Path
) -> float:

    result = run_command(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ],
        "READ AUDIO DURATION"
    )

    try:

        return float(
            result.stdout.strip()
        )

    except ValueError:

        raise HTTPException(
            status_code=500,
            detail="Unable to determine narration duration"
        )


# ============================================================
# Source download
# ============================================================

def download_source(
    source_url: str,
    output_path: Path,
    label: str
) -> None:

    run_command(
        [
            "yt-dlp",
            "--no-playlist",

            "--js-runtimes",
            "deno",

            "--remote-components",
            "ejs:npm",

            "-f",
            "bv*+ba/b",

            "--merge-output-format",
            "mp4",

            "-o",
            str(output_path),

            source_url
        ],
        label
    )

    if not output_path.exists():

        raise HTTPException(
            status_code=500,
            detail="Source video was not downloaded"
        )


def resolve_creative_video_source(
    source_reference: str,
    work_dir: Path
) -> Path:

    # Fishing: permit ONLY a file already found in the allowlisted, read-only
    # Windows generated/Hooks inventory as a per-scene source, not arbitrary
    # generated files. Original hook media is never rewritten.
    hook_prefix = "generated-hooks:///"
    if source_reference.startswith(hook_prefix):
        from .fishing_hooks import _candidate_files
        relative = unquote(source_reference[len(hook_prefix):])
        matches = [
            path for _, root_type, name, path
            in _candidate_files(MEDIA_ROOT, LOCAL_MEDIA_ROOT)
            if root_type == "generated" and name == relative
        ]
        if len(matches) != 1:
            raise HTTPException(
                status_code=404,
                detail="Fishing hook source must match a real inventoried Windows clip",
            )
        return matches[0]

    local_prefix = "local-media:///"

    if source_reference.startswith(local_prefix):
        relative_path = unquote(
            source_reference[len(local_prefix):]
        )
        return resolve_local_episode(relative_path)

    validate_source_url(source_reference)

    source_digest = hashlib.sha256(
        source_reference.encode("utf-8")
    ).hexdigest()[:12]
    source_file = work_dir / f"source-{source_digest}.mp4"
    download_source(
        source_reference,
        source_file,
        "DOWNLOAD CREATIVE SOURCE"
    )

    return source_file


# ============================================================
# Image visual resolution
# ============================================================

def resolve_image_visual(
    visual: CreativeVisual,
    work_dir: Path,
    scene_order: int
) -> Path:

    if visual.type != "IMAGE":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene_order} expected IMAGE visual, "
                f"received {visual.type}"
            )
        )

    if not visual.source or not visual.source.strip():
        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene_order} IMAGE visual requires source"
            )
        )

    source = visual.source.strip()
    parsed = urlparse(source)

    if parsed.scheme in {"http", "https"}:
        suffix = Path(parsed.path).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
            suffix = ".img"

        output_path = work_dir / f"image-{scene_order}{suffix}"

        try:
            request = Request(
                source,
                headers={"User-Agent": "ContentPlatformMediaWorker/1.0"}
            )
            with urlopen(request, timeout=30) as response:
                output_path.write_bytes(response.read())
        except Exception as exception:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unable to download IMAGE visual for scene "
                    f"{scene_order}: {exception}"
                )
            ) from exception

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Downloaded IMAGE visual for scene "
                    f"{scene_order} is empty"
                )
            )

        return output_path

    candidate = Path(source)

    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        normalized_source = source.replace("\\", "/")
        if normalized_source.startswith("generated/"):
            normalized_source = normalized_source[len("generated/"):]
        resolved = (MEDIA_ROOT / normalized_source).resolve()

    media_root_resolved = MEDIA_ROOT.resolve()

    try:
        resolved.relative_to(media_root_resolved)
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene_order} IMAGE source must be inside "
                f"the generated media directory"
            )
        ) from exception

    if not resolved.exists() or not resolved.is_file():
        raise HTTPException(
            status_code=400,
            detail=(
                f"IMAGE source for scene {scene_order} does not exist: "
                f"{source}"
            )
        )

    return resolved


def _image_motion_filter(
    motion: str,
    duration: float
) -> str:

    frames = max(1, int(round(duration * 30)))
    safe_denominator = max(1, frames - 1)

    if motion == "STATIC":
        return "fps=30"

    if motion == "ZOOM_IN":
        return (
            "zoompan="
            "z='min(1.0+0.08*on/" + str(safe_denominator) + ",1.08)':"
            "x='iw/2-(iw/zoom/2)':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    if motion == "ZOOM_OUT":
        return (
            "zoompan="
            "z='max(1.08-0.08*on/" + str(safe_denominator) + ",1.0)':"
            "x='iw/2-(iw/zoom/2)':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    if motion == "PAN_LEFT":
        return (
            "zoompan="
            "z='1.08':"
            "x='(iw-iw/zoom)*(1-on/" + str(safe_denominator) + ")':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    if motion == "PAN_RIGHT":
        return (
            "zoompan="
            "z='1.08':"
            "x='(iw-iw/zoom)*(on/" + str(safe_denominator) + ")':"
            "y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30"
        )

    raise HTTPException(
        status_code=400,
        detail=f"Unsupported IMAGE motion: {motion}"
    )


def create_image_visual(
    image_file: Path,
    visual: CreativeVisual,
    duration: float,
    output_path: Path,
    scene_order: int,
    framing_policy: str = "FIT_BLUR"
) -> None:

    if duration <= 0:
        raise HTTPException(
            status_code=400,
            detail=f"Scene {scene_order} IMAGE duration must be positive"
        )

    framing = (
        visual.framing or "FIT_BLUR"
        if framing_policy == "SCENE"
        else framing_policy
    )
    motion = visual.motion or "STATIC"
    motion_filter = _image_motion_filter(motion, duration)

    if framing == "COVER_CROP":
        filter_complex = (
            "[0:v]"
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            + motion_filter +
            ",setsar=1,format=yuv420p[video]"
        )

    elif framing == "FIT_BLUR":
        filter_complex = (
            "[0:v]split=2[bg][fg];"
            "[bg]"
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            "boxblur=25:10[background];"
            "[fg]"
            "scale=1080:1920:force_original_aspect_ratio=decrease[foreground];"
            "[background][foreground]"
            "overlay=(W-w)/2:(H-h)/2[composed];"
            "[composed]" + motion_filter + ",setsar=1,format=yuv420p[video]"
        )

    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported IMAGE framing: {framing}"
        )

    run_command(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(image_file),
            "-f",
            "lavfi",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-t",
            str(duration),
            "-filter_complex",
            filter_complex,
            "-map",
            "[video]",
            "-map",
            "1:a:0",
            "-r",
            "30",
            *_creative_video_encode_args(),
            *_creative_audio_encode_args(),
            "-shortest",
            str(output_path)
        ],
        f"CREATE IMAGE VISUAL SCENE {scene_order}"
    )


# ============================================================
# Source clip creation
# ============================================================

def create_source_clip(
    source_file: Path,
    output_path: Path,
    start_time: float,
    end_time: float
) -> None:

    if end_time <= start_time:

        raise HTTPException(
            status_code=400,
            detail=(
                "Source end time must be greater "
                "than source start time"
            )
        )

    duration = end_time - start_time

    run_command(
        [
            "ffmpeg",
            "-y",

            "-ss",
            str(start_time),

            "-i",
            str(source_file),

            "-t",
            str(duration),

            "-map",
            "0:v:0",
            "-map",
            "0:a?",

            "-c:v",
            "libx264",

            "-preset",
            "veryfast",

            "-c:a",
            "aac",

            "-ar",
            "48000",

            "-ac",
            "2",

            "-movflags",
            "+faststart",

            str(output_path)
        ],
        "CREATE SOURCE CLIP"
    )


# ============================================================
# 16:9 -> 9:16 composition
#
# Complete source frame is preserved.
# A blurred copy fills the 9:16 background.
# ============================================================

def _picture_grade_source_prefix(
    picture_grade: str,
) -> tuple[str, str]:
    profile = (picture_grade or "NONE").strip().upper()
    if profile not in PICTURE_GRADE_FILTERS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported pictureGrade: {picture_grade}",
        )

    grade_filter = PICTURE_GRADE_FILTERS[profile]
    if profile == "AMV_V2_NEON_CRISP":
        # Graded/luma-bright bloom is resolved before square crop and caption
        # rendering. Only highlights glow; lower-mid scene detail stays legible.
        return (
            "[0:v]curves=all='0/0 0.16/0.095 0.50/0.545 0.83/0.910 1/1',"
            "eq=contrast=1.025:saturation=1.195,"
            "colorbalance=rs=-0.010:bs=0.020:rh=0.012:bh=-0.010:pl=1,"
            "unsharp=5:5:0.32:5:5:0.0,"
            "split=2[amv_v2_base][amv_v2_bright];"
            "[amv_v2_bright]eq=brightness=-0.115:contrast=1.75,"
            "gblur=sigma=3.0[amv_v2_glow];"
            "[amv_v2_base][amv_v2_glow]"
            "blend=all_mode=screen:all_opacity=0.095,"
            "format=yuv420p[graded_source];",
            "[graded_source]",
        )
    if grade_filter is None:
        return "", "[0:v]"

    return (
        f"[0:v]{grade_filter}[graded_source];",
        "[graded_source]",
    )


def _creative_render_profile_settings(
    render_profile: str,
) -> dict[str, object]:
    normalized = (render_profile or "STANDARD_1080").strip().upper()
    settings = CREATIVE_RENDER_PROFILES.get(normalized)
    if settings is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported renderProfile: {render_profile}",
        )
    return settings


def _cover_crop_filter(
    source_label: str,
    grade_prefix: str,
    motion: str,
    duration_seconds: Optional[float],
    focus_x: Optional[float],
    focus_y: Optional[float],
    zoom_scale: Optional[float],
    output_width: int,
    output_height: int,
    focus_end_x: Optional[float] = None,
    motion_start_offset_seconds: float = 0.0,
) -> str:
    normalized_motion = (motion or "STATIC").strip().upper()
    target_zoom = float(zoom_scale or 1.0)
    focus_x_value = 0.5 if focus_x is None else float(focus_x)
    focus_y_value = 0.5 if focus_y is None else float(focus_y)
    # Preserve the existing zero-offset expression for legacy narration and
    # start animated PLAY_SOURCE motion only after its decoded seek preroll.
    time_value = (
        f"(t-{motion_start_offset_seconds:.6f})"
        if motion_start_offset_seconds > 0 else "t"
    )

    if normalized_motion in {"PUSH_IN", "PULL_OUT"}:
        if duration_seconds is None or duration_seconds <= 0:
            raise HTTPException(
                status_code=400,
                detail=f"{normalized_motion} requires a positive VIDEO duration",
            )
        if target_zoom <= 1.0:
            raise HTTPException(
                status_code=400,
                detail=f"{normalized_motion} requires zoomScale > 1.0",
            )
        progress = f"min(1,max(0,{time_value}/{duration_seconds:.6f}))"
        eased = f"(({progress})*({progress})*(3-2*({progress})))"
        if normalized_motion == "PUSH_IN":
            zoom_expression = (
                f"(1+{target_zoom - 1.0:.6f}*{eased})"
            )
        else:
            zoom_expression = (
                f"({target_zoom:.6f}-{target_zoom - 1.0:.6f}*{eased})"
            )
    elif normalized_motion in {"PAN_LEFT", "PAN_RIGHT"}:
        if duration_seconds is None or duration_seconds <= 0:
            raise HTTPException(
                status_code=400,
                detail="COVER_CROP pan requires a positive VIDEO duration",
            )
        if focus_end_x is None or focus_x is None:
            raise HTTPException(
                status_code=400,
                detail="COVER_CROP pan requires focusX and focusEndX",
            )
        travel = float(focus_end_x) - focus_x_value
        if (normalized_motion == "PAN_RIGHT" and travel <= 0) or (
            normalized_motion == "PAN_LEFT" and travel >= 0
        ):
            raise HTTPException(
                status_code=400,
                detail="COVER_CROP pan direction must match focusX to focusEndX",
            )
        if abs(travel) > 0.35:
            raise HTTPException(
                status_code=400,
                detail="COVER_CROP pan exceeds the safe 0.35 normalized travel",
            )
        zoom_expression = f"{target_zoom:.6f}"
    elif normalized_motion == "STATIC":
        zoom_expression = f"{target_zoom:.6f}"
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported COVER_CROP VIDEO motion: {motion}",
        )

    # Scale directly from source pixels to the final canvas. The 4K
    # profile therefore does not upscale a previously rendered 1080 master.
    cover_factor = f"max({output_width}/iw,{output_height}/ih)"
    scale_w = (
        f"ceil(iw*{cover_factor}*{zoom_expression}/2)*2"
    )
    scale_h = (
        f"ceil(ih*{cover_factor}*{zoom_expression}/2)*2"
    )
    half_width = output_width / 2.0
    half_height = output_height / 2.0
    if normalized_motion in {"PAN_LEFT", "PAN_RIGHT"}:
        progress = f"min(1,max(0,{time_value}/{duration_seconds:.6f}))"
        eased = f"(({progress})*({progress})*(3-2*({progress})))"
        travel = float(focus_end_x) - focus_x_value
        focus_expression = f"({focus_x_value:.6f}+({travel:.6f})*{eased})"
        crop_x = (
            f"max(0,min(iw-{output_width},"
            f"iw*{focus_expression}-{half_width:.6f}))"
        )
    else:
        crop_x = (
            f"max(0,min(iw-{output_width},"
            f"iw*{focus_x_value:.6f}-{half_width:.6f}))"
        )
    crop_y = (
        f"max(0,min(ih-{output_height},"
        f"ih*{focus_y_value:.6f}-{half_height:.6f}))"
    )

    return (
        grade_prefix
        + source_label
        + "scale=w='"
        + scale_w
        + "':h='"
        + scale_h
        + "':eval=frame,"
        + f"crop={output_width}:{output_height}:'"
        + crop_x
        + "':'"
        + crop_y
        + "',"
        + "setsar=1,format=yuv420p[video]"
    )


def _vertical_video_filter(
    framing: str,
    motion: str = "STATIC",
    duration_seconds: Optional[float] = None,
    picture_grade: str = "NONE",
    focus_x: Optional[float] = None,
    focus_y: Optional[float] = None,
    zoom_scale: Optional[float] = None,
    render_profile: str = "STANDARD_1080",
    focus_end_x: Optional[float] = None,
    motion_start_offset_seconds: float = 0.0,
) -> str:
    profile = _creative_render_profile_settings(render_profile)
    output_width = int(profile["width"])
    output_height = int(profile["height"])
    portrait_height = int(round(output_height * 0.75))
    blur_radius = max(
        1,
        int(round(25.0 * output_width / 1080.0)),
    )
    grade_prefix, source_label = _picture_grade_source_prefix(
        picture_grade
    )

    if framing == "COVER_CROP":
        if (
            (motion or "STATIC").upper() == "STATIC"
            and focus_x is None
            and focus_y is None
            and (zoom_scale is None or abs(float(zoom_scale) - 1.0) < 1e-9)
        ):
            return (
                grade_prefix
                + source_label
                + f"scale={output_width}:{output_height}:"
                "force_original_aspect_ratio=increase,"
                + f"crop={output_width}:{output_height},"
                "setsar=1,format=yuv420p[video]"
            )
        return _cover_crop_filter(
            source_label,
            grade_prefix,
            motion,
            duration_seconds,
            focus_x,
            focus_y,
            zoom_scale,
            output_width,
            output_height,
            focus_end_x=focus_end_x,
            motion_start_offset_seconds=motion_start_offset_seconds,
        )

    portrait_framings = {
        "PORTRAIT_LEFT",
        "PORTRAIT_CENTER",
        "PORTRAIT_RIGHT",
    }

    if framing in portrait_framings:
        crop_width = "ih*3/4"

        if motion == "PAN_RIGHT":
            if duration_seconds is None or duration_seconds <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="PAN_RIGHT requires a positive VIDEO duration",
                )
            progress = f"min(1,max(0,t/{duration_seconds:.6f}))"
            crop_x = f"(iw-{crop_width})*{progress}"
        elif motion == "PAN_LEFT":
            if duration_seconds is None or duration_seconds <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="PAN_LEFT requires a positive VIDEO duration",
                )
            progress = f"min(1,max(0,t/{duration_seconds:.6f}))"
            crop_x = f"(iw-{crop_width})*(1-{progress})"
        elif motion == "STATIC":
            if framing == "PORTRAIT_LEFT":
                crop_x = "0"
            elif framing == "PORTRAIT_RIGHT":
                crop_x = f"iw-{crop_width}"
            else:
                crop_x = f"(iw-{crop_width})/2"
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported VIDEO motion: {motion}",
            )

        return (
            grade_prefix
            + source_label
            + "split=2[bg][fg];"
            "[bg]"
            + f"scale={output_width}:{output_height}:"
            "force_original_aspect_ratio=increase,"
            + f"crop={output_width}:{output_height},"
            + f"boxblur={blur_radius}:10[background];"
            "[fg]"
            + f"crop='{crop_width}':'ih':'max(0,min(iw-{crop_width},{crop_x}))':0,"
            + f"scale={output_width}:{portrait_height},"
            "setsar=1[portrait];"
            "[background][portrait]"
            "overlay=(W-w)/2:(H-h)/2,"
            "setsar=1,format=yuv420p[video]"
        )

    if framing == "SQUARE_CINEMA":
        # A real 1:1 active image region centered inside an unchanged 9:16
        # canvas. On 16:9 anime it preserves 33% more source horizontal
        # coverage than the legacy 3:4 portrait foreground, while a blurred
        # copy of the same shot fills the remaining upper/lower safe area.
        # Native audio, ASS timing and frame rate remain untouched.
        if motion != "STATIC":
            raise HTTPException(
                status_code=400,
                detail="SQUARE_CINEMA currently supports STATIC source shots only",
            )
        normalized_focus_x = (
            0.5 if focus_x is None else max(0.0, min(1.0, float(focus_x)))
        )
        crop_side = "min(iw,ih)"
        crop_x = (
            f"max(0,min(iw-{crop_side},"
            f"iw*{normalized_focus_x:.6f}-{crop_side}/2))"
        )
        crop_y = f"(ih-{crop_side})/2"
        return (
            grade_prefix
            + source_label
            + "split=2[bg][fg];"
            "[bg]"
            + f"scale={output_width}:{output_height}:"
            "force_original_aspect_ratio=increase,"
            + f"crop={output_width}:{output_height},"
            + f"boxblur={blur_radius}:10[background];"
            "[fg]"
            + f"crop='{crop_side}':'{crop_side}':'{crop_x}':'{crop_y}',"
            + f"scale={output_width}:{output_width},setsar=1[square];"
            "[background][square]"
            "overlay=(W-w)/2:(H-h)/2,"
            "setsar=1,format=yuv420p[video]"
        )

    if framing == "FIT_BLUR":
        return (
            grade_prefix
            + source_label
            + "split=2[bg][fg];"
            "[bg]"
            + f"scale={output_width}:{output_height}:"
            "force_original_aspect_ratio=increase,"
            + f"crop={output_width}:{output_height},"
            + f"boxblur={blur_radius}:10"
            "[background];"
            "[fg]"
            + f"scale={output_width}:{output_height}:"
            "force_original_aspect_ratio=decrease"
            "[foreground];"
            "[background][foreground]"
            "overlay=(W-w)/2:(H-h)/2,"
            "setsar=1,format=yuv420p[video]"
        )

    raise HTTPException(
        status_code=400,
        detail=f"Unsupported VIDEO framing: {framing}"
    )


def scene_picture_grade(scene: CreativeScene, request_grade: Optional[str]) -> str:
    """AI owns the scene's picture choice; the worker owns deterministic filters.

    Absent scene overrides preserve the existing global grade for all legacy
    Shorts. This changes picture processing only, never audio/caption clocks.
    """
    if scene.visual is not None and scene.visual.pictureGrade is not None:
        return scene.visual.pictureGrade
    return request_grade or "NONE"


def resolve_video_framing(
    scene: CreativeScene,
    framing_policy: str
) -> str:

    if framing_policy != "SCENE":
        return framing_policy

    if (
        scene.visual is not None
        and scene.visual.type == "VIDEO"
    ):
        return scene.visual.framing or "PORTRAIT_CENTER"

    return "PORTRAIT_CENTER"


def _shot_edit_crop_x_expression(
    scene_start_time_seconds: float,
    duration_seconds: float,
    edits: List[VideoShotEdit],
) -> str:
    crop_width = "ih*3/4"
    default_x = f"(iw-{crop_width})/2"
    expression = default_x

    usable = [
        edit for edit in edits
        if edit.endTimeSeconds > scene_start_time_seconds
        and edit.startTimeSeconds < scene_start_time_seconds + duration_seconds
    ]
    usable.sort(key=lambda edit: edit.startTimeSeconds)

    for edit in reversed(usable):
        rel_start = max(0.0, edit.startTimeSeconds - scene_start_time_seconds)
        rel_end = min(duration_seconds, edit.endTimeSeconds - scene_start_time_seconds)
        if rel_end <= rel_start:
            continue

        focused_x = None
        if edit.focusX is not None:
            normalized_focus = max(
                0.0,
                min(1.0, float(edit.focusX)),
            )
            focused_x = (
                f"(iw*{normalized_focus:.6f})"
                f"-({crop_width}/2)"
            )

        if edit.motion == "PAN_RIGHT":
            span = max(0.001, rel_end - rel_start)
            progress = f"min(1,max(0,(t-{rel_start:.6f})/{span:.6f}))"
            if focused_x is not None:
                # Automated anime pans should stay anchored on the detected
                # subject instead of sweeping across the entire 16:9 frame.
                travel = f"(iw-{crop_width})*0.18"
                x_value = f"({focused_x})+({travel})*{progress}"
            else:
                x_value = f"(iw-{crop_width})*{progress}"
        elif edit.motion == "PAN_LEFT":
            span = max(0.001, rel_end - rel_start)
            progress = f"min(1,max(0,(t-{rel_start:.6f})/{span:.6f}))"
            if focused_x is not None:
                travel = f"(iw-{crop_width})*0.18"
                x_value = f"({focused_x})-({travel})*{progress}"
            else:
                x_value = f"(iw-{crop_width})*(1-{progress})"
        elif focused_x is not None:
            # focusX is more precise than the coarse LEFT/CENTER/RIGHT bucket.
            # Center the 3:4 portrait crop on the detected dominant subject.
            x_value = focused_x
        elif edit.framing == "PORTRAIT_LEFT":
            x_value = "0"
        elif edit.framing == "PORTRAIT_RIGHT":
            x_value = f"iw-{crop_width}"
        else:
            x_value = default_x

        expression = (
            f"if(between(t,{rel_start:.6f},{rel_end:.6f}),"
            f"{x_value},{expression})"
        )
    return expression


def _vertical_video_filter_with_shot_edits(
    scene_start_time_seconds: float,
    duration_seconds: float,
    edits: List[VideoShotEdit],
    picture_grade: str = "NONE",
    render_profile: str = "STANDARD_1080",
    pretrim_offset_seconds: float = 0.0,
) -> str:
    # Source-native square picture may follow independently evidenced shot
    # CUT boundaries without changing the 1:1 picture geometry. Every edit
    # is still STATIC within a shot; no automated pan/zoom across characters.
    if not math.isfinite(pretrim_offset_seconds) or pretrim_offset_seconds < 0:
        raise ValueError("Shot cut pretrim offset must be finite and nonnegative")
    square_edits = [edit for edit in edits if edit.framing == "SQUARE_CINEMA"]
    if square_edits:
        ordered = sorted(edits, key=lambda edit: edit.startTimeSeconds)
        lead_in = ordered[0].startTimeSeconds - scene_start_time_seconds
        scene_end = scene_start_time_seconds + duration_seconds
        invalid = (
            len(square_edits) != len(edits)
            or len(ordered) > 24
            or any(edit.motion != "STATIC" for edit in ordered)
            or lead_in < -0.02
            or lead_in > SOURCE_BOUNDARY_PADDING_SECONDS + 0.02
            or ordered[-1].endTimeSeconds < scene_end - 0.02
        )
        if not invalid:
            for previous, current in zip(ordered, ordered[1:]):
                # Reject skipped source footage as well as ambiguous overlap.
                # The timestamp is the editor-verified natural CAMERA CUT.
                boundary_error = (
                    current.startTimeSeconds - previous.endTimeSeconds
                )
                if abs(boundary_error) > 0.02:
                    invalid = True
                    break
        if invalid:
            raise HTTPException(
                status_code=400,
                detail=(
                    "SQUARE_CINEMA requires contiguous, static, same-ratio "
                    "shot edits covering the complete normalized source scene"
                ),
            )

        if len(ordered) == 1:
            # Preserve the previously tested one-shot audio/caption behavior.
            return _vertical_video_filter(
                "SQUARE_CINEMA",
                picture_grade=picture_grade,
                focus_x=ordered[0].focusX,
                render_profile=render_profile,
            )

        profile = _creative_render_profile_settings(render_profile)
        out_width = int(profile["width"])
        out_height = int(profile["height"])
        blur_radius = max(1, int(round(25.0 * out_width / 1080.0)))
        crop_side = "min(iw,ih)"
        first_focus = (
            0.5 if ordered[0].focusX is None
            else max(0.0, min(1.0, float(ordered[0].focusX)))
        )
        x_expr = f"(iw*{first_focus:.6f}-{crop_side}/2)"
        for edit in ordered[1:]:
            focus = (
                0.5 if edit.focusX is None
                else max(0.0, min(1.0, float(edit.focusX)))
            )
            # Crop is evaluated BEFORE PLAY_SOURCE's seek-preroll trim
            # (the normalized trim occurs after the composition graph).
            # On a local -ss seek, the first selected scene frame appears
            # at t=pretrim_offset_seconds, not t=0. Without this offset,
            # every time-based focus cut may fire before the first scene frame.
            rel_cut = max(
                0.0,
                pretrim_offset_seconds
                + edit.startTimeSeconds - scene_start_time_seconds,
            )
            x_expr = (
                f"if(gte(t,{rel_cut:.6f}),"
                f"iw*{focus:.6f}-{crop_side}/2,{x_expr})"
            )
        crop_x = f"max(0,min(iw-{crop_side},{x_expr}))"
        grade_prefix, source_label = _picture_grade_source_prefix(
            picture_grade
        )
        return (
            grade_prefix
            + source_label
            + "split=2[bg][fg];"
            "[bg]"
            + f"scale={out_width}:{out_height}:"
            "force_original_aspect_ratio=increase,"
            + f"crop={out_width}:{out_height},"
            + f"boxblur={blur_radius}:10[background];"
            "[fg]"
            + f"crop='{crop_side}':'{crop_side}':'{crop_x}':"
            + f"'(ih-{crop_side})/2',"
            + f"scale={out_width}:{out_width},setsar=1[square];"
            "[background][square]"
            "overlay=(W-w)/2:(H-h)/2,"
            "setsar=1,format=yuv420p[video]"
        )
    profile = _creative_render_profile_settings(render_profile)
    output_width = int(profile["width"])
    output_height = int(profile["height"])
    portrait_height = int(round(output_height * 0.75))
    blur_radius = max(
        1,
        int(round(25.0 * output_width / 1080.0)),
    )
    crop_width = "ih*3/4"
    grade_prefix, source_label = _picture_grade_source_prefix(
        picture_grade
    )
    crop_x = _shot_edit_crop_x_expression(
        scene_start_time_seconds,
        duration_seconds,
        edits,
    )
    # In mixed-action scenes a portrait edit must not crop away the other
    # fighter/weapon/room. Keep the original full frame on FIT_BLUR intervals
    # while preserving the same uninterrupted video and narration timeline.
    # All edit clocks are source-absolute; FFmpeg overlay clocks are scene-local.
    wide_intervals = []
    for edit in edits:
        if edit.framing != "FIT_BLUR":
            continue
        rel_start = max(
            0.0, edit.startTimeSeconds - scene_start_time_seconds
        )
        rel_end = min(
            duration_seconds,
            edit.endTimeSeconds - scene_start_time_seconds,
        )
        if rel_end > rel_start:
            wide_intervals.append(
                f"between(t,{rel_start:.6f},{rel_end:.6f})"
            )
    if wide_intervals:
        wide_enabled = "+".join(wide_intervals)
        return (
            grade_prefix
            + source_label
            + "split=3[bg][fit][fg];"
            "[bg]"
            + f"scale={output_width}:{output_height}:force_original_aspect_ratio=increase,"
            + f"crop={output_width}:{output_height},"
            + f"boxblur={blur_radius}:10[background];"
            "[fit]"
            + f"scale={output_width}:{output_height}:force_original_aspect_ratio=decrease,"
            + "setsar=1[wide];"
            "[fg]"
            + f"crop='{crop_width}':'ih':'max(0,min(iw-{crop_width},{crop_x}))':0,"
            + f"scale={output_width}:{portrait_height},setsar=1[portrait];"
            "[background][wide]overlay=(W-w)/2:(H-h)/2[widebase];"
            "[widebase][portrait]overlay=(W-w)/2:(H-h)/2:"
            + f"enable='not(min(1,{wide_enabled}))',"
            + "setsar=1,format=yuv420p[video]"
        )
    return (
        grade_prefix
        + source_label
        + "split=2[bg][fg];"
        "[bg]"
        + f"scale={output_width}:{output_height}:force_original_aspect_ratio=increase,"
        + f"crop={output_width}:{output_height},"
        + f"boxblur={blur_radius}:10[background];"
        "[fg]"
        + f"crop='{crop_width}':'ih':'max(0,min(iw-{crop_width},{crop_x}))':0,"
        + f"scale={output_width}:{portrait_height},setsar=1[portrait];"
        "[background][portrait]overlay=(W-w)/2:(H-h)/2,"
        "setsar=1,format=yuv420p[video]"
    )


def _scene_shot_edits(
    all_edits: Optional[List[VideoShotEdit]],
    scene_order: int,
) -> List[VideoShotEdit]:
    if not all_edits:
        return []
    return [edit for edit in all_edits if edit.sceneOrder == scene_order]


def _creative_video_encode_args(
    render_profile: str = "STANDARD_1080",
) -> List[str]:
    profile = _creative_render_profile_settings(render_profile)
    common = [
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-colorspace", "bt709",
        "-color_range", "tv",
    ]

    if CREATIVE_VIDEO_ENCODER == "libx264":
        encoder_args = [
            "-c:v", "libx264",
            "-preset", str(profile["x264Preset"]),
            "-crf", str(profile["x264Crf"]),
        ]
        x264_threads = profile.get("x264Threads")
        if x264_threads:
            encoder_args.extend([
                "-threads",
                str(x264_threads),
            ])
        return [
            *encoder_args,
            *common,
        ]

    if CREATIVE_VIDEO_ENCODER == "h264_nvenc":
        return [
            "-c:v", "h264_nvenc",
            "-preset", CREATIVE_NVENC_PRESET,
            "-tune", CREATIVE_NVENC_TUNE,
            "-rc", "vbr",
            "-cq", str(profile["nvencCq"]),
            "-b:v", "0",
            *common,
        ]

    raise RuntimeError(
        "Unsupported CREATIVE_VIDEO_ENCODER: "
        + CREATIVE_VIDEO_ENCODER
    )


def _creative_audio_encode_args() -> List[str]:
    return [
        "-c:a", "aac",
        "-b:a", CREATIVE_AUDIO_BITRATE,
        "-ar", "48000",
        "-ac", "2",
    ]


def _creative_loudnorm_true_peak_target() -> float:
    return (
        CREATIVE_MASTER_TRUE_PEAK_DBTP
        - max(0.0, CREATIVE_MASTER_CODEC_HEADROOM_DB)
    )


def _creative_loudnorm_measure_filter() -> str:
    return (
        f"loudnorm=I={CREATIVE_MASTER_LUFS:.1f}:"
        f"TP={_creative_loudnorm_true_peak_target():.1f}:"
        f"LRA={CREATIVE_MASTER_LRA:.1f}:"
        "print_format=json"
    )


def _parse_creative_loudnorm_measurement(
    stderr_text: str,
) -> dict[str, float]:
    text = stderr_text or ""
    end = text.rfind("}")
    start = text.rfind("{", 0, end + 1)
    if start < 0 or end <= start:
        raise HTTPException(
            status_code=500,
            detail="FFmpeg loudnorm first pass did not return JSON",
        )

    try:
        payload = json.loads(text[start : end + 1])
        measurement = {
            "input_i": float(payload["input_i"]),
            "input_tp": float(payload["input_tp"]),
            "input_lra": float(payload["input_lra"]),
            "input_thresh": float(payload["input_thresh"]),
            "target_offset": float(payload["target_offset"]),
        }
    except (
        KeyError,
        TypeError,
        ValueError,
        json.JSONDecodeError,
    ) as exception:
        raise HTTPException(
            status_code=500,
            detail="FFmpeg loudnorm first pass returned invalid metrics",
        ) from exception

    if not all(math.isfinite(value) for value in measurement.values()):
        raise HTTPException(
            status_code=500,
            detail="FFmpeg loudnorm first pass returned non-finite metrics",
        )
    return measurement


def _creative_loudnorm_second_pass_filter(
    measurement: dict[str, float],
) -> str:
    # Explicit dynamic mode is intentional. A linear +2dB gain is often
    # impossible for anime mixes whose dialogue/action peaks already sit near
    # the true-peak ceiling. Supplying measured first-pass values gives
    # loudnorm the information needed to hit integrated loudness while
    # dynamically containing those peaks.
    return (
        f"loudnorm=I={CREATIVE_MASTER_LUFS:.1f}:"
        f"TP={_creative_loudnorm_true_peak_target():.1f}:"
        f"LRA={CREATIVE_MASTER_LRA:.1f}:"
        f"measured_I={measurement['input_i']:.3f}:"
        f"measured_TP={measurement['input_tp']:.3f}:"
        f"measured_LRA={measurement['input_lra']:.3f}:"
        f"measured_thresh={measurement['input_thresh']:.3f}:"
        f"offset={measurement['target_offset']:.3f}:"
        "linear=false:"
        "print_format=summary"
    )


def _creative_audio_input_command(
    concat_file: Path,
    audio_overlays: list[tuple[Path, float, float]],
) -> list[str]:
    command = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-nostats",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
    ]
    for overlay_path, _, _ in audio_overlays:
        command.extend(["-i", str(overlay_path)])
    return command


def _creative_audio_mix_filter_parts(
    audio_overlays: list[tuple[Path, float, float]],
) -> tuple[list[str], str]:
    filter_parts = ["[0:a:0]volume=1.0[base]"]
    mix_labels = ["[base]"]

    for index, (_, delay_seconds, volume) in enumerate(
        audio_overlays,
        start=1,
    ):
        delay_ms = max(
            0,
            int(round(delay_seconds * 1000.0)),
        )
        label = f"overlay{index}"
        filter_parts.append(
            f"[{index}:a:0]volume={volume:.4f},"
            f"adelay={delay_ms}:all=1[{label}]"
        )
        mix_labels.append(f"[{label}]")

    mixed_label = "mixed"
    filter_parts.append(
        "".join(mix_labels)
        + f"amix=inputs={len(mix_labels)}:"
        "duration=first:dropout_transition=0:"
        "normalize=0"
        + f"[{mixed_label}]"
    )
    return filter_parts, mixed_label


def measure_creative_mastering_inputs(
    concat_file: Path,
    audio_overlays: Optional[list[tuple[Path, float, float]]] = None,
) -> dict[str, float]:
    overlays = audio_overlays or []
    command = _creative_audio_input_command(
        concat_file,
        overlays,
    )
    measure_filter = _creative_loudnorm_measure_filter()

    if not overlays:
        command.extend([
            "-map", "0:a:0",
            "-vn",
            "-af", measure_filter,
            "-f", "null",
            "-",
        ])
    else:
        filter_parts, mixed_label = _creative_audio_mix_filter_parts(
            overlays,
        )
        filter_parts.append(
            f"[{mixed_label}]{measure_filter}[analysis]"
        )
        command.extend([
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[analysis]",
            "-vn",
            "-f",
            "null",
            "-",
        ])

    result = run_command(
        command,
        "MEASURE CREATIVE MASTER FIRST PASS",
    )
    return _parse_creative_loudnorm_measurement(
        result.stderr,
    )


def measure_audio_file_loudness(
    input_path: Path,
) -> dict[str, float]:
    result = run_command(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(input_path),
            "-map",
            "0:a:0",
            "-vn",
            "-af",
            _creative_loudnorm_measure_filter(),
            "-f",
            "null",
            "-",
        ],
        "MEASURE AUDIO FILE LOUDNESS",
    )
    return _parse_creative_loudnorm_measurement(
        result.stderr,
    )


def remaster_video_audio_two_pass(
    input_path: Path,
    output_path: Path,
) -> tuple[dict[str, float], dict[str, float]]:
    first_pass = measure_audio_file_loudness(
        input_path,
    )
    run_command(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-nostats",
            "-i",
            str(input_path),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-c:v",
            "copy",
            "-af",
            _creative_loudnorm_second_pass_filter(first_pass),
            *_creative_audio_encode_args(),
            "-movflags",
            "+faststart",
            str(output_path),
        ],
        "TWO PASS AUDIO MASTERING PREVIEW",
    )
    if not output_path.is_file() or output_path.stat().st_size <= 0:
        raise HTTPException(
            status_code=500,
            detail="Two-pass mastering preview was not created",
        )
    second_pass = measure_audio_file_loudness(
        output_path,
    )
    return first_pass, second_pass


def _apply_creative_finish_and_caption(
    filter_graph: str,
    source_label: str,
    caption_file: Optional[Path],
    render_profile: str,
    source_clip_duration_seconds: Optional[float] = None,
    source_clip_start_offset_seconds: float = 0.0,
) -> tuple[str, str]:
    profile = _creative_render_profile_settings(render_profile)
    current_label = source_label
    finish_filter = profile["finishFilter"]

    # Preserve the source scene's exact chosen duration and give ASS subtitles
    # a true zero-based presentation clock. Output -t alone is insufficient on
    # MKVs where the demuxer's seek preroll can extend encoded stream lengths.
    # Restrict this filter to PLAY_SOURCE callers; narration remains unchanged.
    if source_clip_duration_seconds is not None:
        if not 0.0 < source_clip_duration_seconds:
            raise ValueError("Source clip trim requires positive duration")
        if not 0.0 <= source_clip_start_offset_seconds:
            raise ValueError("Source clip trim start offset cannot be negative")
        filter_graph += (
            f";{current_label}trim=start={source_clip_start_offset_seconds:.6f}:"
            f"duration={source_clip_duration_seconds:.6f},"
            "setpts=PTS-STARTPTS[normalized-source]"
        )
        current_label = "[normalized-source]"

    if finish_filter is not None:
        filter_graph += (
            f";{current_label}{finish_filter}[finished]"
        )
        current_label = "[finished]"

    if caption_file is not None:
        escaped_caption_path = escape_ffmpeg_filter_path(caption_file)
        filter_graph += (
            f";{current_label}ass="
            + f"filename='{escaped_caption_path}'"
            + "[captioned]"
        )
        current_label = "[captioned]"

    return filter_graph, current_label


def _video_filter_with_optional_ass(
    framing: str,
    caption_file: Optional[Path] = None,
    motion: str = "STATIC",
    duration_seconds: Optional[float] = None,
    picture_grade: str = "NONE",
    focus_x: Optional[float] = None,
    focus_y: Optional[float] = None,
    zoom_scale: Optional[float] = None,
    render_profile: str = "STANDARD_1080",
    source_clip_duration_seconds: Optional[float] = None,
    source_clip_start_offset_seconds: float = 0.0,
    focus_end_x: Optional[float] = None,
) -> tuple[str, str]:
    filter_graph = _vertical_video_filter(
        framing,
        motion=motion,
        duration_seconds=duration_seconds,
        picture_grade=picture_grade,
        focus_x=focus_x,
        focus_y=focus_y,
        zoom_scale=zoom_scale,
        render_profile=render_profile,
        focus_end_x=focus_end_x,
        # PLAY_SOURCE decodes up to 3s earlier than the approved actor clip.
        # The easing timeline starts when the output's visible clip starts.
        motion_start_offset_seconds=source_clip_start_offset_seconds,
    )
    return _apply_creative_finish_and_caption(
        filter_graph,
        "[video]",
        caption_file,
        render_profile,
        source_clip_duration_seconds=source_clip_duration_seconds,
        source_clip_start_offset_seconds=source_clip_start_offset_seconds,
    )


def _write_caption_track(
    caption_text: Optional[str],
    caption_style: str,
    caption_duration_seconds: float,
    phrase_timing: bool,
    output_path: Path,
    timing_audio_path: Optional[Path] = None,
    render_profile: str = "STANDARD_1080",
) -> Optional[Path]:
    if not caption_text or not caption_text.strip():
        return None
    if caption_duration_seconds <= 0:
        raise HTTPException(
            status_code=400,
            detail="Caption duration must be positive",
        )

    try:
        profile = _creative_render_profile_settings(render_profile)
        write_caption_ass(
            caption_text=caption_text,
            duration_seconds=caption_duration_seconds,
            caption_style=caption_style or "NORMAL",
            phrase_timing=phrase_timing,
            output_path=output_path,
            timing_audio_path=timing_audio_path,
            canvas_width=int(profile["width"]),
            canvas_height=int(profile["height"]),
        )
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail=str(exception),
        ) from exception

    return output_path


def build_scene_timeline(
    scenes: List[CreativeScene],
    rendered_scene_paths: List[Path],
) -> tuple[dict[int, float], dict[int, float], float]:
    """Return scene start/duration maps for final-timeline audio placement."""
    if len(scenes) != len(rendered_scene_paths):
        raise ValueError("Scene/path count mismatch while building audio timeline")

    starts: dict[int, float] = {}
    durations: dict[int, float] = {}
    cursor = 0.0

    for scene, scene_path in zip(
        scenes,
        rendered_scene_paths,
        strict=True,
    ):
        duration = get_duration(scene_path)
        starts[scene.order] = cursor
        durations[scene.order] = duration
        cursor += duration

    return starts, durations, cursor


def resolve_audio_design_asset(source: str) -> Path:
    """Resolve an approved local audio asset beneath MEDIA_ROOT."""
    normalized = (source or "").strip()
    if not normalized:
        raise HTTPException(
            status_code=400,
            detail="Audio asset source cannot be empty",
        )

    if normalized.startswith("generated/"):
        normalized = normalized[len("generated/"):]

    candidate = (MEDIA_ROOT / normalized).resolve()
    media_root = MEDIA_ROOT.resolve()
    if not candidate.is_relative_to(media_root):
        raise HTTPException(
            status_code=400,
            detail="Audio asset source must remain inside generated media root",
        )
    if not candidate.exists() or not candidate.is_file():
        raise HTTPException(
            status_code=400,
            detail=f"Audio asset not found: {source}",
        )
    return candidate


def _prepare_background_bed_asset(
    bed: BackgroundBedConfig,
    duration_seconds: float,
    work_dir: Path,
) -> Path:
    if bed.source:
        source_path = resolve_audio_design_asset(bed.source)
        output_path = work_dir / "audio-background-bed-custom.wav"
        run_command(
            [
                "ffmpeg",
                "-y",
                "-stream_loop",
                "-1",
                "-i",
                str(source_path),
                "-t",
                f"{duration_seconds:.6f}",
                "-vn",
                "-ar",
                "48000",
                "-ac",
                "2",
                str(output_path),
            ],
            "PREPARE CUSTOM BACKGROUND BED",
        )
        return output_path

    bed_type = bed.type.upper()
    output_path = work_dir / f"audio-{bed_type.lower()}.wav"
    if bed_type == "ROAST_BED":
        generate_roast_bed(
            duration_seconds,
            output_path,
        )
    elif bed_type == "ROAST_BED_V2":
        generate_roast_bed_v2(
            duration_seconds,
            output_path,
        )
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported background bed type: {bed.type}",
        )
    return output_path


def prepare_audio_overlays(
    audio_design: Optional[CreativeAudioDesign],
    scenes: List[CreativeScene],
    rendered_scene_paths: List[Path],
    work_dir: Path,
) -> list[tuple[Path, float, float]]:
    """Generate prototype background/SFX assets and place them on the final timeline."""
    if audio_design is None:
        return []

    starts, durations, total_duration = build_scene_timeline(
        scenes,
        rendered_scene_paths,
    )
    overlays: list[tuple[Path, float, float]] = []

    bed = audio_design.backgroundBed
    if bed is not None:
        if bed.startSceneOrder not in starts:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Background bed startSceneOrder does not exist: "
                    f"{bed.startSceneOrder}"
                ),
            )

        bed_start = starts[bed.startSceneOrder]
        if bed.endBeforeSceneOrder is None:
            bed_end = total_duration
        else:
            if bed.endBeforeSceneOrder not in starts:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Background bed endBeforeSceneOrder does not exist: "
                        f"{bed.endBeforeSceneOrder}"
                    ),
                )
            bed_end = starts[bed.endBeforeSceneOrder]

        bed_duration = bed_end - bed_start
        if bed_duration <= 0:
            raise HTTPException(
                status_code=400,
                detail="Background bed must have positive duration",
            )

        bed_path = _prepare_background_bed_asset(
            bed,
            bed_duration,
            work_dir,
        )
        overlays.append(
            (bed_path, bed_start, bed.volume)
        )

    for index, cue in enumerate(audio_design.soundEffects, start=1):
        if cue.sceneOrder not in starts:
            raise HTTPException(
                status_code=400,
                detail=(
                    "SFX sceneOrder does not exist: "
                    f"{cue.sceneOrder}"
                ),
            )
        if cue.offsetSeconds > durations[cue.sceneOrder] + 0.05:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"SFX {cue.type} offset {cue.offsetSeconds:.2f}s exceeds "
                    f"scene {cue.sceneOrder} duration "
                    f"{durations[cue.sceneOrder]:.2f}s"
                ),
            )

        if cue.source:
            effect_path = resolve_audio_design_asset(cue.source)
        else:
            effect_path = (
                work_dir /
                f"audio-sfx-{index}-{cue.type.lower()}.wav"
            )
            try:
                generate_sfx(
                    cue.type,
                    effect_path,
                )
            except ValueError as exception:
                raise HTTPException(
                    status_code=400,
                    detail=str(exception),
                ) from exception

        overlays.append(
            (
                effect_path,
                starts[cue.sceneOrder] + cue.offsetSeconds,
                cue.volume,
            )
        )

    return overlays


def _probe_creative_audio_handoff_stage(
    path: Path,
    *,
    concat_input: bool = False,
) -> dict:
    """Bounded read-only AAC packet metadata, before temporary clips vanish."""
    command = ["ffprobe", "-v", "error"]
    if concat_input:
        command.extend(["-f", "concat", "-safe", "0"])
    command.extend([
        "-select_streams", "a:0", "-show_streams", "-show_packets",
        "-show_entries",
        "stream=codec_name,sample_rate,start_time,duration:"
        "packet=pts_time,duration_time",
        "-of", "json", str(path),
    ])
    result = run_command(command, "DIAGNOSE CREATIVE AAC HANDOFF")
    try:
        probe = json.loads(result.stdout)
    except (ValueError, TypeError) as exception:
        raise HTTPException(
            status_code=502, detail="Invalid creative AAC handoff diagnostic"
        ) from exception
    streams = probe.get("streams") or []
    audio = streams[0] if streams else {}
    packets = probe.get("packets") or []
    sample_rate = int(audio.get("sample_rate") or 0)
    if audio.get("codec_name") != "aac" or sample_rate <= 0 or not packets:
        raise HTTPException(
            status_code=422, detail="AAC handoff diagnostic requires AAC audio"
        )
    expected = 1024.0 / sample_rate
    anomalies: list[dict] = []
    duration_sum = 0.0
    for index, packet in enumerate(packets):
        try:
            duration = float(packet["duration_time"])
            pts = float(packet["pts_time"])
        except (KeyError, TypeError, ValueError) as exception:
            raise HTTPException(
                status_code=422, detail="Incomplete creative AAC packet timing"
            ) from exception
        duration_sum += duration
        if abs(duration - expected) > 0.0001:
            anomalies.append({
                "index": index,
                "ptsSeconds": round(pts, 6),
                "durationSeconds": round(duration, 6),
                "excessSeconds": round(duration - expected, 6),
            })
    first_pts = float(packets[0]["pts_time"])
    last = packets[-1]
    last_end = float(last["pts_time"]) + float(last["duration_time"])
    return {
        "codec": "aac",
        "sampleRate": sample_rate,
        "packetCount": len(packets),
        "expectedPacketDurationSeconds": round(expected, 9),
        "packetDurationSumSeconds": round(duration_sum, 6),
        "firstPtsSeconds": round(first_pts, 6),
        "lastPacketEndSeconds": round(last_end, 6),
        "outlierCount": len(anomalies),
        "outlierExcessTotalSeconds": round(
            sum(item["excessSeconds"] for item in anomalies), 6
        ),
        "largestDurationOutliers": sorted(
            anomalies, key=lambda item: abs(item["excessSeconds"]),
            reverse=True,
        )[:6],
    }


def finalize_creative_video(
    concat_file: Path,
    output_path: Path,
    audio_overlays: Optional[list[tuple[Path, float, float]]] = None,
    brand_ass: Optional[Path] = None,
    render_profile: str = "STANDARD_1080",
) -> None:
    # All scenes share one 1080x1920 H.264/AAC contract. Video is copied;
    # only the final audio is decoded/mixed/mastered/re-encoded. Mastering is
    # measured first, then rendered from the same source/mix with the exact
    # first-pass values so integrated loudness is not guessed from a blind
    # single-pass loudnorm invocation.
    overlays = audio_overlays or []
    first_pass = measure_creative_mastering_inputs(
        concat_file,
        overlays,
    )
    loudnorm = _creative_loudnorm_second_pass_filter(
        first_pass,
    )
    # Mastered AAC must follow the decoded sample clock, not inherited
    # scene/concat packet-duration metadata. This does not change source
    # clips, tempo, captions, video PTS or the measured loudness recipe.
    # Proven on source95 with genuine original-dub words and video framing.
    # AAC encoding can overshoot the measured loudnorm true-peak target.
    # Fishing's mobile-safe profile reins in real source impact transients
    # without globally changing accepted AMV/Recap mastering or original files.
    peak_safety = (
        ",alimiter=limit=0.84:attack=5:release=75:level=0"
        if render_profile == "FISHING_VERTICAL_1080_HD_SAFE" else ""
    )
    final_audio_filter = (
        loudnorm + peak_safety + ",aresample=48000:async=0,asetpts=N/SR/TB"
    )
    command = _creative_audio_input_command(
        concat_file,
        overlays,
    )

    branded_video_args = (
        ["-vf", "ass=filename='" + escape_ffmpeg_filter_path(brand_ass) + "'",
         *_creative_video_encode_args(render_profile)]
        if brand_ass is not None else ["-c:v", "copy"]
    )

    if not overlays:
        command.extend([
            "-map", "0:v:0",
            "-map", "0:a:0",
            *branded_video_args,
            "-af", final_audio_filter,
            *_creative_audio_encode_args(),
            "-movflags", "+faststart",
            str(output_path),
        ])
        run_command(
            command,
            "FINALIZE CREATIVE VIDEO TWO PASS MASTER",
        )
        return

    filter_parts, mixed_label = _creative_audio_mix_filter_parts(
        overlays,
    )
    filter_parts.append(
        f"[{mixed_label}]{final_audio_filter}[master]"
    )

    command.extend([
        "-filter_complex",
        ";".join(filter_parts),
        "-map", "0:v:0",
        "-map", "[master]",
        *branded_video_args,
        *_creative_audio_encode_args(),
        "-movflags", "+faststart",
        str(output_path),
    ])

    run_command(
        command,
        "FINALIZE CREATIVE VIDEO WITH TWO PASS AUDIO DESIGN MASTER",
    )



def create_vertical_video(
    input_file: Path,
    output_file: Path,
    framing: str = "FIT_BLUR",
    output_frame_rate: str = "30"
) -> None:

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(input_file),

            "-filter_complex",
            _vertical_video_filter(framing),

            "-map",
            "[video]",

            "-map",
            "0:a?",

            "-r",
            output_frame_rate,

            *_creative_video_encode_args(),

            *_creative_audio_encode_args(),

            "-movflags",
            "+faststart",

            str(output_file)
        ],
        "CREATE VERTICAL VIDEO"
    )


# ============================================================
# Freeze frame
# ============================================================

def create_freeze_frame(
    source_file: Path,
    output_path: Path,
    timestamp: float
) -> None:

    run_command(
        [
            "ffmpeg",
            "-y",

            "-ss",
            str(timestamp),

            "-i",
            str(source_file),

            "-frames:v",
            "1",

            "-update",
            "1",

            str(output_path)
        ],
        "CREATE FREEZE FRAME"
    )

    if not output_path.exists():

        raise HTTPException(
            status_code=500,
            detail="Failed to create freeze frame"
        )


# ============================================================
# Caption rendering
#
# Captions are rendered through a generated ASS track rather
# than a single drawtext expression. This gives us reusable
# phrase timing, safe wrapping, strong outlines and stable
# placement for both V1 and V1.5.
# ============================================================

def add_caption(
    input_file: Path,
    output_file: Path,
    caption_text: Optional[str],
    caption_style: str,
    caption_duration_seconds: float,
    phrase_timing: bool,
    timing_audio_path: Optional[Path] = None,
    precomputed_cues: Optional[List[CaptionCue]] = None,
) -> None:

    if (
        not caption_text
        or not caption_text.strip()
    ):

        shutil.copy2(
            input_file,
            output_file
        )

        return

    if caption_duration_seconds <= 0:

        raise HTTPException(
            status_code=400,
            detail=(
                "Caption duration must be positive"
            )
        )

    caption_file = (
        output_file.parent /
        f"{output_file.stem}.ass"
    )

    try:

        if precomputed_cues is not None:
            write_caption_ass_cues(
                precomputed_cues,
                caption_style or "NORMAL",
                caption_file,
            )
        else:
            write_caption_ass(
                caption_text=caption_text,
                duration_seconds=caption_duration_seconds,
                caption_style=caption_style or "NORMAL",
                phrase_timing=phrase_timing,
                output_path=caption_file,
                timing_audio_path=timing_audio_path
            )

    except ValueError as exception:

        raise HTTPException(
            status_code=400,
            detail=str(exception)
        ) from exception

    escaped_caption_path = (
        escape_ffmpeg_filter_path(
            caption_file
        )
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(input_file),

            "-vf",
            (
                "ass="
                f"filename='{escaped_caption_path}'"
            ),

            *_creative_video_encode_args(),

            *_creative_audio_encode_args(),

            "-movflags",
            "+faststart",

            str(output_file)
        ],
        "ADD CAPTIONS"
    )


# ============================================================
# Local voiceover
# ============================================================

def generate_voiceover(
    text: str,
    output_path: Path,
    playback_rate: float = 1.0,
    narration_voice: Optional[str] = None,
) -> None:

    if not text or not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Voiceover text cannot be empty"
        )

    if playback_rate < 0.5 or playback_rate > 2.0:
        raise HTTPException(
            status_code=400,
            detail="Narration playback rate must be between 0.5 and 2.0"
        )

    raw_output_path = output_path
    if abs(playback_rate - 1.0) > 0.001:
        raw_output_path = output_path.with_name(
            f"{output_path.stem}-raw{output_path.suffix}"
        )

    try:
        if narration_voice and narration_voice.strip():
            engine_name = synthesize_speech(
                text,
                raw_output_path,
                voice=narration_voice.strip(),
            )
        else:
            engine_name = synthesize_speech(
                text,
                raw_output_path
            )
        print(
            f"[MEDIA] TTS ENGINE: {engine_name}",
            flush=True
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Local TTS failed: {error}"
        ) from error

    if not raw_output_path.exists():
        raise HTTPException(
            status_code=500,
            detail="Local TTS did not produce audio"
        )

    if abs(playback_rate - 1.0) <= 0.001:
        return

    try:
        run_command(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_output_path),
                "-filter:a",
                f"atempo={playback_rate:.4f}",
                "-vn",
                str(output_path),
            ],
            f"ADJUST NARRATION TEMPO {playback_rate:.2f}X",
        )
    finally:
        raw_output_path.unlink(missing_ok=True)

    if not output_path.exists():
        raise HTTPException(
            status_code=500,
            detail="Narration tempo adjustment did not produce audio"
        )


def narration_beat_caption_cues(
    scene: CreativeScene,
    work_dir: Path,
    caption_style: str,
) -> list[CaptionCue]:
    """Build captions from the exact beat audio used to assemble narration.

    Each beat is timed against its own trimmed TTS audio, then offset by the
    same explicit pauseAfterSeconds value used in the final voice track. This
    prevents caption drift when deterministic pauses are present.
    """
    if not scene.narrationBeats:
        return []

    cues: list[CaptionCue] = []
    cursor = 0.0

    for index, beat in enumerate(scene.narrationBeats, start=1):
        beat_path = (
            work_dir /
            f"voice-{scene.order}-beat-{index}.wav"
        )
        beat_duration = get_audio_duration(beat_path)

        local_cues = build_speech_aware_caption_cues(
            beat.text,
            beat_duration,
            caption_style or "NORMAL",
            beat_path,
        )
        local_cues = stabilize_caption_cues(
            local_cues,
            beat_duration,
            caption_style or "NORMAL",
        )

        for cue in local_cues:
            cues.append(
                CaptionCue(
                    text=cue.text,
                    start_seconds=cursor + cue.start_seconds,
                    end_seconds=cursor + cue.end_seconds,
                )
            )

        cursor += beat_duration + beat.pauseAfterSeconds

    return cues


def _write_scene_caption_track(
    scene: CreativeScene,
    work_dir: Path,
    output_path: Path,
    audio_duration: float,
    timing_audio_path: Path,
    render_profile: str = "STANDARD_1080",
) -> Optional[Path]:
    """Write narration captions using exact beat timing when available."""
    if scene.narrationBeats:
        cues = narration_beat_caption_cues(
            scene,
            work_dir,
            scene.captionStyle or "NORMAL",
        )
        if not cues:
            return None
        profile = _creative_render_profile_settings(render_profile)
        write_caption_ass_cues(
            cues,
            scene.captionStyle or "NORMAL",
            output_path,
            canvas_width=int(profile["width"]),
            canvas_height=int(profile["height"]),
        )
        return output_path

    return _write_caption_track(
        scene.captionText,
        scene.captionStyle or "NORMAL",
        audio_duration,
        True,
        output_path,
        timing_audio_path,
        render_profile,
    )


def generate_scene_voiceover(
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path,
    playback_rate: float = 1.0,
    narration_voice: Optional[str] = None,
) -> None:
    """Generate one narration scene, optionally from explicit timed beats."""
    if not scene.narrationBeats:
        generate_voiceover(
            scene.voiceoverText or "",
            output_path,
            playback_rate,
            narration_voice,
        )
        return

    beat_paths: list[Path] = []
    pauses: list[float] = []

    for index, beat in enumerate(scene.narrationBeats, start=1):
        raw_beat_path = (
            work_dir /
            f"voice-{scene.order}-beat-{index}-raw.wav"
        )
        trimmed_beat_path = (
            work_dir /
            f"voice-{scene.order}-beat-{index}.wav"
        )

        generate_voiceover(
            beat.text,
            raw_beat_path,
            playback_rate,
            narration_voice,
        )
        trim_audio_to_speech(
            raw_beat_path,
            trimmed_beat_path,
        )
        raw_beat_path.unlink(missing_ok=True)

        beat_paths.append(trimmed_beat_path)
        pauses.append(beat.pauseAfterSeconds)

    concatenate_audio_with_pauses(
        beat_paths,
        pauses,
        output_path,
    )


def _validate_original_audio_reaction_insert(
    scene: CreativeScene,
    insert: SourceVideoReactionInsert,
) -> float:
    if scene.type != "PLAY_SOURCE":
        raise HTTPException(
            status_code=400,
            detail="videoReactionInserts are only supported on PLAY_SOURCE",
        )
    if (
        scene.sourceStartTimeSeconds is None
        or scene.sourceEndTimeSeconds is None
    ):
        raise HTTPException(
            status_code=400,
            detail="Reaction insert requires a bounded source scene",
        )
    if insert.framing not in {"FIT_BLUR", "PORTRAIT_CENTER", "COVER_CROP"}:
        raise HTTPException(
            status_code=400,
            detail="Reaction insert supports FIT_BLUR, PORTRAIT_CENTER or COVER_CROP",
        )
    if insert.framing == "COVER_CROP":
        if insert.focusX is None:
            raise HTTPException(
                status_code=400,
                detail="Full-bleed square reaction requires an explicit verified focusX",
            )
        if insert.motion not in {"STATIC", "PUSH_IN", "PULL_OUT", "PAN_LEFT", "PAN_RIGHT"}:
            raise HTTPException(status_code=400, detail="Unsupported reaction crop motion")
        if insert.motion in {"PUSH_IN", "PULL_OUT"} and not (
            insert.zoomScale is not None and insert.zoomScale > 1.0
        ):
            raise HTTPException(
                status_code=400,
                detail="Reaction push/pull requires zoomScale > 1.0",
            )
        if insert.motion in {"PAN_LEFT", "PAN_RIGHT"}:
            if (
                insert.focusEndX is None
                or (insert.motion == "PAN_RIGHT" and insert.focusEndX <= insert.focusX)
                or (insert.motion == "PAN_LEFT" and insert.focusEndX >= insert.focusX)
                or abs(insert.focusEndX - insert.focusX) > 0.35
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Reaction pan requires directional focusEndX (travel <= 0.35)",
                )
        elif insert.focusEndX is not None:
            raise HTTPException(
                status_code=400, detail="Reaction focusEndX requires pan motion",
            )
    elif (
        insert.motion != "STATIC" or insert.focusX is not None
        or insert.focusEndX is not None or insert.zoomScale is not None
    ):
        raise HTTPException(
            status_code=400,
            detail="Legacy blurred reaction framing only supports STATIC without focal controls",
        )
    clip_start = scene.sourceStartTimeSeconds
    clip_end = scene.sourceEndTimeSeconds
    start = insert.destinationStartTimeSeconds
    end = insert.destinationEndTimeSeconds
    duration = end - start
    if (
        duration < 0.2 or duration > 6.0
        or start < clip_start
        or end > clip_end + 1e-6
    ):
        raise HTTPException(
            status_code=400,
            detail="Reaction insert must lie within the original source clip and last 0.2–6s",
        )
    if not (insert.visualSourceStartTimeSeconds >= 0):
        raise HTTPException(
            status_code=400,
            detail="Reaction insert visual source clock cannot be negative",
        )
    return duration


def _source_reaction_video_graph(
    base_video_graph: str,
    *,
    precise_start_offset: float,
    clip_duration: float,
    insert: SourceVideoReactionInsert,
    clip_start: float,
    picture_grade: str,
    render_profile: str,
) -> str:
    # Compose both moving images BEFORE final finishing/caption burn. Their
    # display interval clocks are based on the unchanged native audio scene.
    local_start = insert.destinationStartTimeSeconds - clip_start
    local_end = insert.destinationEndTimeSeconds - clip_start
    duration = local_end - local_start
    reaction_graph = _vertical_video_filter(
        insert.framing,
        motion=insert.motion,
        duration_seconds=duration,
        picture_grade=picture_grade,
        focus_x=insert.focusX,
        focus_end_x=insert.focusEndX,
        zoom_scale=insert.zoomScale,
        render_profile=render_profile,
    )
    label_overrides = {
        "[0:v]": "[1:v]",
        "[graded_source]": "[reaction-graded]",
        "[bg]": "[reaction-bg]",
        "[fg]": "[reaction-fg]",
        "[background]": "[reaction-background]",
        "[foreground]": "[reaction-foreground]",
        "[portrait]": "[reaction-portrait]",
        "[video]": "[reaction-video]",
    }
    for original_label, updated_label in label_overrides.items():
        reaction_graph = reaction_graph.replace(
            original_label, updated_label,
        )
    return (
        base_video_graph
        + f";[video]trim=start={precise_start_offset:.6f}:"
        + f"duration={clip_duration:.6f},"
        + "setpts=PTS-STARTPTS[original-video-clock];"
        + reaction_graph
        + f";[reaction-video]trim=duration={duration:.6f},"
        + f"setpts=PTS-STARTPTS+({local_start:.6f})/TB[reaction-timed];"
        + "[original-video-clock][reaction-timed]"
        + "overlay=shortest=0:repeatlast=0:eof_action=pass:"
        + f"enable='between(t,{local_start:.6f},{local_end:.6f})'"
        + "[reaction-composite]"
    )



def _source_v3_multiple_reaction_graph(
    base_video_graph: str,
    *,
    precise_start_offset: float,
    clip_duration: float,
    inserts: List[SourceVideoReactionInsert],
    clip_start: float,
    picture_grade: str,
    render_profile: str,
    output_frame_rate: str = "24000/1001",
) -> str:
    """Composite V3 reactions with paired motion without touching input 0 audio.

    Normalized parent movie continues behind the entering/exiting reaction.
    Both sides share an intentional small zoom pulse on dynamic bridges,
    and the reaction layer uses smooth directional travel, alpha and optional
    controlled edge blur. No extra frame or audio speed change is introduced.
    """
    graph = (
        base_video_graph
        + f";[video]trim=start={precise_start_offset:.6f}:"
        + f"duration={clip_duration:.6f},"
        + "setpts=PTS-STARTPTS[v3-main-clock]"
    )
    config_and_time = []
    for item in inserts:
        tr = item.transition or V3ReactionTransition()
        st = item.destinationStartTimeSeconds - clip_start
        en = item.destinationEndTimeSeconds - clip_start
        validate_v3_reaction_timing(tr, en - st, output_frame_rate)
        config_and_time.append((st, en, tr))
    graph += ";" + parent_camera_finish(
        "[v3-main-clock]", "[v3-main-animated]",
        inserts=config_and_time,
        frame_rate=output_frame_rate,
    )
    previous = "[v3-main-animated]"
    labels = (
        "[graded_source]", "[bg]", "[fg]", "[background]",
        "[foreground]", "[portrait]", "[square]", "[video]",
    )
    for index, insert in enumerate(inserts):
        start, end, tr = config_and_time[index]
        duration = end - start
        segment = _vertical_video_filter(
            insert.framing,
            motion=insert.motion,
            duration_seconds=duration,
            picture_grade=picture_grade,
            focus_x=insert.focusX,
            focus_end_x=insert.focusEndX,
            zoom_scale=insert.zoomScale,
            render_profile=render_profile,
        )
        segment = segment.replace("[0:v]", f"[{index + 1}:v]")
        for label in labels:
            segment = segment.replace(
                label, f"[v3react{index}-{label[1:-1]}]"
            )
        graph += ";" + segment
        source_label = f"[v3react{index}-video]"
        local_label = f"[v3react{index}-local]"
        graph += (
            f";{source_label}trim=duration={duration:.6f},"
            f"setpts=PTS-STARTPTS{local_label}"
        )
        filter_fragment, motion_x = reaction_layer_filter(
            input_label=local_label,
            output_label=f"[v3react{index}-timed]",
            transition=tr, duration=duration, start=start,
            frame_rate=output_frame_rate, idx=index,
        )
        graph += ";" + filter_fragment
        output = (
            "[reaction-composite]"
            if index == len(inserts) - 1
            else f"[v3-composite-{index}]"
        )
        graph += (
            f";{previous}[v3react{index}-timed]"
            + f"overlay=x='{motion_x}':y=0:format=auto:"
            + "shortest=0:repeatlast=0:eof_action=pass:eval=frame:"
            + f"enable='between(t,{start:.6f},{end:.6f})'{output}"
        )
        previous = output
    return graph


# ============================================================
# PLAY_SOURCE
#
# Moving source video + original audio.
# No generated voiceover.
# ============================================================

def render_play_source_scene(
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path,
    video_framing_policy: str = "FIT_BLUR",
    output_frame_rate: str = "30",
    source_dialogue_cues: Optional[List[TranscriptCue]] = None,
    aligned_source_dialogue_words: Optional[List[SourceDialogueWord]] = None,
    video_shot_edits: Optional[List[VideoShotEdit]] = None,
    picture_grade: str = "NONE",
    render_profile: str = "STANDARD_1080",
    video_reaction_inserts: Optional[List[SourceVideoReactionInsert]] = None,
    source_dialogue_caption_preset: str = "DEFAULT",
) -> None:

    if (
        scene.sourceStartTimeSeconds is None
        or scene.sourceEndTimeSeconds is None
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "PLAY_SOURCE scene requires "
                "sourceStartTimeSeconds and "
                "sourceEndTimeSeconds"
            )
        )

    if scene.voiceoverText:
        raise HTTPException(
            status_code=400,
            detail="PLAY_SOURCE cannot contain voiceoverText"
        )

    if scene.captionText:
        raise HTTPException(
            status_code=400,
            detail="PLAY_SOURCE cannot contain captionText"
        )

    duration = scene.sourceEndTimeSeconds - scene.sourceStartTimeSeconds
    if duration <= 0:
        raise HTTPException(
            status_code=400,
            detail="PLAY_SOURCE requires a positive source window"
        )

    # Decode at most three extra seconds from the original indexed source;
    # precisely trim this short lead-in *inside* the audio/video filtergraphs.
    # Applying an additional output-side -ss after a trim filter would trim
    # twice and can truncate speech and source captions.
    input_seek_seconds = max(0.0, scene.sourceStartTimeSeconds - 3.0)
    precise_start_offset = scene.sourceStartTimeSeconds - input_seek_seconds

    if aligned_source_dialogue_words is not None:
        scene_dialogue_cues = aligned_source_dialogue_cues_for_scene(
            aligned_source_dialogue_words,
            scene.sourceStartTimeSeconds,
            scene.sourceEndTimeSeconds
        )
        preserve_aligned_timing = True
    else:
        scene_dialogue_cues = source_dialogue_cues_for_scene(
            source_dialogue_cues or [],
            scene.sourceStartTimeSeconds,
            scene.sourceEndTimeSeconds
        )
        preserve_aligned_timing = False

    caption_file: Optional[Path] = None
    if source_dialogue_caption_preset == "AMV_V3_CAMERA_ONLY":
        # No ASS text or subtitles; native source dub remains unchanged.
        pass
    elif source_dialogue_caption_preset == "AMV_V3_KINETIC_EMPHASIS":
        # Bypass V2 phrase grouping. Real WhisperX/GPT-verified word boundaries
        # own each entry, while stable three-word phrase geometry prevents the
        # resizing/jumping legacy cumulative-karaoke effect.
        if aligned_source_dialogue_words is None:
            raise HTTPException(
                status_code=400,
                detail="AMV V3 kinetic captions require source-verified word clocks",
            )
        from .amv_v3_kinetic import V3Word, write_v3_word_track
        v3_words = []
        for source_word in sorted(
            aligned_source_dialogue_words,
            key=lambda w: (w.startTimeSeconds, w.endTimeSeconds),
        ):
            if (
                source_word.endTimeSeconds <= scene.sourceStartTimeSeconds
                or source_word.startTimeSeconds >= scene.sourceEndTimeSeconds
            ):
                continue
            if not source_word.verified:
                raise HTTPException(
                    status_code=400,
                    detail="AMV V3 cannot animate unverified original actor words",
                )
            if (
                source_word.startTimeSeconds < scene.sourceStartTimeSeconds - 0.02
                or source_word.endTimeSeconds > scene.sourceEndTimeSeconds + 0.02
            ):
                raise HTTPException(
                    status_code=400,
                    detail="AMV V3 shot boundary cuts into an audible actor word",
                )
            v3_words.append(V3Word(
                text=source_word.text,
                start=max(0.0, source_word.startTimeSeconds - scene.sourceStartTimeSeconds),
                end=min(duration, source_word.endTimeSeconds - scene.sourceStartTimeSeconds),
                verified=True,
            ))
        if v3_words:
            candidate_caption_file = work_dir / f"play-{scene.order}-v3-kinetic.ass"
            try:
                write_v3_word_track(
                    v3_words, candidate_caption_file,
                    anchor=scene.v3CaptionAnchor,
                    canvas_width=1080, canvas_height=1080,
                )
            except ValueError as error:
                raise HTTPException(status_code=400, detail=str(error)) from error
            caption_file = candidate_caption_file
    elif scene_dialogue_cues:
        candidate_caption_file = work_dir / f"play-{scene.order}-dialogue.ass"
        profile = _creative_render_profile_settings(render_profile)
        written_cues = write_source_dialogue_ass(
            scene_dialogue_cues,
            candidate_caption_file,
            preserve_timing=preserve_aligned_timing,
            canvas_width=int(profile["width"]),
            canvas_height=int(profile["height"]),
            style_preset=source_dialogue_caption_preset,
        )
        if written_cues:
            caption_file = candidate_caption_file

    scene_edits = _scene_shot_edits(video_shot_edits, scene.order)
    if scene.v3CameraKeyframes and scene_edits:
        raise HTTPException(
            status_code=400,
            detail="V3 camera keyframes cannot stack with shot crop edits",
        )

    def v3_animated_source_video() -> str:
        profile = _creative_render_profile_settings(render_profile)
        prefix, source_label = _picture_grade_source_prefix(picture_grade)
        return v3_camera_video_filter(
            beats=scene.v3CameraKeyframes,
            duration_seconds=duration,
            preroll_seconds=precise_start_offset,
            grade_prefix=prefix,
            source_label=source_label,
            width=int(profile["width"]),
            height=int(profile["height"]),
        )

    scene_inserts = [
        item for item in (video_reaction_inserts or [])
        if item.sceneOrder == scene.order
    ]
    # V3 may express up to three reviewed visual-only reactions inside an
    # otherwise continuous original actor speech scene. V2 retains 1-insert
    # behavior through its existing validation and filter graph.
    if len(scene_inserts) > 3 or (
        len(scene_inserts) > 1
        and source_dialogue_caption_preset not in {
            "AMV_V3_KINETIC_EMPHASIS", "AMV_V3_CAMERA_ONLY"
        }
    ):
        raise HTTPException(
            status_code=400,
            detail="Only AMV V3 permits two or three verified visual inserts per scene",
        )
    scene_inserts.sort(key=lambda item: item.destinationStartTimeSeconds)
    for index, item in enumerate(scene_inserts):
        if item.transition is not None and (
            source_dialogue_caption_preset not in {
                "AMV_V3_KINETIC_EMPHASIS", "AMV_V3_CAMERA_ONLY"
            }
        ):
            raise HTTPException(
                status_code=400,
                detail="Animated reaction transitions are AMV V3-only",
            )
        _validate_original_audio_reaction_insert(scene, item)
        if item.transition is not None:
            try:
                validate_v3_reaction_timing(
                    item.transition,
                    item.destinationEndTimeSeconds - item.destinationStartTimeSeconds,
                    output_frame_rate,
                )
            except ValueError as error:
                raise HTTPException(status_code=400, detail=str(error)) from error
        if len(scene_inserts) > 1 and (
            item.destinationEndTimeSeconds - item.destinationStartTimeSeconds < 0.42
            or (
                index > 0 and
                item.destinationStartTimeSeconds <
                scene_inserts[index - 1].destinationEndTimeSeconds + 0.09
            )
        ):
            raise HTTPException(
                status_code=400,
                detail="V3 montage inserts must be >=0.42s, nonoverlapping and 90ms apart",
            )
    reaction = scene_inserts[0] if scene_inserts else None
    if reaction is not None:
        insert_duration = _validate_original_audio_reaction_insert(
            scene, reaction,
        )
        if scene.v3CameraKeyframes:
            uncaptioned = v3_animated_source_video()
        elif scene_edits:
            uncaptioned = _vertical_video_filter_with_shot_edits(
                scene.sourceStartTimeSeconds,
                duration,
                scene_edits,
                picture_grade=picture_grade,
                render_profile=render_profile,
                pretrim_offset_seconds=precise_start_offset,
            )
        else:
            uncaptioned = _vertical_video_filter(
                resolve_video_framing(scene, video_framing_policy),
                motion=(
                    scene.visual.motion
                    if scene.visual is not None and scene.visual.type == "VIDEO"
                    else "STATIC"
                ),
                duration_seconds=duration,
                picture_grade=picture_grade,
                render_profile=render_profile,
                # Source preroll is visible to the video filter before trim.
                motion_start_offset_seconds=precise_start_offset,
                focus_x=(scene.visual.focusX if scene.visual else None),
                focus_y=(scene.visual.focusY if scene.visual else None),
                focus_end_x=(scene.visual.focusEndX if scene.visual else None),
                zoom_scale=(scene.visual.zoomScale if scene.visual else None),
            )
        if len(scene_inserts) > 1 or (
            reaction.transition is not None
            and reaction.transition.style != "HARD"
        ):
            filter_graph = _source_v3_multiple_reaction_graph(
                uncaptioned,
                precise_start_offset=precise_start_offset,
                clip_duration=duration,
                inserts=scene_inserts,
                clip_start=scene.sourceStartTimeSeconds,
                picture_grade=picture_grade,
                render_profile=render_profile,
                output_frame_rate=output_frame_rate,
            )
        else:
            filter_graph = _source_reaction_video_graph(
                uncaptioned,
                precise_start_offset=precise_start_offset,
                clip_duration=duration,
                insert=reaction,
                clip_start=scene.sourceStartTimeSeconds,
                picture_grade=picture_grade,
                render_profile=render_profile,
            )
        filter_graph, video_map = _apply_creative_finish_and_caption(
            filter_graph,
            "[reaction-composite]",
            caption_file,
            render_profile,
        )
    elif scene_edits:
        filter_graph = _vertical_video_filter_with_shot_edits(
            scene.sourceStartTimeSeconds,
            duration,
            scene_edits,
            picture_grade=picture_grade,
            render_profile=render_profile,
            pretrim_offset_seconds=precise_start_offset,
        )
        filter_graph, video_map = _apply_creative_finish_and_caption(
            filter_graph,
            "[video]",
            caption_file,
            render_profile,
            source_clip_duration_seconds=duration,
            source_clip_start_offset_seconds=precise_start_offset,
        )
    else:
        filter_graph, video_map = _video_filter_with_optional_ass(
            resolve_video_framing(scene, video_framing_policy),
            caption_file,
            motion=(
                scene.visual.motion
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else "STATIC"
            ),
            duration_seconds=duration,
            picture_grade=picture_grade,
            focus_x=(
                scene.visual.focusX
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            focus_y=(
                scene.visual.focusY
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            zoom_scale=(
                scene.visual.zoomScale
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            focus_end_x=(
                scene.visual.focusEndX
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            render_profile=render_profile,
            source_clip_duration_seconds=duration,
            source_clip_start_offset_seconds=precise_start_offset,
        )

    # Video/audio trim filters own the subclip boundaries; do NOT apply a
    # second output -ss after those filters.
    input_command = [
        "ffmpeg", "-y",
        "-ss", f"{input_seek_seconds:.6f}",
        "-i", str(source_file),
    ]
    if reaction is not None:
        # Each independent clip is VIDEO-only in the final mix; actor
        # dialogue and sound effects always come from source input 0.
        for visual_insert in scene_inserts:
            input_command.extend([
                "-ss", f"{visual_insert.visualSourceStartTimeSeconds:.6f}",
                "-t", f"{visual_insert.destinationEndTimeSeconds - visual_insert.destinationStartTimeSeconds:.6f}",
                "-i", str(source_file),
            ])
    input_command.extend([
        "-t", f"{duration:.6f}",
        "-filter_complex", filter_graph,
        "-map", video_map,
        "-map", "0:a:0?",
        "-af", (
            f"atrim=start={precise_start_offset:.6f}:duration={duration:.6f},"
            "asetpts=PTS-STARTPTS"
        ),
        "-r", output_frame_rate,
        *_creative_video_encode_args(render_profile),
        *_creative_audio_encode_args(),
        "-movflags", "+faststart",
        str(output_path),
    ])
    run_command(
        input_command,
        (
            "CREATE ORIGINAL DUB SCENE WITH VISUAL REACTION INSERT"
            if reaction is not None
            else "CREATE PLAY_SOURCE SCENE WITH DIALOGUE CAPTIONS"
            if caption_file is not None
            else "CREATE PLAY_SOURCE SCENE"
        ),
    )


# ============================================================
# Frozen visual composition
#
# Used by both FREEZE_FRAME and video-backed NARRATION.
# ============================================================

def create_frozen_visual(
    source_file: Path,
    timestamp: float,
    duration: float,
    output_path: Path,
    work_dir: Path,
    prefix: str,
    framing: str = "FIT_BLUR",
    output_frame_rate: str = "30"
) -> None:

    image_path = (
        work_dir /
        f"{prefix}-frame.jpg"
    )

    create_freeze_frame(
        source_file,
        image_path,
        timestamp
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-loop",
            "1",

            "-i",
            str(image_path),

            "-f",
            "lavfi",

            "-i",
            "anullsrc="
            "channel_layout=stereo:"
            "sample_rate=48000",

            "-t",
            str(duration),

            "-filter_complex",
            _vertical_video_filter(framing),

            "-map",
            "[video]",

            "-map",
            "1:a:0",

            "-r",
            output_frame_rate,

            *_creative_video_encode_args(),

            *_creative_audio_encode_args(),

            "-shortest",

            str(output_path)
        ],
        f"CREATE FROZEN VISUAL {prefix}"
    )


# ============================================================
# FREEZE_FRAME
# ============================================================

def render_freeze_scene(
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path,
    video_framing_policy: str = "FIT_BLUR",
    output_frame_rate: str = "30"
) -> None:

    if scene.freezeTimeSeconds is None:

        raise HTTPException(
            status_code=400,
            detail=(
                "FREEZE_FRAME scene requires "
                "freezeTimeSeconds"
            )
        )

    duration = (
        scene.durationSeconds
        if scene.durationSeconds is not None
        else 3.0
    )

    if duration <= 0:

        raise HTTPException(
            status_code=400,
            detail="Freeze duration must be positive"
        )

    frozen_video = (
        work_dir /
        f"freeze-{scene.order}.mp4"
    )

    create_frozen_visual(
        source_file,
        scene.freezeTimeSeconds,
        duration,
        frozen_video,
        work_dir,
        f"freeze-{scene.order}",
        resolve_video_framing(
            scene,
            video_framing_policy
        ),
        output_frame_rate
    )

    captioned_video = (
        work_dir /
        f"freeze-{scene.order}-captioned.mp4"
    )

    add_caption(
        frozen_video,
        captioned_video,
        scene.captionText,
        scene.captionStyle or "NORMAL",
        duration,
        False
    )

    shutil.copy2(
        captioned_video,
        output_path
    )


# ============================================================
# NARRATION
#
# Video-backed narration:
#     relevant source frame
#     + blurred background
#     + TTS
#     + matching caption
#
# No moving source footage underneath narration.
# ============================================================

def render_narration_scene(
    source_file: Optional[Path],
    scene: CreativeScene,
    output_path: Path,
    background_timestamp: float,
    work_dir: Path,
    image_framing_policy: str = "FIT_BLUR",
    video_framing_policy: str = "FIT_BLUR",
    output_frame_rate: str = "30",
    narration_playback_rate: float = 1.0,
    narration_voice: Optional[str] = None,
) -> None:

    if not scene.voiceoverText:

        raise HTTPException(
            status_code=400,
            detail=(
                "NARRATION scene requires "
                "voiceoverText"
            )
        )

    if not scene.captionText:

        raise HTTPException(
            status_code=400,
            detail=(
                "NARRATION scene requires "
                "captionText"
            )
        )

    voice_path = (
        work_dir /
        f"voice-{scene.order}.wav"
    )

    generate_scene_voiceover(
        scene,
        voice_path,
        work_dir,
        narration_playback_rate,
        narration_voice,
    )

    audio_duration = get_audio_duration(
        voice_path
    )

    # A narration scene ends when its speech ends. Padding it to an AI
    # estimate leaves a silent, captionless hold after the last phrase.
    duration = audio_duration

    narration_visual = (
        work_dir /
        f"narration-{scene.order}-visual.mp4"
    )

    if scene.visual is not None and scene.visual.type == "IMAGE":

        image_file = resolve_image_visual(
            scene.visual,
            work_dir,
            scene.order
        )

        create_image_visual(
            image_file,
            scene.visual,
            duration,
            narration_visual,
            scene.order,
            image_framing_policy
        )

    else:

        if source_file is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"NARRATION scene {scene.order} requires either "
                    "an IMAGE visual or a source video"
                )
            )

        create_frozen_visual(
            source_file,
            background_timestamp,
            duration,
            narration_visual,
            work_dir,
            f"narration-{scene.order}",
            resolve_video_framing(
                scene,
                video_framing_policy
            ),
            output_frame_rate
        )

    captioned_visual = (
        work_dir /
        f"narration-{scene.order}-captioned.mp4"
    )

    narration_caption_cues = (
        narration_beat_caption_cues(
            scene,
            work_dir,
            scene.captionStyle or "NORMAL",
        )
        if scene.narrationBeats
        else None
    )

    add_caption(
        narration_visual,
        captioned_visual,
        scene.captionText,
        scene.captionStyle or "NORMAL",
        audio_duration,
        True,
        voice_path,
        narration_caption_cues,
    )

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(captioned_visual),

            "-i",
            str(voice_path),

            "-map",
            "0:v:0",
            "-map",
            "1:a:0",

            "-t",
            str(duration),

            *_creative_video_encode_args(),

            *_creative_audio_encode_args(),

            "-movflags",
            "+faststart",

            str(output_path)
        ],
        "CREATE NARRATION SCENE"
    )


# ============================================================
# NARRATION_OVER_SOURCE
#
# Moving source video at 1.0x with source audio muted. Only the
# generated narration is tempo-adjusted; captions use that final audio.
# ============================================================


def render_narration_video_montage(
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    voice_path: Path,
    caption_file: Path,
    audio_duration: float,
    picture_grade: str,
    render_profile: str,
    output_frame_rate: str,
) -> None:
    """Multiple original-speed, silent VIDEO subclips under one uncut TTS/caption track.

    Inputs use bounded fast seeks rather than decoding the whole source episode.
    The only audio mapped is the measured generated narration. The independent
    PLAY_SOURCE branch remains solely responsible for original dub and its cues.
    """
    validate_narration_video_beats(scene)
    beats = scene.narrationVideoBeats or []
    total_duration = sum(
        beat.sourceEndTimeSeconds - beat.sourceStartTimeSeconds
        for beat in beats
    )
    if not 0 < audio_duration or abs(total_duration - audio_duration) > 0.35:
        raise HTTPException(
            status_code=400,
            detail=(
                "Narration visual beats must total within 0.35s of measured TTS "
                f"audio ({total_duration:.3f}s beats vs {audio_duration:.3f}s voice); "
                "revise visual subclip durations, not source dub timing"
            ),
        )

    cmd = ["ffmpeg", "-y"]
    graph_parts = []
    for index, beat in enumerate(beats):
        duration = beat.sourceEndTimeSeconds - beat.sourceStartTimeSeconds
        cmd.extend([
            "-ss", f"{beat.sourceStartTimeSeconds:.6f}",
            "-t", f"{duration:.6f}",
            "-i", str(source_file),
        ])
        graph = _vertical_video_filter(
            "COVER_CROP",
            motion=beat.motion,
            duration_seconds=duration,
            picture_grade=picture_grade,
            focus_x=beat.focusX,
            focus_y=beat.focusY,
            zoom_scale=beat.zoomScale,
            focus_end_x=beat.focusEndX,
            render_profile=render_profile,
        )
        # COVER_CROP has only these graph labels; scope them per FFmpeg input.
        graph = (
            graph.replace("[0:v]", f"[{index}:v]")
            .replace("[graded_source]", f"[graded-source-{index}]")
            .replace("[video]", f"[shot-{index}]")
        )
        graph_parts.append(graph)
        graph_parts.append(
            f"[shot-{index}]fps={output_frame_rate},"
            f"trim=duration={duration:.6f},"
            f"setpts=PTS-STARTPTS[beat-{index}]"
        )

    concat_inputs = "".join(f"[beat-{index}]" for index in range(len(beats)))
    graph_parts.append(
        f"{concat_inputs}concat=n={len(beats)}:v=1:a=0[montage-raw]"
    )
    # A small TTS-shortfall may hold the last already-authorized source frame.
    # Never silently rewind/replay frames, increase source playback speed, or
    # pull extra episode footage beyond the approved exact source beats.
    pad = max(0.0, audio_duration - total_duration) + 0.1
    graph_parts.append(
        f"[montage-raw]tpad=stop_mode=clone:stop_duration={pad:.6f},"
        f"trim=duration={audio_duration:.6f},"
        "setpts=PTS-STARTPTS[montage]"
    )
    graph, video_map = _apply_creative_finish_and_caption(
        ";".join(graph_parts),
        "[montage]",
        caption_file,
        render_profile,
    )
    cmd.extend([
        "-i", str(voice_path),
        "-t", f"{audio_duration:.6f}",
        "-filter_complex", graph,
        "-map", video_map,
        "-map", f"{len(beats)}:a:0",
        "-r", output_frame_rate,
        *_creative_video_encode_args(render_profile),
        *_creative_audio_encode_args(),
        "-movflags", "+faststart",
        str(output_path),
    ])
    run_command(cmd, "CREATE NARRATION SOURCE SHOT MONTAGE")


def render_narration_over_source_scene(
    source_file: Path,
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path,
    video_framing_policy: str = "FIT_BLUR",
    output_frame_rate: str = "30",
    narration_playback_rate: float = 1.0,
    narration_voice: Optional[str] = None,
    video_shot_edits: Optional[List[VideoShotEdit]] = None,
    picture_grade: str = "NONE",
    render_profile: str = "STANDARD_1080",
) -> None:
    if not scene.voiceoverText or not scene.captionText:
        raise HTTPException(
            status_code=400,
            detail="NARRATION_OVER_SOURCE requires voiceoverText and captionText"
        )
    if (
        scene.sourceStartTimeSeconds is None
        or scene.sourceEndTimeSeconds is None
    ):
        raise HTTPException(
            status_code=400,
            detail="NARRATION_OVER_SOURCE requires source start and end timestamps"
        )

    voice_path = work_dir / f"voice-{scene.order}.wav"
    generate_scene_voiceover(
        scene,
        voice_path,
        work_dir,
        narration_playback_rate,
        narration_voice,
    )
    audio_duration = get_audio_duration(voice_path)

    available_visual_duration = (
        scene.sourceEndTimeSeconds - scene.sourceStartTimeSeconds
    )
    if available_visual_duration <= 0:
        raise HTTPException(
            status_code=400,
            detail="NARRATION_OVER_SOURCE requires a positive source window"
        )
    extend_with_last_frame = audio_duration > available_visual_duration + 0.05
    if extend_with_last_frame:
        # Actual TTS duration is authoritative and can be longer than Java's
        # planning estimate because of punctuation, pauses, or voice cadence.
        # Never loop/rewind anime and never read beyond the selected source
        # window. Play the selected footage once, then hold its final frame for
        # the remaining narration duration.
        print(
            "[MEDIA] NARRATION_OVER_SOURCE visual window shorter than TTS; "
            f"scene={scene.order}, audioSeconds={audio_duration:.2f}, "
            f"movingSeconds={available_visual_duration:.2f}, "
            "fallback=MOVE_THEN_HOLD_LAST_FRAME",
            flush=True,
        )

    caption_file = _write_scene_caption_track(
        scene,
        work_dir,
        work_dir / f"narration-source-{scene.order}.ass",
        audio_duration,
        voice_path,
        render_profile,
    )
    if scene.narrationVideoBeats:
        render_narration_video_montage(
            source_file, scene, output_path, voice_path, caption_file,
            audio_duration, picture_grade, render_profile, output_frame_rate,
        )
        return

    framing = resolve_video_framing(scene, video_framing_policy)
    motion = (
        scene.visual.motion
        if scene.visual is not None and scene.visual.type == "VIDEO"
        else "STATIC"
    )
    scene_edits = _scene_shot_edits(video_shot_edits, scene.order)

    if extend_with_last_frame:
        # Limit the source input to the selected window so tpad starts exactly
        # at its boundary. The last rendered frame is cloned until narration
        # ends; no later anime footage is consumed.
        if scene_edits:
            base_filter = _vertical_video_filter_with_shot_edits(
                scene.sourceStartTimeSeconds,
                available_visual_duration,
                scene_edits,
                picture_grade=picture_grade,
                render_profile=render_profile,
            )
        else:
            base_filter = _vertical_video_filter(
                framing,
                motion=motion,
                duration_seconds=available_visual_duration,
                picture_grade=picture_grade,
                focus_x=(
                    scene.visual.focusX
                    if scene.visual is not None and scene.visual.type == "VIDEO"
                    else None
                ),
                focus_y=(
                    scene.visual.focusY
                    if scene.visual is not None and scene.visual.type == "VIDEO"
                    else None
                ),
                zoom_scale=(
                    scene.visual.zoomScale
                    if scene.visual is not None and scene.visual.type == "VIDEO"
                    else None
                ),
                focus_end_x=(
                    scene.visual.focusEndX
                    if scene.visual is not None and scene.visual.type == "VIDEO"
                    else None
                ),
                render_profile=render_profile,
            )
        hold_seconds = max(0.0, audio_duration - available_visual_duration)
        filter_graph = (
            base_filter
            + ";[video]tpad=stop_mode=clone:stop_duration="
            + f"{hold_seconds:.6f}[held]"
        )
        filter_graph, video_map = _apply_creative_finish_and_caption(
            filter_graph,
            "[held]",
            caption_file,
            render_profile,
        )
    elif scene.v3CameraKeyframes:
        filter_graph = v3_animated_source_video()
        filter_graph, video_map = _apply_creative_finish_and_caption(
            filter_graph, "[video]", caption_file, render_profile,
            source_clip_duration_seconds=duration,
            source_clip_start_offset_seconds=precise_start_offset,
        )
    elif scene_edits:
        filter_graph = _vertical_video_filter_with_shot_edits(
            scene.sourceStartTimeSeconds,
            audio_duration,
            scene_edits,
            picture_grade=picture_grade,
            render_profile=render_profile,
        )
        filter_graph, video_map = _apply_creative_finish_and_caption(
            filter_graph,
            "[video]",
            caption_file,
            render_profile,
        )
    else:
        filter_graph, video_map = _video_filter_with_optional_ass(
            framing,
            caption_file,
            motion=motion,
            duration_seconds=audio_duration,
            picture_grade=picture_grade,
            focus_x=(
                scene.visual.focusX
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            focus_y=(
                scene.visual.focusY
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            zoom_scale=(
                scene.visual.zoomScale
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            focus_end_x=(
                scene.visual.focusEndX
                if scene.visual is not None and scene.visual.type == "VIDEO"
                else None
            ),
            render_profile=render_profile,
        )

    # Render the source crop, generated narration and burned-in caption in a
    # single video encode. The anime source audio is intentionally not mapped.
    command = [
        "ffmpeg", "-y",
        "-ss", str(scene.sourceStartTimeSeconds),
    ]

    if extend_with_last_frame:
        command.extend([
            "-t", str(available_visual_duration),
        ])

    command.extend([
        "-i", str(source_file),
        "-i", str(voice_path),
        "-t", str(audio_duration),
        "-filter_complex", filter_graph,
        "-map", video_map,
        "-map", "1:a:0",
        "-r", output_frame_rate,
        *_creative_video_encode_args(render_profile),
        *_creative_audio_encode_args(),
        "-movflags", "+faststart",
        str(output_path),
    ])

    run_command(
        command,
        "CREATE NARRATION OVER SOURCE SCENE",
    )


# ============================================================
# END
# ============================================================

def render_end_scene(
    scene: CreativeScene,
    output_path: Path,
    work_dir: Path,
    image_framing_policy: str = "FIT_BLUR",
    source_file: Optional[Path] = None,
    background_timestamp: float = 0.0,
    video_framing_policy: str = "FIT_BLUR",
    output_frame_rate: str = "30",
    narration_playback_rate: float = 1.0,
    narration_voice: Optional[str] = None,
) -> None:

    if scene.voiceoverText:

        if not scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "END with voiceover requires "
                    "captionText"
                )
            )

    requested_duration = (
        scene.durationSeconds
        if scene.durationSeconds is not None
        else 5.0
    )

    voice_path = None
    voiceover_duration = None
    duration = requested_duration

    if scene.voiceoverText:

        voice_path = (
            work_dir /
            f"end-{scene.order}.wav"
        )

        generate_scene_voiceover(
            scene,
            voice_path,
            work_dir,
            narration_playback_rate,
            narration_voice,
        )

        voiceover_duration = get_audio_duration(
            voice_path
        )

        # Keep the ending question, its caption, and its visual on the same
        # timeline; do not leave an uncaptained silent tail.
        duration = voiceover_duration

    background = (
        work_dir /
        f"end-{scene.order}-background.mp4"
    )

    if scene.visual is not None and scene.visual.type == "IMAGE":

        image_file = resolve_image_visual(
            scene.visual,
            work_dir,
            scene.order
        )

        create_image_visual(
            image_file,
            scene.visual,
            duration,
            background,
            scene.order,
            image_framing_policy
        )

    elif source_file is not None:

        create_frozen_visual(
            source_file,
            background_timestamp,
            duration,
            background,
            work_dir,
            f"end-{scene.order}",
            resolve_video_framing(
                scene,
                video_framing_policy
            ),
            output_frame_rate
        )

    else:

        run_command(
            [
                "ffmpeg",
                "-y",

                "-f",
                "lavfi",

                "-i",
                (
                    "color="
                    "c=black:"
                    "s=1080x1920:"
                    "r=" + output_frame_rate
                ),

                "-f",
                "lavfi",

                "-i",
                "anullsrc="
                "channel_layout=stereo:"
                "sample_rate=48000",

                "-t",
                str(duration),

                "-map",
                "0:v:0",
                "-map",
                "1:a:0",

                *_creative_video_encode_args(),

                *_creative_audio_encode_args(),

                "-shortest",

                str(background)
            ],
            "CREATE END BACKGROUND"
        )

    captioned_background = (
        work_dir /
        f"end-{scene.order}-captioned.mp4"
    )

    end_caption_cues = (
        narration_beat_caption_cues(
            scene,
            work_dir,
            scene.captionStyle or "QUESTION",
        )
        if scene.narrationBeats
        else None
    )

    add_caption(
        background,
        captioned_background,
        scene.captionText,
        scene.captionStyle or "QUESTION",
        (
            voiceover_duration
            if voiceover_duration is not None
            else duration
        ),
        voiceover_duration is not None,
        voice_path,
        end_caption_cues,
    )

    if voice_path is None:

        shutil.copy2(
            captioned_background,
            output_path
        )

        return

    run_command(
        [
            "ffmpeg",
            "-y",

            "-i",
            str(captioned_background),

            "-i",
            str(voice_path),

            "-map",
            "0:v:0",
            "-map",
            "1:a:0",

            "-t",
            str(duration),

            *_creative_video_encode_args(),

            *_creative_audio_encode_args(),

            "-movflags",
            "+faststart",

            str(output_path)
        ],
        "CREATE END SCENE"
    )


# ============================================================
# Creative scene validation
# ============================================================


def validate_narration_video_beats(scene: CreativeScene) -> None:
    """Keep montage source/timing/audio ownership safe before expensive TTS."""
    beats = scene.narrationVideoBeats
    if not beats:
        return
    if (
        scene.type != "NARRATION_OVER_SOURCE"
        or scene.visual is None
        or scene.visual.type != "VIDEO"
        or scene.visual.framing != "COVER_CROP"
        or (scene.visual.motion or "STATIC") != "STATIC"
        or scene.sourceStartTimeSeconds is None
        or scene.sourceEndTimeSeconds is None
    ):
        raise HTTPException(
            status_code=400,
            detail="Narration visual montage requires a STATIC VIDEO COVER_CROP NARRATION_OVER_SOURCE scene",
        )
    if not 2 <= len(beats) <= 8:
        raise HTTPException(status_code=400, detail="Montage requires 2 to 8 visual beats")
    total = 0.0
    previous_end = scene.sourceStartTimeSeconds
    for beat in beats:
        length = beat.sourceEndTimeSeconds - beat.sourceStartTimeSeconds
        if not 0.25 <= length <= 12.0:
            raise HTTPException(
                status_code=400,
                detail="Montage beat must be 0.25 to 12.0 seconds of natural-speed source",
            )
        if (
            beat.sourceStartTimeSeconds < scene.sourceStartTimeSeconds - 0.001
            or beat.sourceEndTimeSeconds > scene.sourceEndTimeSeconds + 0.001
            or beat.sourceStartTimeSeconds < previous_end - 0.001
        ):
            raise HTTPException(
                status_code=400,
                detail="Montage beats must be source-chronological within the selected source window",
            )
        if beat.motion not in {"STATIC", "PUSH_IN", "PULL_OUT", "PAN_LEFT", "PAN_RIGHT"}:
            raise HTTPException(status_code=400, detail="Unsupported montage VIDEO motion")
        if beat.motion in {"PUSH_IN", "PULL_OUT"} and not (
            beat.zoomScale is not None and beat.zoomScale > 1.0
        ):
            raise HTTPException(
                status_code=400, detail="Montage push/pull requires zoomScale > 1.0",
            )
        if beat.motion in {"PAN_LEFT", "PAN_RIGHT"}:
            begin, end = beat.focusX, beat.focusEndX
            if (
                begin is None or end is None
                or (beat.motion == "PAN_RIGHT" and end <= begin)
                or (beat.motion == "PAN_LEFT" and end >= begin)
                or abs(end - begin) > 0.35
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Montage pan needs directional focusX/focusEndX, travel <= 0.35",
                )
        elif beat.focusEndX is not None:
            raise HTTPException(
                status_code=400,
                detail="Montage focusEndX only applies to pan motion",
            )
        total += length
        previous_end = beat.sourceEndTimeSeconds
    if total > 40:
        raise HTTPException(status_code=400, detail="Montage visual budget exceeds 40 seconds")


def validate_creative_scene(
    scene: CreativeScene
) -> None:

    allowed_types = {
        "PLAY_SOURCE",
        "NARRATION_OVER_SOURCE",
        "FREEZE_FRAME",
        "NARRATION",
        "END"
    }

    if scene.type not in allowed_types:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported creative scene "
                f"type: {scene.type}"
            )
        )

    if (
        scene.durationSeconds is not None
        and scene.durationSeconds <= 0
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                f"Scene {scene.order} "
                "duration must be positive"
            )
        )

    if scene.visual is not None:

        if (scene.visual.pictureGrade is not None
                and scene.visual.pictureGrade not in PICTURE_GRADE_FILTERS):
            raise HTTPException(
                status_code=400,
                detail=f"Scene {scene.order} unsupported pictureGrade: {scene.visual.pictureGrade}",
            )

        if scene.visual.type not in {"VIDEO", "IMAGE", "NONE"}:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Scene {scene.order} has unsupported visual type: "
                    f"{scene.visual.type}"
                )
            )

        if scene.visual.type == "IMAGE":

            if scene.type not in {"NARRATION", "END"}:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} type {scene.type} cannot use "
                        "an IMAGE visual in V1.5"
                    )
                )

            if not scene.visual.source or not scene.visual.source.strip():
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} IMAGE visual requires source"
                    )
                )

            if (scene.visual.framing or "FIT_BLUR") not in {
                "COVER_CROP",
                "FIT_BLUR"
            }:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} has unsupported IMAGE "
                        f"framing: {scene.visual.framing}"
                    )
                )

            if (scene.visual.motion or "STATIC") not in {
                "STATIC",
                "ZOOM_IN",
                "ZOOM_OUT",
                "PAN_LEFT",
                "PAN_RIGHT"
            }:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} has unsupported IMAGE "
                        f"motion: {scene.visual.motion}"
                    )
                )

        if scene.visual.type == "VIDEO":

            if (scene.visual.framing or "PORTRAIT_CENTER") not in {
                "COVER_CROP",
                "PORTRAIT_LEFT",
                "PORTRAIT_CENTER",
                "PORTRAIT_RIGHT",
                "FIT_BLUR",
                "SQUARE_CINEMA"
            }:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} has unsupported VIDEO "
                        f"framing: {scene.visual.framing}"
                    )
                )

            video_motion = scene.visual.motion or "STATIC"
            if video_motion not in {
                "STATIC",
                "PAN_LEFT",
                "PAN_RIGHT",
                "PUSH_IN",
                "PULL_OUT",
            }:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} has unsupported VIDEO "
                        f"motion: {scene.visual.motion}"
                    )
                )

            if (
                video_motion in {"PAN_LEFT", "PAN_RIGHT"}
                and (scene.visual.framing or "PORTRAIT_CENTER")
                not in {
                    "COVER_CROP",
                    "PORTRAIT_LEFT",
                    "PORTRAIT_CENTER",
                    "PORTRAIT_RIGHT",
                }
            ):
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Scene {scene.order} VIDEO pan motion requires "
                        "COVER_CROP or a supported PORTRAIT_* framing"
                    )
                )

            if scene.visual.focusEndX is not None and not (
                video_motion in {"PAN_LEFT", "PAN_RIGHT"}
                and scene.visual.framing == "COVER_CROP"
            ):
                raise HTTPException(
                    status_code=400,
                    detail="focusEndX requires a COVER_CROP pan",
                )
            if (video_motion in {"PAN_LEFT", "PAN_RIGHT"}
                    and scene.visual.framing == "COVER_CROP"):
                start_x = scene.visual.focusX
                end_x = scene.visual.focusEndX
                if (start_x is None or end_x is None
                        or (video_motion == "PAN_RIGHT" and end_x <= start_x)
                        or (video_motion == "PAN_LEFT" and end_x >= start_x)
                        or abs(end_x - start_x) > 0.35):
                    raise HTTPException(
                        status_code=400,
                        detail="COVER_CROP pan needs matching focusX/focusEndX with travel <= 0.35",
                    )

            if video_motion in {"PUSH_IN", "PULL_OUT"}:
                if (scene.visual.framing or "PORTRAIT_CENTER") != "COVER_CROP":
                    raise HTTPException(
                        status_code=400,
                        detail=(
                            f"Scene {scene.order} {video_motion} requires "
                            "COVER_CROP framing"
                        ),
                    )
                if (
                    scene.visual.zoomScale is None
                    or scene.visual.zoomScale <= 1.0
                ):
                    raise HTTPException(
                        status_code=400,
                        detail=(
                            f"Scene {scene.order} {video_motion} requires "
                            "zoomScale > 1.0"
                        ),
                    )

    validate_narration_video_beats(scene)

    if (
        scene.narrationBeats
        and scene.type not in {"NARRATION", "NARRATION_OVER_SOURCE", "END"}
    ):
        raise HTTPException(
            status_code=400,
            detail="Narration beats require generated narration scenes",
        )

    if scene.type == "PLAY_SOURCE":

        if scene.voiceoverText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "PLAY_SOURCE cannot contain "
                    "voiceoverText"
                )
            )

        if scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "PLAY_SOURCE cannot contain "
                    "captionText"
                )
            )

        if (
            scene.sourceStartTimeSeconds is None
            or scene.sourceEndTimeSeconds is None
            or scene.sourceEndTimeSeconds <= scene.sourceStartTimeSeconds
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "PLAY_SOURCE requires a positive source start/end range"
                )
            )

    elif scene.type == "FREEZE_FRAME":

        if scene.voiceoverText:

            raise HTTPException(
                status_code=400,
                detail=(
                    "FREEZE_FRAME cannot contain "
                    "voiceoverText; use NARRATION "
                    "for a narrated static visual"
                )
            )

        if scene.freezeTimeSeconds is None:

            raise HTTPException(
                status_code=400,
                detail=(
                    "FREEZE_FRAME requires "
                    "freezeTimeSeconds"
                )
            )

        if (
            scene.durationSeconds is not None
            and scene.durationSeconds > MAX_SILENT_FREEZE_SECONDS
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "FREEZE_FRAME may only be a deliberate short hold; "
                    "use NARRATION for a longer static visual"
                )
            )

    elif scene.type in {"NARRATION", "NARRATION_OVER_SOURCE"}:

        if scene.type == "NARRATION_OVER_SOURCE" and (
            scene.sourceStartTimeSeconds is None
            or scene.sourceEndTimeSeconds is None
            or scene.sourceEndTimeSeconds <= scene.sourceStartTimeSeconds
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "NARRATION_OVER_SOURCE requires a positive source "
                    "start/end range"
                )
            )

        if not scene.voiceoverText:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"{scene.type} requires "
                    "voiceoverText"
                )
            )

        if not scene.captionText:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"{scene.type} requires "
                    "captionText"
                )
            )

    elif scene.type == "END":

        if scene.voiceoverText:

            if not scene.captionText:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "END voiceover requires "
                        "captionText"
                    )
                )



def scene_narration_playback_rate(
    scene: CreativeScene,
    request_rate: float,
) -> float:
    """Allow punchlines to breathe without slowing the whole Short."""
    return (
        scene.narrationPlaybackRate
        if scene.narrationPlaybackRate is not None
        else request_rate
    )


def scene_video_source_reference(
    scene: CreativeScene,
    default_source_url: Optional[str],
) -> Optional[str]:
    """Resolve the video source for one scene.

    Existing one-episode requests keep using request.sourceUrl. Cross-episode
    editorial cuts may override that source with scene.visual.source when the
    visual type is VIDEO.
    """
    if (
        scene.visual is not None
        and scene.visual.type == "VIDEO"
        and scene.visual.source
        and scene.visual.source.strip()
    ):
        return scene.visual.source.strip()

    if default_source_url and default_source_url.strip():
        return default_source_url.strip()

    return None


def source_dialogue_words_for_source(
    request: CreativeRenderRequest,
    source_reference: str,
) -> Optional[List[SourceDialogueWord]]:
    """Return aligned source words for the exact episode backing a scene."""
    if request.sourceDialogueWordsBySource is not None:
        words = request.sourceDialogueWordsBySource.get(source_reference)
        if words is not None:
            return words

    if (
        request.sourceDialogueWords is not None
        and request.sourceUrl
        and request.sourceUrl.strip() == source_reference
    ):
        return request.sourceDialogueWords

    return None


def scene_requires_video_source(
    scene: CreativeScene
) -> bool:

    if scene.type in {"PLAY_SOURCE", "NARRATION_OVER_SOURCE", "FREEZE_FRAME"}:
        return True

    if scene.type == "NARRATION":
        return not (
            scene.visual is not None
            and scene.visual.type == "IMAGE"
        )

    return False


def initial_source_timestamp(
    scenes: List[CreativeScene]
) -> float:
    """Use the first planned source moment for opening narration visuals."""

    for scene in scenes:
        if (
            scene.type == "PLAY_SOURCE"
            and scene.sourceStartTimeSeconds is not None
        ):
            return scene.sourceStartTimeSeconds

        if (
            scene.type == "FREEZE_FRAME"
            and scene.freezeTimeSeconds is not None
        ):
            return scene.freezeTimeSeconds

    return 0.0


def normalize_source_intervals(
    scenes: List[CreativeScene],
    default_source_url: Optional[str] = None,
    caption_verified_request: Optional[CreativeRenderRequest] = None,
) -> List[CreativeScene]:
    """Normalize source ranges without padding precisely verified dialogue.

    Legacy/unverified source shots retain small safety handles. A PLAY_SOURCE
    clip carrying genuine verified, source-aligned words keeps its exact,
    editorially chosen bounds only if no overlapping verified word crosses a
    clip edge. Otherwise pad as before to protect natural spoken boundaries.
    Overlap tracking remains scoped per episode for cross-source Shorts.
    """

    normalized: List[CreativeScene] = []
    latest_forward_end_by_source: dict[str, float] = {}

    for scene in scenes:
        if scene.type not in {"PLAY_SOURCE", "NARRATION_OVER_SOURCE"}:
            normalized.append(scene)
            continue
        if scene.narrationVideoBeats:
            # This scene's source interval is a BOUNDING ENVELOPE, not a
            # continuous clip. Generic padding/overlap trimming would corrupt
            # separately authorized beat clocks or later actor anchor starts.
            normalized.append(scene)
            continue

        start = scene.sourceStartTimeSeconds
        end = scene.sourceEndTimeSeconds
        if start is None or end is None:
            normalized.append(scene)
            continue

        source_reference = (
            scene_video_source_reference(scene, default_source_url)
            or "__default__"
        )
        latest_forward_end = latest_forward_end_by_source.get(
            source_reference
        )

        source_words = (
            source_dialogue_words_for_source(
                caption_verified_request, source_reference
            )
            if caption_verified_request is not None
            and scene.type == "PLAY_SOURCE"
            else None
        )
        overlapping_words = [
            word for word in (source_words or [])
            if word.endTimeSeconds > start and word.startTimeSeconds < end
        ]
        exact_verified_dialogue_window = bool(overlapping_words) and all(
            word.verified
            and word.text.strip()
            and word.startTimeSeconds >= start
            and word.endTimeSeconds <= end
            for word in overlapping_words
        )
        # The old universal +/-0.20s padding silently lengthened source95's
        # tightly verified confession and verdict by 0.80s across two clips.
        # Keep that protection for legacy and partially aligned source speech.
        if exact_verified_dialogue_window:
            padded_start, padded_end = start, end
        else:
            padded_start = max(0.0, start - SOURCE_BOUNDARY_PADDING_SECONDS)
            padded_end = end + SOURCE_BOUNDARY_PADDING_SECONDS

        # Preserve an intentional flashback/replay, but trim a forward source
        # interval that would otherwise repeat the prior clip's tail.
        if (
            latest_forward_end is not None
            and padded_start < latest_forward_end
            and end >= latest_forward_end
        ):
            padded_start = latest_forward_end

        if padded_end - padded_start < MIN_SOURCE_CLIP_SECONDS:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Moving source scene {scene.order} resolves to a "
                    f"micro-clip below {MIN_SOURCE_CLIP_SECONDS:.2f}s"
                )
            )

        if latest_forward_end is None or padded_end >= latest_forward_end:
            latest_forward_end_by_source[source_reference] = padded_end

        normalized.append(
            scene.model_copy(
                update={
                    "sourceStartTimeSeconds": padded_start,
                    "sourceEndTimeSeconds": padded_end,
                }
            )
        )

    return normalized


# ============================================================
# Local episode ingestion endpoints
# ============================================================

class AMVV3SubjectFocusPreviewRequest(BaseModel):
    # Source-local bounded sampling, not silent/expensive full-episode analysis.
    relativePath: str
    timestampsSeconds: List[float] = Field(min_length=1, max_length=5)
    minimumConfidence: float = Field(default=0.72, ge=0.5, le=0.98)
    squareCropFocusX: float = Field(default=0.5, ge=0.0, le=1.0)


@app.post("/api/v1/media/amv-v3/subject-focus-preview")
def preview_v3_anime_subject_focus(request: AMVV3SubjectFocusPreviewRequest):
    # LOCAL_MEDIA_ROOT path validation and containment are delegated to the
    # existing authorized local episode resolver. This endpoint is read-only
    # and never writes a CreativePlan or labels a model prediction verified.
    source = resolve_local_episode(request.relativePath)
    from .amv_v3_subjects import face_focus_preview
    try:
        return face_focus_preview(
            source, request.timestampsSeconds,
            min_confidence=request.minimumConfidence,
            square_crop_focus_x=request.squareCropFocusX,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post(
    "/api/v1/media/local-episode/inspect",
    response_model=LocalEpisodeInspectionResponse
)
def inspect_local_episode(
    request: LocalEpisodeRequest = Body(...)
):
    task_type = "LOCAL_EPISODE_INSPECT"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
    )

    try:
        episode_path = resolve_local_episode(
            request.relativePath
        )
        probe = probe_local_episode(
            episode_path
        )
        response = build_episode_inspection(
            request.relativePath,
            episode_path,
            probe
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            durationSeconds=response.durationSeconds,
            resolution=f"{response.width}x{response.height}",
            trackCount=len(response.tracks),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@app.post(
    "/api/v1/media/local-episode/transcript",
    response_model=LocalEpisodeTranscriptResponse
)
def extract_local_episode_transcript(
    request: LocalEpisodeTranscriptRequest = Body(...)
):
    task_type = "SUBTITLE_TRANSCRIPT"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
        requestedSubtitleStream=request.subtitleStreamIndex,
    )

    episode_path = resolve_local_episode(
        request.relativePath
    )
    probe = probe_local_episode(
        episode_path
    )
    subtitle_stream = select_english_subtitle_stream(
        probe,
        request.subtitleStreamIndex
    )

    job_id = str(uuid.uuid4())
    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"transcript-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:
        subtitle_path = work_dir / "episode.srt"
        media_task_progress(
            task_id,
            task_type,
            "EXTRACT_SUBTITLE_STREAM",
            subtitleStreamIndex=subtitle_stream["index"],
        )

        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(episode_path),
                "-map",
                f"0:{subtitle_stream['index']}",
                "-c:s",
                "srt",
                str(subtitle_path)
            ],
            "EXTRACT LOCAL EPISODE TRANSCRIPT"
        )

        cues = parse_srt_cues(
            subtitle_path.read_text(
                encoding="utf-8-sig"
            )
        )

        if not cues:
            raise HTTPException(
                status_code=422,
                detail="Selected subtitle track produced no transcript cues"
            )

        tags = subtitle_stream.get("tags") or {}

        response = LocalEpisodeTranscriptResponse(
            relativePath=request.relativePath,
            subtitleStreamIndex=subtitle_stream["index"],
            language=tags.get("language"),
            title=tags.get("title"),
            cues=cues
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            subtitleStreamIndex=subtitle_stream["index"],
            cueCount=len(cues),
        )
        return response

    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        shutil.rmtree(
            work_dir,
            ignore_errors=True
        )


@app.post(
    "/api/v1/media/local-episode/dub-transcript/cache-key",
    response_model=LocalEpisodeDubTranscriptCacheKeyResponse
)
def local_episode_dub_transcript_cache_key(
    request: LocalEpisodeRequest = Body(...)
):
    task_type = "DUB_TRANSCRIPT_CACHE_KEY"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
    )

    try:
        episode_path = resolve_local_episode(request.relativePath)
        provider = transcription_provider()
        response = LocalEpisodeDubTranscriptCacheKeyResponse(
            relativePath=request.relativePath,
            sourceFingerprint=source_fingerprint(episode_path),
            transcriptionConfigFingerprint=transcription_config_fingerprint(),
            provider=provider,
            fullEpisodePreferred=(provider == "groq"),
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            sourceFingerprint=response.sourceFingerprint,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@app.post(
    "/api/v1/media/local-episode/dub-transcript/window",
    response_model=LocalEpisodeDubTranscriptResponse
)
def extract_local_episode_dub_transcript_window(
    request: LocalEpisodeDubTranscriptWindowRequest = Body(...)
):
    task_type = "DUB_TRANSCRIPT_WINDOW"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
        requestedStartTimeSeconds=request.startTimeSeconds,
        requestedEndTimeSeconds=request.endTimeSeconds,
        requestedAudioStream=request.audioStreamIndex,
        language=request.language or "en",
    )

    episode_path = resolve_local_episode(request.relativePath)
    probe = probe_local_episode(episode_path)
    audio_stream = select_english_audio_stream(
        probe,
        request.audioStreamIndex
    )

    episode_duration = float(probe.get("format", {}).get("duration") or 0.0)
    start_time = max(0.0, float(request.startTimeSeconds))
    end_time = min(episode_duration, float(request.endTimeSeconds))
    if end_time <= start_time:
        raise HTTPException(
            status_code=400,
            detail=(
                "Dub transcript window must end after it starts and overlap "
                "the local episode duration"
            )
        )

    start_time = round(start_time, 3)
    end_time = round(end_time, 3)
    duration = round(end_time - start_time, 3)

    job_id = str(uuid.uuid4())
    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"dub-transcript-window-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:
        audio_path = work_dir / "dub-audio.wav"
        media_task_progress(
            task_id,
            task_type,
            "EXTRACT_AUDIO",
            audioStreamIndex=audio_stream["index"],
            startTimeSeconds=start_time,
            endTimeSeconds=end_time,
            durationSeconds=duration,
        )
        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{start_time:.3f}",
                "-i",
                str(episode_path),
                "-t",
                f"{duration:.3f}",
                "-map",
                f"0:{audio_stream['index']}",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(audio_path),
            ],
            "EXTRACT SELECTED ENGLISH DUB WINDOW FOR TRANSCRIPTION"
        )

        transcript = None
        media_task_progress(
            task_id,
            task_type,
            "DUB_TRANSCRIBE_ALIGN",
            durationSeconds=duration,
        )
        try:
            transcript = (
                local_whisperx_transcribe_aligned(
                    audio_path,
                    request.language or "en",
                    model_override=request.modelOverride or "medium.en",
                )
                if request.localWhisperxOnly
                else transcribe_aligned(
                    audio_path,
                    request.language or "en",
                    context_prompt=request.contextPrompt,
                ) if request.contextPrompt is not None
                else transcribe_aligned(
                    audio_path,
                    request.language or "en",
                )
            )
        except RuntimeError as exception:
            # A PLAY_SOURCE window can intentionally be action-only or silent.
            # Cache that coverage as an empty transcript instead of making the
            # whole Moment Hook plan fail and retry the same silent range later.
            if not is_empty_timed_words_error(exception):
                raise HTTPException(
                    status_code=500,
                    detail=(
                        f"{transcription_provider()} transcription failed: {exception}"
                    )
                ) from exception
        except Exception as exception:
            raise HTTPException(
                status_code=500,
                detail=(
                    f"{transcription_provider()} transcription failed: {exception}"
                )
            ) from exception

        absolute_words = []
        if transcript is not None:
            for word in transcript.words:
                absolute_words.append(
                    AlignedDubWord(
                        wordIndex=word.word_index,
                        text=word.text,
                        startTimeSeconds=round(
                            start_time + word.start_time_seconds,
                            3
                        ),
                        endTimeSeconds=round(
                            start_time + word.end_time_seconds,
                            3
                        ),
                        confidence=word.confidence,
                    )
                )

        response = LocalEpisodeDubTranscriptResponse(
            relativePath=request.relativePath,
            sourceFingerprint=source_fingerprint(episode_path),
            transcriptionConfigFingerprint=(
                hashlib.sha256((
                    "local-whisperx-diagnostic-only:"
                    + local_whisperx_config_fingerprint()
                    + ":model="
                    + (request.modelOverride or "medium.en")
                ).encode("utf-8")).hexdigest()
                if request.localWhisperxOnly
                else transcription_config_fingerprint()
            ),
            windowStartTimeSeconds=start_time,
            windowEndTimeSeconds=end_time,
            audioStreamIndex=audio_stream["index"],
            language=(transcript.language if transcript is not None else (request.language or "en")),
            engine=("WHISPER_X" if request.localWhisperxOnly else transcription_engine()),
            model=(transcript.model if transcript is not None else (
                request.modelOverride or "medium.en" if request.localWhisperxOnly
                else transcription_model()
            )),
            text=(transcript.text if transcript is not None else ""),
            words=absolute_words
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            startTimeSeconds=start_time,
            endTimeSeconds=end_time,
            wordCount=len(absolute_words),
            model=response.model,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


@app.post(
    "/api/v1/media/local-episode/dub-transcript/cc-forced-align-window",
    response_model=LocalDubForcedAlignmentResponse,
)
def forced_align_local_dub_cc_window(
    request: LocalDubForcedAlignmentWindowRequest = Body(...)
):
    """Review-only real-audio timings for *source-attached* CC candidate words."""
    task_type = "DUB_CC_FORCED_ALIGNMENT_WINDOW"
    task_id, started_at = start_media_task(
        task_type, source=request.relativePath,
        startTimeSeconds=request.startTimeSeconds,
        endTimeSeconds=request.endTimeSeconds,
        subtitleStreamIndex=request.subtitleStreamIndex,
    )
    work_dir = None
    try:
        path = resolve_local_episode(request.relativePath)
        probe = probe_local_episode(path)
        audio_stream = select_english_audio_stream(probe, request.audioStreamIndex)
        subtitle_stream = select_english_subtitle_stream(probe, request.subtitleStreamIndex)
        title = str((subtitle_stream.get("tags") or {}).get("title") or "").lower()
        language = str((subtitle_stream.get("tags") or {}).get("language") or "").lower()
        if (language not in {"en", "eng", "english"}
                or not any(x in title for x in ("closed caption", "caption", "dialogue"))):
            raise HTTPException(status_code=400, detail="Select an original English dialogue/CC track, not signs or forced lyrics")
        duration = float(probe.get("format", {}).get("duration") or 0.0)
        start = round(float(request.startTimeSeconds), 3)
        end = round(min(duration, float(request.endTimeSeconds)), 3)
        if end <= start or end - start > 30.0:
            raise HTTPException(status_code=400, detail="Invalid local forced-alignment audio range")
        work_dir = Path(tempfile.mkdtemp(
            prefix="dub-cc-force-align-", dir=str(SOURCE_DIR),
        ))
        captions_path = work_dir / "source.srt"
        run_command([
            "ffmpeg", "-y", "-v", "error", "-i", str(path),
            "-map", f"0:{subtitle_stream['index']}",
            "-c:s", "srt", str(captions_path),
        ], "READ ORIGINAL ENGLISH DUB CLOSED CAPTIONS FOR AUDIO REVIEW")
        cues = parse_srt_cues(captions_path.read_text(encoding="utf-8-sig"))
        selected, skipped = select_caption_candidate_segments(
            cues, start, end, cue_end_slack_seconds=request.cueEndSlackSeconds,
        )
        if not selected:
            raise HTTPException(
                status_code=422,
                detail="No complete original English CC dialogue cues in this source window",
            )
        audio_path = work_dir / "dub.wav"
        run_command([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start:.3f}", "-i", str(path),
            "-t", f"{end - start:.3f}",
            "-map", f"0:{audio_stream['index']}",
            "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
            str(audio_path),
        ], "EXTRACT REAL LOCAL ENGLISH DUB AUDIO FOR CC-GUIDED ALIGNMENT")
        media_task_progress(
            task_id, task_type, "REAL_AUDIO_CC_FORCED_ALIGNMENT",
            selectedCueCount=len(selected),
            startTimeSeconds=start, endTimeSeconds=end,
        )
        alignment = local_whisperx_force_align_caption_cues(audio_path, selected)
        scored_words = [
            AlignedDubWord(
                wordIndex=i,
                text=w["text"],
                startTimeSeconds=round(start + w["startTimeSeconds"], 3),
                endTimeSeconds=round(start + w["endTimeSeconds"], 3),
                confidence=w["confidence"],
            ) for i, w in enumerate(alignment["words"])
        ]
        candidate_words = sum(len(segment["text"].split()) for segment in selected)
        response = LocalDubForcedAlignmentResponse(
            relativePath=request.relativePath,
            sourceFingerprint=source_fingerprint(path),
            transcriptionConfigFingerprint=hashlib.sha256((
                "source-cc-whisperx-audio-forced-alignment-v1|"
                + local_whisperx_config_fingerprint()
                + f"|ccStream={subtitle_stream['index']}|audioStream={audio_stream['index']}"
                + (f"|cueEndSlack={request.cueEndSlackSeconds:.3f}"
                   if request.cueEndSlackSeconds > 0 else "")
            ).encode("utf-8")).hexdigest(),
            windowStartTimeSeconds=start, windowEndTimeSeconds=end,
            audioStreamIndex=audio_stream["index"],
            sourceCaptionStreamIndex=subtitle_stream["index"],
            language="en", engine="WHISPER_X", model="medium.en",
            alignmentMethod="CC_GUIDED_FORCED_ALIGNMENT",
            cueEndSlackSeconds=request.cueEndSlackSeconds,
            cueCount=len(selected), skippedCues=skipped[:50],
            candidateWordEstimate=candidate_words,
            rejectedWordCount=alignment["rejectedWordCount"],
            rejectedWords=alignment["rejectedWords"],
            reviewRequired=True,
            text=" ".join(w.text for w in scored_words),
            words=scored_words,
        )
        complete_media_task(
            task_id, task_type, started_at, wordCount=len(scored_words),
            cueCount=len(selected), rejectedWords=response.rejectedWordCount,
        )
        return response
    except Exception as exception:
        fail_media_task(task_id, task_type, started_at, exception)
        raise
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)


@app.post(
    "/api/v1/media/local-episode/dub-transcript/local-s02-cc-force-align",
    response_model=LocalJjkSeason2SrtAlignmentResponse,
)
def force_align_downloaded_s02_cc_window(
    request: LocalJjkSeason2SrtAlignmentRequest = Body(...),
):
    """Pinned host SRT -> original English dub 30s CPU forced-alignment (review only)."""
    task_type = "LOCAL_S02_CC_ORIGINAL_DUB_AUDIO_FORCED_ALIGNMENT"
    task_id, began = start_media_task(
        task_type, source=request.relativePath,
        cc=request.ccRelativePath, startTimeSeconds=request.startTimeSeconds,
        endTimeSeconds=request.endTimeSeconds,
    )
    work_dir = None
    try:
        cc_source = load_pinned_jjk_season2_cc(
            MEDIA_ROOT, request.ccRelativePath, request.ccSha256,
        )
        episode_no = request.ccRelativePath.split("/")[-1][:-4]
        if f"S02E{episode_no}" not in request.relativePath.upper():
            raise HTTPException(status_code=400, detail="CC episode does not match dub episode")
        path = resolve_local_episode(request.relativePath)
        probe = probe_local_episode(path)
        audio_stream = select_english_audio_stream(probe, request.audioStreamIndex)
        duration = float(probe.get("format", {}).get("duration") or 0)
        start = round(float(request.startTimeSeconds), 3)
        end = round(min(float(request.endTimeSeconds), duration), 3)
        if end <= start or end - start > 30:
            raise HTTPException(status_code=400, detail="Invalid local S02 original dub audio range")
        selected, skipped = select_caption_candidate_segments(
            parse_srt_cues(cc_source), start, end,
            cue_end_slack_seconds=request.cueEndSlackSeconds,
        )
        if not selected:
            raise HTTPException(status_code=422, detail="No complete CC speech cue in the requested source range")
        source_sha = source_fingerprint(path)
        config_sha = hashlib.sha256((
            "pinned-local-s02-srt-whisperx-cc-align-v1|"
            + local_whisperx_config_fingerprint()
            + "|cc=" + request.ccSha256
            + f"|audioStream={audio_stream['index']}|slack={request.cueEndSlackSeconds:.3f}"
        ).encode("utf-8")).hexdigest()
        cache_key = hashlib.sha256((
            source_sha + config_sha + f"|{start:.3f}|{end:.3f}"
        ).encode("utf-8")).hexdigest()
        cache_dir = SOURCE_DIR / "s02-cc-dub-word-alignment-cache"
        cache_path = cache_dir / (cache_key + ".json")
        if cache_path.is_file():
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            cached["cacheHit"] = True
            complete_media_task(task_id, task_type, began, cacheHit=True)
            return LocalJjkSeason2SrtAlignmentResponse(**cached)
        work_dir = Path(tempfile.mkdtemp(
            prefix="local-jjk-s02-cc-align-", dir=str(SOURCE_DIR),
        ))
        audio_path = work_dir / "original-English-dub.wav"
        run_command([
            "ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}",
            "-i", str(path), "-t", f"{end - start:.3f}",
            "-map", f"0:{audio_stream['index']}",
            "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
            str(audio_path),
        ], "EXTRACT PINNED S02 ENGLISH DUB AUDIO FOR CC WORD ALIGNMENT")
        media_task_progress(
            task_id, task_type, "CC_AUDIO_FORCED_ALIGN",
            cues=len(selected), start=start, end=end,
        )
        alignment = local_whisperx_force_align_caption_cues(audio_path, selected)
        words = [
            AlignedDubWord(
                wordIndex=i, text=w["text"],
                startTimeSeconds=round(start + w["startTimeSeconds"], 3),
                endTimeSeconds=round(start + w["endTimeSeconds"], 3),
                confidence=w["confidence"],
            ) for i, w in enumerate(alignment["words"])
        ]
        response = LocalJjkSeason2SrtAlignmentResponse(
            relativePath=request.relativePath,
            sourceFingerprint=source_sha,
            transcriptionConfigFingerprint=config_sha,
            windowStartTimeSeconds=start, windowEndTimeSeconds=end,
            audioStreamIndex=audio_stream["index"],
            language="en", engine="WHISPER_X",
            model="medium.en", ccRelativePath=request.ccRelativePath,
            ccSha256=request.ccSha256, cueCount=len(selected),
            skippedCues=skipped[:50],
            candidateWordEstimate=sum(len(x["text"].split()) for x in selected),
            rejectedWordCount=alignment["rejectedWordCount"],
            rejectedWords=alignment["rejectedWords"],
            text=" ".join(w.text for w in words), words=words,
        )
        cache_dir.mkdir(parents=True, exist_ok=True)
        tmp_path = cache_dir / (cache_key + "." + uuid.uuid4().hex + ".tmp")
        try:
            tmp_path.write_text(response.model_dump_json(), encoding="utf-8")
            tmp_path.replace(cache_path)
        finally:
            tmp_path.unlink(missing_ok=True)
        complete_media_task(
            task_id, task_type, began, cacheHit=False,
            wordCount=len(words), rejectedWordCount=response.rejectedWordCount,
        )
        return response
    except Exception as exc:
        fail_media_task(task_id, task_type, began, exc)
        raise
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)


@app.post(
    "/api/v1/media/local-episode/gemini-video",
    response_model=LocalEpisodeGeminiUploadResponse,
)
def upload_local_episode_gemini_video(
    request: LocalEpisodeRequest = Body(...),
):
    task_type = "GEMINI_VIDEO_UPLOAD"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
    )

    work_dir: Optional[Path] = None

    try:
        require_gemini_api_key()
        episode_path = resolve_local_episode(request.relativePath)
        probe = probe_local_episode(episode_path)
        inspection = build_episode_inspection(
            request.relativePath,
            episode_path,
            probe,
        )
        audio_stream = select_english_audio_stream(probe, None)

        work_dir = Path(
            tempfile.mkdtemp(
                prefix=f"gemini-video-{uuid.uuid4().hex[:12]}-",
                dir=str(SOURCE_DIR),
            )
        )
        proxy_path = work_dir / "episode-gemini-proxy.mp4"

        media_task_progress(
            task_id,
            task_type,
            "PREPARE_PROXY",
            audioStreamIndex=audio_stream["index"],
            episodeDurationSeconds=round(inspection.durationSeconds, 3),
            proxyHeight=GEMINI_VIDEO_PROXY_HEIGHT,
        )
        prepare_gemini_video_proxy(
            episode_path,
            proxy_path,
            audio_stream["index"],
        )

        proxy_size = proxy_path.stat().st_size
        media_task_progress(
            task_id,
            task_type,
            "UPLOAD_TO_GEMINI",
            proxySizeBytes=proxy_size,
        )

        file_info = upload_video_to_gemini(
            proxy_path,
            f"anime-episode-{inspection.sourceFingerprint[:16]}",
        )

        state = str(file_info.get("state") or "").upper()
        file_name = file_info.get("name")
        video_uri = file_info.get("uri")
        mime_type = file_info.get("mimeType") or "video/mp4"

        if state != "ACTIVE" or not file_name or not video_uri:
            raise HTTPException(
                status_code=502,
                detail="Gemini did not return a usable ACTIVE video file",
            )

        size_bytes_value = file_info.get("sizeBytes")
        try:
            size_bytes = int(size_bytes_value) if size_bytes_value is not None else proxy_size
        except (TypeError, ValueError):
            size_bytes = proxy_size

        response = LocalEpisodeGeminiUploadResponse(
            relativePath=request.relativePath,
            sourceFingerprint=inspection.sourceFingerprint,
            episodeDurationSeconds=inspection.durationSeconds,
            geminiFileName=file_name,
            geminiVideoUri=video_uri,
            mimeType=mime_type,
            state=state,
            expirationTime=file_info.get("expirationTime"),
            sizeBytes=size_bytes,
        )

        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            geminiFileName=response.geminiFileName,
            expirationTime=response.expirationTime,
            proxySizeBytes=proxy_size,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)


@app.post(
    "/api/v1/media/local-episode/dub-transcript",
    response_model=LocalEpisodeDubTranscriptResponse
)
def extract_local_episode_dub_transcript(
    request: LocalEpisodeDubTranscriptRequest = Body(...)
):
    task_type = "DUB_TRANSCRIPT_FULL_EPISODE"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
        requestedAudioStream=request.audioStreamIndex,
        language=request.language or "en",
    )

    episode_path = resolve_local_episode(request.relativePath)
    probe = probe_local_episode(episode_path)
    audio_stream = select_english_audio_stream(
        probe,
        request.audioStreamIndex
    )

    job_id = str(uuid.uuid4())
    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"dub-transcript-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:
        episode_duration = float(probe.get("format", {}).get("duration") or 0.0)
        media_task_progress(
            task_id,
            task_type,
            "EXTRACT_AUDIO",
            audioStreamIndex=audio_stream["index"],
            episodeDurationSeconds=round(episode_duration, 3),
        )

        transcription_windows = [
            (0.0, round(episode_duration, 3))
        ]
        transcription_strategy = "single_local"
        if transcription_provider() == "groq":
            (
                transcription_windows,
                transcription_audio_paths,
                transcription_strategy,
            ) = _prepare_groq_full_episode_audio(
                episode_path,
                audio_stream["index"],
                episode_duration,
                work_dir,
            )
        else:
            audio_path = work_dir / "dub-audio.wav"
            run_command(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(episode_path),
                    "-map",
                    f"0:{audio_stream['index']}",
                    "-vn",
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    "-c:a",
                    "pcm_s16le",
                    str(audio_path),
                ],
                "EXTRACT ENGLISH DUB AUDIO FOR TRANSCRIPTION"
            )
            transcription_audio_paths = [audio_path]

        total_audio_bytes = sum(
            path.stat().st_size
            for path in transcription_audio_paths
        )
        media_task_progress(
            task_id,
            task_type,
            "AUDIO_READY",
            audioBytes=total_audio_bytes,
            audioFormat=(
                transcription_audio_paths[0]
                .suffix.lower()
                .lstrip(".")
            ),
            audioFileCount=len(transcription_audio_paths),
            overlapSeconds=(
                GROQ_FULL_EPISODE_OVERLAP_SECONDS
                if len(transcription_audio_paths) > 1
                else 0.0
            ),
            strategy=transcription_strategy,
        )

        media_task_progress(
            task_id,
            task_type,
            "DUB_TRANSCRIBE_ALIGN",
            episodeDurationSeconds=round(episode_duration, 3),
        )
        try:
            if transcription_provider() == "groq":
                transcript = _transcribe_groq_full_episode_audio(
                    transcription_audio_paths,
                    transcription_windows,
                    request.language or "en",
                )
            else:
                transcript = transcribe_aligned(
                    transcription_audio_paths[0],
                    request.language or "en"
                )
        except Exception as exception:
            raise HTTPException(
                status_code=500,
                detail=f"{transcription_provider()} transcription failed: {exception}"
            ) from exception

        response = LocalEpisodeDubTranscriptResponse(
            relativePath=request.relativePath,
            sourceFingerprint=source_fingerprint(episode_path),
            transcriptionConfigFingerprint=transcription_config_fingerprint(),
            audioStreamIndex=audio_stream["index"],
            language=transcript.language,
            engine=transcription_engine(),
            model=transcript.model,
            text=transcript.text,
            words=[
                AlignedDubWord(
                    wordIndex=word.word_index,
                    text=word.text,
                    startTimeSeconds=word.start_time_seconds,
                    endTimeSeconds=word.end_time_seconds,
                    confidence=word.confidence,
                )
                for word in transcript.words
            ]
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            episodeDurationSeconds=round(episode_duration, 3),
            wordCount=len(response.words),
            model=response.model,
            provider=transcription_provider(),
            audioBytes=total_audio_bytes,
            requestCount=len(transcription_audio_paths),
            overlapSeconds=(
                GROQ_FULL_EPISODE_OVERLAP_SECONDS
                if len(transcription_audio_paths) > 1
                else 0.0
            ),
            strategy=transcription_strategy,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ============================================================
# Existing media assembly endpoint
# ============================================================

@app.post(
    "/api/v1/media/local-episode/visual-context",
    response_model=LocalEpisodeVisualContextResponse,
)
def local_episode_visual_context(
    request: LocalEpisodeVisualContextRequest,
):
    task_type = "VISUAL_CONTEXT"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
        startTimeSeconds=request.startTimeSeconds,
        endTimeSeconds=request.endTimeSeconds,
        maxSamples=request.maxSamples,
    )

    try:
        if request.endTimeSeconds <= request.startTimeSeconds:
            raise HTTPException(
                status_code=400,
                detail="Visual-context endTimeSeconds must be greater than startTimeSeconds",
            )

        source_file = resolve_local_episode(request.relativePath)
        media_task_progress(
            task_id,
            task_type,
            "SAMPLE_FRAMES",
            startTimeSeconds=request.startTimeSeconds,
            endTimeSeconds=request.endTimeSeconds,
        )
        samples = sample_visual_context(
            source_file,
            request.startTimeSeconds,
            request.endTimeSeconds,
            request.maxSamples,
        )

        response = LocalEpisodeVisualContextResponse(
            relativePath=request.relativePath,
            samples=[
                VisualContextSample(
                    shotStartTimeSeconds=sample.shot_start_time_seconds,
                    shotEndTimeSeconds=sample.shot_end_time_seconds,
                    sampleTimeSeconds=sample.sample_time_seconds,
                    mimeType=sample.mime_type,
                    base64Data=sample.base64_data,
                )
                for sample in samples
            ],
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            sampleCount=len(response.samples),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@app.post(
    "/api/v1/media/local-episode/shot-analysis",
    response_model=LocalEpisodeShotAnalysisResponse,
)
def local_episode_shot_analysis(
    request: LocalEpisodeShotAnalysisRequest,
):
    task_type = "SHOT_ANALYSIS"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.relativePath,
        sceneCount=len(request.scenes),
    )

    try:
        source_file = resolve_local_episode(request.relativePath)
        edits: List[VideoShotEdit] = []

        for scene_index, scene in enumerate(request.scenes, start=1):
            if scene.endTimeSeconds <= scene.startTimeSeconds:
                raise HTTPException(
                    status_code=400,
                    detail=f"Scene {scene.sceneOrder} has an invalid shot-analysis range",
                )
            media_task_progress(
                task_id,
                task_type,
                "ANALYZE_SCENE",
                sceneIndex=scene_index,
                sceneCount=len(request.scenes),
                sceneOrder=scene.sceneOrder,
                startTimeSeconds=scene.startTimeSeconds,
                endTimeSeconds=scene.endTimeSeconds,
            )
            decisions = analyze_shots(
                source_file,
                scene.startTimeSeconds,
                scene.endTimeSeconds,
            )
            media_task_progress(
                task_id,
                task_type,
                "SCENE_ANALYZED",
                sceneOrder=scene.sceneOrder,
                decisionCount=len(decisions),
            )
            for decision in decisions:
                edits.append(VideoShotEdit(
                    sceneOrder=scene.sceneOrder,
                    startTimeSeconds=decision.start_time_seconds,
                    endTimeSeconds=decision.end_time_seconds,
                    framing=decision.framing,
                    motion=decision.motion,
                    faceCount=decision.face_count,
                    focusX=decision.focus_x,
                    confidence=decision.confidence,
                ))

        response = LocalEpisodeShotAnalysisResponse(
            relativePath=request.relativePath,
            edits=edits,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            editCount=len(edits),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@app.post(
    "/api/v1/media/assemble",
    response_model=AssembleResponse
)
def assemble(
    request: AssembleRequest
):
    task_type = "STANDARD_ASSEMBLY"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.sourceUrl,
        outputName=request.outputName,
        segmentCount=len(request.segments),
    )

    validate_source_url(
        request.sourceUrl
    )

    validate_output_name(
        request.outputName
    )

    job_id = str(uuid.uuid4())

    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"media-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:

        source_file = (
            work_dir /
            "source.mp4"
        )

        media_task_progress(
            task_id,
            task_type,
            "DOWNLOAD_SOURCE",
            outputName=request.outputName,
        )
        download_source(
            request.sourceUrl,
            source_file,
            "DOWNLOAD SOURCE"
        )

        clip_paths = []

        for index, segment in enumerate(
            request.segments
        ):

            if (
                segment.endTimeSeconds
                <= segment.startTimeSeconds
            ):

                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Invalid segment at index "
                        f"{index}"
                    )
                )

            clip_path = (
                work_dir /
                f"clip-{index}.mp4"
            )

            media_task_progress(
                task_id,
                task_type,
                "CREATE_SOURCE_CLIP",
                segmentIndex=index + 1,
                segmentCount=len(request.segments),
                startTimeSeconds=segment.startTimeSeconds,
                endTimeSeconds=segment.endTimeSeconds,
            )
            create_source_clip(
                source_file,
                clip_path,
                segment.startTimeSeconds,
                segment.endTimeSeconds
            )

            clip_paths.append(
                clip_path
            )

        concat_file = (
            work_dir /
            "concat.txt"
        )

        with concat_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            for clip_path in clip_paths:

                file.write(
                    f"file '{clip_path.as_posix()}'\n"
                )

        output_file = (
            VIDEO_DIR /
            request.outputName
        )

        media_task_progress(
            task_id,
            task_type,
            "FINAL_ASSEMBLY",
            outputName=request.outputName,
        )
        run_command(
            [
                "ffmpeg",
                "-y",

                "-f",
                "concat",

                "-safe",
                "0",

                "-i",
                str(concat_file),

                "-c:v",
                "libx264",

                "-c:a",
                "aac",

                "-movflags",
                "+faststart",

                str(output_file)
            ],
            "FINAL VIDEO ASSEMBLY"
        )

        duration_seconds = get_duration(
            output_file
        )

        response = AssembleResponse(
            filePath=(
                f"generated/videos/"
                f"{request.outputName}"
            ),
            durationSeconds=duration_seconds
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            outputName=request.outputName,
            durationSeconds=duration_seconds,
        )
        return response

    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:

        shutil.rmtree(
            work_dir,
            ignore_errors=True
        )


# ============================================================
# Bounded final-visual-finishing benchmark endpoint
# ============================================================

@app.post("/api/v1/media/ryu-esrgan-gpu-inputs")
def prepare_ryu_esrgan_gpu_inputs():
    """Precompute only the approved two full-1080 Ryu sample frames.

    Keep native source decoding in the existing FFmpeg media-worker, which
    already has FFmpeg, instead of installing a second binary into the
    tiny control-agent Docker image. No arbitrary source or timestamps.
    This endpoint never changes v5 and does not start any cloud rental.
    """
    filename = (
        "source119-ryu-fight-enhanced-graded-clean-reaction-"
        "true-square-final-review-v5.mp4"
    )
    source = VIDEO_DIR / filename
    if not source.is_file():
        raise HTTPException(status_code=404, detail="Ryu v5 source not found")
    target_root = MEDIA_ROOT / "finish-benchmarks" / "esrgan-gpu-inputs"
    target_root.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for label, seconds in (("punch", 37.4), ("smile", 67.5)):
        dest = target_root / f"{label}.ppm"
        tmp = target_root / f"{label}.partial.ppm"
        try:
            run_command(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{seconds:.6f}", "-i", str(source),
                    "-map", "0:v:0", "-frames:v", "1",
                    "-an", "-f", "image2", "-vcodec", "ppm",
                    "-pix_fmt", "rgb24", str(tmp),
                ],
                f"RYU ESRGAN GPU INPUT {label.upper()}",
            )
            with tmp.open("rb") as handle:
                magic = handle.read(30)
            if not magic.startswith(b"P6\n1080 1080\n255\n"):
                raise RuntimeError("Invalid 1080-square PPM export")
            if tmp.stat().st_size < 1080 * 1080 * 3:
                raise RuntimeError("Incomplete native ESRGAN source frame")
            tmp.replace(dest)
            outputs[label] = {"fileName": dest.name, "sizeBytes": dest.stat().st_size}
        finally:
            tmp.unlink(missing_ok=True)
    return {"status": "READY", "directory": "finish-benchmarks/esrgan-gpu-inputs",
            "frames": outputs}


@app.post(
    "/api/v1/media/visual-finish-benchmark",
    response_model=VisualFinishBenchmarkResponse,
)
def visual_finish_benchmark(
    request: VisualFinishBenchmarkRequest = Body(...)
):
    task_type = "VISUAL_FINISH_BENCHMARK"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.inputName,
        rangeCount=len(request.ranges),
        candidates=request.candidates,
    )

    try:
        source = resolve_visual_finish_benchmark_input(
            request.inputName
        )
        source_duration = get_audio_duration(source)
        validate_visual_finish_benchmark_request(
            request,
            source_duration,
        )

        if request.outputGeometry == "native_square_1080":
            square_probe = probe_local_episode(source)
            video_stream = next(
                (
                    stream for stream in square_probe.get("streams", [])
                    if stream.get("codec_type") == "video"
                ),
                None,
            )
            if (
                video_stream is None
                or int(video_stream.get("width") or 0) != 1080
                or int(video_stream.get("height") or 0) != 1080
            ):
                raise HTTPException(
                    status_code=422,
                    detail=(
                        "native_square_1080 requires a genuine "
                        "1080x1080 input MP4, not a 9:16 inset"
                    ),
                )
        benchmark_width = (
            1080 if request.outputGeometry == "native_square_1080"
            else VISUAL_FINISH_BENCHMARK_WIDTH
        )
        benchmark_height = (
            1080 if request.outputGeometry == "native_square_1080"
            else VISUAL_FINISH_BENCHMARK_HEIGHT
        )
        candidate_filters = (
            NATIVE_SQUARE_BENCHMARK_FILTERS
            if request.outputGeometry == "native_square_1080"
            else VISUAL_FINISH_BENCHMARK_FILTERS
        )
        benchmark_root = (
            MEDIA_ROOT
            / "finish-benchmarks"
            / (
                f"{source.stem}-"
                f"{uuid.uuid4().hex[:10]}"
            )
        )
        benchmark_root.mkdir(
            parents=True,
            exist_ok=False,
        )

        clips: List[VisualFinishBenchmarkClip] = []

        for candidate in request.candidates:
            candidate_dir = benchmark_root / candidate
            candidate_dir.mkdir(
                parents=True,
                exist_ok=True,
            )
            video_filter = candidate_filters[
                candidate
            ]

            for clip_range in request.ranges:
                label = visual_finish_benchmark_label(
                    clip_range.label
                )
                duration = (
                    clip_range.endTimeSeconds
                    - clip_range.startTimeSeconds
                )
                output_path = (
                    candidate_dir
                    / f"{label}.mp4"
                )

                if candidate in {"esrgan_animev3", "esrgan_animev3_fullres"}:
                    # Genuine neural inference; full-res is opt-in and strictly
                    # bounded. Never apply it during normal creative renders.
                    from .real_esrgan_benchmark import render_bounded_esrgan
                    neural_options = (
                        {"full_resolution": True}
                        if candidate == "esrgan_animev3_fullres"
                        else {}
                    )
                    render_bounded_esrgan(
                        source,
                        clip_range.startTimeSeconds,
                        clip_range.endTimeSeconds,
                        output_path,
                        MEDIA_ROOT / "models" / "real-esrgan",
                        **neural_options,
                    )
                else:
                    run_command(
                        [
                            "ffmpeg",
                            "-y",
                            "-hide_banner",
                            "-loglevel",
                            "error",
                            "-ss",
                            f"{clip_range.startTimeSeconds:.6f}",
                            "-t",
                            f"{duration:.6f}",
                            "-i",
                            str(source),
                            "-map",
                            "0:v:0",
                            "-an",
                            "-vf",
                            video_filter,
                            "-c:v",
                            "libx264",
                            "-preset",
                            VISUAL_FINISH_BENCHMARK_PRESET,
                            "-crf",
                            str(VISUAL_FINISH_BENCHMARK_CRF),
                            "-pix_fmt",
                            "yuv420p",
                            "-color_primaries",
                            "bt709",
                            "-color_trc",
                            "bt709",
                            "-colorspace",
                            "bt709",
                            "-color_range",
                            "tv",
                            "-movflags",
                            "+faststart",
                            str(output_path),
                        ],
                        (
                            "VISUAL FINISH BENCHMARK "
                            f"{candidate} {label}"
                        ),
                    )

                clips.append(
                    VisualFinishBenchmarkClip(
                        candidate=candidate,
                        label=label,
                        filePath=str(
                            output_path.relative_to(
                                MEDIA_ROOT
                            )
                        ).replace("\\", "/"),
                        durationSeconds=duration,
                        sizeBytes=output_path.stat().st_size,
                    )
                )

        response = VisualFinishBenchmarkResponse(
            inputName=request.inputName,
            width=benchmark_width,
            height=benchmark_height,
            clips=clips,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            inputName=request.inputName,
            rangeCount=len(request.ranges),
            candidateCount=len(request.candidates),
            clipCount=len(clips),
            resolution=(
                f"{benchmark_width}x"
                f"{benchmark_height}"
            ),
        )
        return response

    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@app.post(
    "/api/v1/media/visual-finish-master",
    response_model=VisualFinishMasterResponse,
)
def visual_finish_master(
    request: VisualFinishMasterRequest = Body(...)
):
    task_type = "VISUAL_FINISH_MASTER"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.inputName,
        outputName=request.outputName,
        profile=request.profile,
    )
    wall_started_at = time.monotonic()

    try:
        validate_visual_finish_master_request(request)
        source = resolve_visual_finish_benchmark_input(request.inputName)
        input_sha256 = file_sha256(source)
        if input_sha256.lower() != request.expectedInputSha256.lower():
            # Review metadata reports a cheap source fingerprint (name,
            # size, mtime), not the full byte-level SHA. Accept that
            # fingerprint ONLY for the internal native-square review crop.
            # Publication/4K finishing continues to require exact SHA.
            accepted_review_fingerprint = (
                request.profile == "native_square_review"
                and source_fingerprint(source).lower()
                == request.expectedInputSha256.lower()
            )
            if not accepted_review_fingerprint:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Visual finish master input SHA-256 does not match "
                        "expectedInputSha256"
                    ),
                )

        source_probe = probe_local_episode(source)
        source_streams = source_probe.get("streams") or []
        source_video = next(
            (
                stream
                for stream in source_streams
                if stream.get("codec_type") == "video"
            ),
            None,
        )
        source_audio = next(
            (
                stream
                for stream in source_streams
                if stream.get("codec_type") == "audio"
            ),
            None,
        )
        if source_video is None:
            raise HTTPException(
                status_code=422,
                detail="Visual finish master input contains no video stream",
            )
        if source_audio is None:
            raise HTTPException(
                status_code=422,
                detail="Visual finish master input contains no audio stream",
            )

        if request.profile == "native_square_review":
            if (
                int(source_video.get("width") or 0) != 1080
                or int(source_video.get("height") or 0) != 1920
                or "square-window" not in request.inputName
            ):
                raise HTTPException(
                    status_code=422,
                    detail=(
                        "native_square_review requires a 1080x1920 "
                        "square-window source video, not arbitrary footage"
                    ),
                )
            if "native-square" not in request.outputName:
                raise HTTPException(
                    status_code=422,
                    detail="native_square_review outputName must identify native-square",
                )

        output_path = resolve_visual_finish_master_output(
            request.outputName,
            allow_existing=True,
            review_output=(request.profile == "native_square_review"),
        )

        if output_path.exists():
            response = build_visual_finish_master_response(
                request,
                source_probe,
                output_path,
                input_sha256,
                wall_started_at,
                reused_existing=True,
            )
            complete_media_task(
                task_id,
                task_type,
                task_started_at,
                inputName=request.inputName,
                outputName=request.outputName,
                profile=request.profile,
                resolution=f"{response.width}x{response.height}",
                durationSeconds=response.durationSeconds,
                sizeBytes=response.sizeBytes,
                reusedExisting=True,
            )
            return response

        # Exact center 1080x1080 active picture from the pre-reviewed
        # 1080x1920 square-window control: discard 420px blurred top and
        # bottom. Do not reframe source shots or retime 1x dubbed audio.
        video_filter = (
            "crop=1080:1080:0:420,setsar=1,format=yuv420p"
            if request.profile == "native_square_review"
            else VISUAL_FINISH_BENCHMARK_FILTERS[request.profile]
        )

        run_command(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(source),
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-vf",
                video_filter,
                "-c:v",
                "libx264",
                "-preset",
                VISUAL_FINISH_MASTER_PRESET,
                "-crf",
                str(VISUAL_FINISH_MASTER_CRF),
                "-pix_fmt",
                "yuv420p",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-colorspace",
                "bt709",
                "-color_range",
                "tv",
                "-c:a",
                "copy",
                "-map_metadata",
                "0",
                "-movflags",
                "+faststart",
                str(output_path),
            ],
            (
                "VISUAL FINISH MASTER "
                f"{request.profile} {request.outputName}"
            ),
        )

        response = build_visual_finish_master_response(
            request,
            source_probe,
            output_path,
            input_sha256,
            wall_started_at,
            reused_existing=False,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            inputName=request.inputName,
            outputName=request.outputName,
            profile=request.profile,
            resolution=f"{response.width}x{response.height}",
            durationSeconds=response.durationSeconds,
            sizeBytes=response.sizeBytes,
            reusedExisting=response.reusedExisting,
        )
        return response

    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        if isinstance(exception, HTTPException):
            raise
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Visual finish master finalization failed",
                "errorType": type(exception).__name__,
                "error": str(exception),
            },
        ) from exception



# Exactly three existing Sendai recap review sources, hash-guarded. This route
# creates visual-only local revisions and preserves the original narration/audio.
# Its input is ONLY partNumber (1..3), not a URL, filename or filter expression.
class SendaiRecapRetentionFixRequest(BaseModel):
    partNumber: int = Field(ge=1, le=3)


@app.post("/api/v1/media/sendai-recap-retention-fix")
def sendai_recap_retention_fix(request: SendaiRecapRetentionFixRequest):
    from .recap_retention_finish import render_recap_retention_fix

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source="source119-sendai-recap",
        partNumber=request.partNumber,
        operation="local-retention-visual-only",
    )
    try:
        output = render_recap_retention_fix(request.partNumber, VIDEO_DIR)
        complete_media_task(
            task_id, task_type, started_at,
            filePath=output["filePath"],
            partNumber=request.partNumber,
            outputSha256=output["outputSha256"],
            reusedExisting=output["reusedExisting"],
        )
        return output
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"Sendai recap visual-only finishing failed: {type(error).__name__}",
        ) from error


# Style-consistent versioned 1..3 recap finishes from unchanged local originals.
@app.post("/api/v1/media/sendai-recap-white-brand-finish")
def sendai_recap_white_brand_finish(request: SendaiRecapRetentionFixRequest):
    from .recap_retention_finish import render_recap_white_brand_finish

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source="source119-sendai-recap",
        partNumber=request.partNumber,
        operation="white-header-short-aml-ident-local",
    )
    try:
        output = render_recap_white_brand_finish(request.partNumber, VIDEO_DIR)
        complete_media_task(
            task_id, task_type, started_at,
            filePath=output["filePath"],
            partNumber=request.partNumber,
            outputSha256=output["outputSha256"],
            reusedExisting=output["reusedExisting"],
        )
        return output
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"White recap local finish failed: {type(error).__name__}",
        ) from error


# ============================================================

# Read-only identity in review metadata is user/agent approved before this
# separate hash-guarded local collection step. All files remain in videos/.
class EpisodeRecapArchivePart(BaseModel):
    partNumber: int = Field(ge=1, le=12)
    fileName: str = Field(min_length=5, max_length=200)
    expectedSha256: str = Field(min_length=64, max_length=64)


class EpisodeRecapArchiveRequest(BaseModel):
    animeTitle: str = Field(min_length=1, max_length=60)
    season: int = Field(ge=1, le=99)
    episode: int = Field(ge=1, le=999)
    sourceContentId: int = Field(ge=1)
    seriesRevision: str = Field(min_length=1, max_length=64)
    files: list[EpisodeRecapArchivePart] = Field(min_length=2, max_length=12)


@app.post("/api/v1/media/episode-recap/archive")
def archive_verified_episode_recaps(request: EpisodeRecapArchiveRequest):
    from .episode_recap_archive import archive_episode_recap

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source=f"source{request.sourceContentId}",
        operation="copy-exact-reviewed-recap-mp4s-to-episode-collection",
        parts=len(request.files),
    )
    try:
        result = archive_episode_recap(
            VIDEO_DIR,
            MEDIA_ROOT,
            anime_title=request.animeTitle,
            season=request.season,
            episode=request.episode,
            source_content_id=request.sourceContentId,
            series_revision=request.seriesRevision,
            files=[part.model_dump() for part in request.files],
        )
        complete_media_task(
            task_id, task_type, started_at,
            outputDirectory=result["outputDirectory"],
            totalParts=result["totalParts"],
            manifestSha256=result["manifestSha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"Episode recap archive failed: {type(error).__name__}",
        ) from error



# New owner rule: approved standalone Highlights have ONE human-readable release
# collection under generated/highlights, never an extra generated/final copy.
class EpisodeHighlightArchivePart(BaseModel):
    highlightNumber: int = Field(ge=1, le=12)
    fileName: str = Field(min_length=5, max_length=200)
    expectedSha256: str = Field(min_length=64, max_length=64)


class EpisodeHighlightArchiveRequest(BaseModel):
    animeTitle: str = Field(min_length=1, max_length=60)
    season: int = Field(ge=1, le=99)
    episode: int = Field(ge=1, le=999)
    sourceContentId: int = Field(ge=1)
    collectionRevision: str = Field(min_length=1, max_length=64)
    reconcileExactSelection: bool = False
    files: list[EpisodeHighlightArchivePart] = Field(min_length=1, max_length=12)


@app.post("/api/v1/media/episode-highlight/archive")
def archive_verified_episode_highlights(request: EpisodeHighlightArchiveRequest):
    from .episode_highlight_archive import archive_episode_highlights

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source=f"source{request.sourceContentId}",
        operation="copy-exact-reviewed-highlight-mp4s-to-exclusive-episode-collection",
        highlights=len(request.files),
    )
    try:
        result = archive_episode_highlights(
            VIDEO_DIR,
            MEDIA_ROOT,
            anime_title=request.animeTitle,
            season=request.season,
            episode=request.episode,
            source_content_id=request.sourceContentId,
            collection_revision=request.collectionRevision,
            files=[item.model_dump() for item in request.files],
            reconcile_exact_selection=request.reconcileExactSelection,
        )
        complete_media_task(
            task_id, task_type, started_at,
            outputDirectory=result["collectionDirectory"],
            totalHighlights=result["totalHighlights"],
            manifestSha256=result["manifestSha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"Episode Highlight archive failed: {type(error).__name__}",
        ) from error


# Owner-accepted anime Meme masters archive by COMEDY TYPE, not episode.
# Exact immutable source MP4 from generated/videos/ only; no re-encode/YouTube.
class MemeArchiveRequest(BaseModel):
    memeType: str = Field(min_length=3, max_length=60)
    batchName: str | None = Field(default=None, max_length=40)
    memeId: str = Field(min_length=3, max_length=96)
    familyId: str = Field(min_length=3, max_length=96)
    collectionRevision: str = Field(min_length=3, max_length=64)
    sourceFileName: str = Field(min_length=9, max_length=200)
    expectedSha256: str = Field(min_length=64, max_length=64)
    renderPlanRepoFile: str = Field(min_length=30, max_length=240)
    ownerApproved: bool


@app.post("/api/v1/media/meme/archive")
def archive_owner_approved_meme(request: MemeArchiveRequest):
    from .meme_collection_archive import archive_approved_meme

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source=request.sourceFileName,
        operation="copy-owner-approved-meme-to-sole-comedy-type-collection",
        memeType=request.memeType,
    )
    try:
        result = archive_approved_meme(
            VIDEO_DIR, MEDIA_ROOT,
            meme_type=request.memeType,
            batch_name=request.batchName,
            meme_id=request.memeId,
            family_id=request.familyId,
            collection_revision=request.collectionRevision,
            source_file_name=request.sourceFileName,
            expected_sha256=request.expectedSha256,
            render_plan_repo_file=request.renderPlanRepoFile,
            owner_approved=request.ownerApproved,
        )
        complete_media_task(
            task_id, task_type, started_at,
            outputDirectory=result["collectionDirectory"],
            sha256=result["sha256"],
            manifestSha256=result["manifestSha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"Meme archive failed: {type(error).__name__}",
        ) from error


# No media processing or YouTube side effects: exact six already-accepted
# Sendai recap MP4s copied to host-visible generated/recaps/source119-sendai-r2.
@app.post("/api/v1/media/sendai-recap-series-archive")
def sendai_recap_series_archive():
    from .recap_series_archive import archive_six_sendai_recaps

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source="source119-sendai-recap",
        operation="archive-approved-six-existing-videos-no-encode",
    )
    try:
        result = archive_six_sendai_recaps(VIDEO_DIR, MEDIA_ROOT)
        complete_media_task(
            task_id, task_type, started_at,
            outputDirectory=result["outputDirectory"],
            totalParts=result["totalParts"],
            manifestSha256=result["manifestSha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"Recap archive failed: {type(error).__name__}",
        ) from error


# Creative rendering endpoint
# ============================================================

# Separate no-TTS text-first anime meme experiment. Do not weaken PLAY_SOURCE
# source-actor-audio/caption invariants for Recaps and Highlights.
# The local asset inventory is scoped solely to generated/audio/meme.
# Source files and the owner-approved Batch One releases are never mutated.
# Owner-selected Highlight 05 phonk from a local music VIDEO, not the meme audio.
# Preview-only route: native dub/SFX stay in the approved master, H264 copied.
# Owner-only native-score quiet-pause cleanup for the ORIGINAL approved H05 r2.
# Unlike the separately rendered ROOMLOST tests, this NEVER adds phonk music.
# Owner-approved experiment: original H05 r2 ONLY. Mute the entire native
# audio stream when the verified English-dub dialogue is absent. Not for
# ROOMLOST edits and not a generic style default.
# Original H05 AMV V2 r2, fully SILENT video-only immutable owner review.
# No audio stream, and NEVER alters the earlier H05 or ROOMLOST files.
@app.post("/api/v1/media/highlight/h05-original-r2-fully-silent-review")
def render_original_h05_r2_fully_silent_review():
    from .highlight_h05_full_silence import render_original_h05_r2_video_only
    try:
        return render_original_h05_r2_video_only(MEDIA_ROOT)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"H05 r2 silent remux failed: {type(error).__name__}",
        ) from error


@app.post("/api/v1/media/highlight/h05-original-r2-dialogue-only-review")
def render_original_h05_r2_dialogue_only_review():
    from .highlight_h05_dialogue_only_review import render_original_r2_dialogue_only
    try:
        return render_original_r2_dialogue_only(MEDIA_ROOT)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"H05 original r2 strict dialogue gate failed: {type(error).__name__}",
        ) from error


@app.post("/api/v1/media/highlight/h05-original-r2-native-score-quiet-gap-cleanup")
def render_original_h05_r2_native_quiet_gap_cleanup():
    from .highlight_h05_native_score_cleanup import run_original_h05_r2_cleanup
    try:
        return run_original_h05_r2_cleanup(MEDIA_ROOT)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"H05 r2 quiet-gap cleanup failed: {type(error).__name__}",
        ) from error


@app.get("/api/v1/media/highlight/phonk-videos")
def list_highlight_phonk_videos():
    from .highlight_phonk_preview import list_phonk_videos
    try:
        return list_phonk_videos(MEDIA_ROOT)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


class HighlightPhonkPreviewRequest(BaseModel):
    formatType: str
    audioVideoFileName: str
    audioVideoSha256: str
    startSeconds: float = 0.0


@app.post("/api/v1/media/highlight/phonk-preview")
def render_highlight_phonk_preview(request: HighlightPhonkPreviewRequest):
    if request.formatType != "H05_PHONK_VIDEO_AUDIO_REVIEW_V1":
        raise HTTPException(status_code=400, detail="Invalid highlight phonk formatType")
    from .highlight_phonk_preview import render_preview
    try:
        return render_preview(
            MEDIA_ROOT, audio_video_file_name=request.audioVideoFileName,
            audio_video_sha256=request.audioVideoSha256,
            start_seconds=request.startSeconds,
        )
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500, detail=f"H05 phonk preview failed: {type(error).__name__}"
        ) from error


class HighlightCosmeticFinishRequest(BaseModel):
    formatType: str
    sourceFileName: str
    sourceSha256: str
    outputFileName: str
    outputFps: int
    grainOpacity: float
    audioMode: str


@app.post("/api/v1/media/highlight/cosmetic-finish-preview")
def render_highlight_cosmetic_finish_preview(request: HighlightCosmeticFinishRequest):
    if request.formatType != "SOURCE89_H01_CORNER_GRAIN_FINISH_V1":
        raise HTTPException(status_code=400, detail="Unsupported cosmetic visual review format")
    from .highlight_cosmetic_finish import make_preview
    try:
        return make_preview(
            MEDIA_ROOT,
            source_file_name=request.sourceFileName,
            source_sha256=request.sourceSha256,
            output_file_name=request.outputFileName,
            output_fps=request.outputFps,
            grain_opacity=request.grainOpacity,
            audio_mode=request.audioMode,
        )
    except FileNotFoundError as ex:
        raise HTTPException(status_code=404, detail=str(ex)) from ex
    except ValueError as ex:
        raise HTTPException(status_code=409, detail=str(ex)) from ex
    except (OSError, subprocess.SubprocessError) as ex:
        raise HTTPException(status_code=500, detail=f"Visual finish failed: {type(ex).__name__}") from ex


@app.get("/api/v1/media/highlight/phonk-assets")
def inspect_highlight_phonk_assets():
    from .highlight_phonk_custom import list_phonk_assets
    try:
        return list_phonk_assets(MEDIA_ROOT)
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


class HighlightPhonkOverlayRequest(BaseModel):
    formatType: str
    sourceFileName: str
    sourceSha256: str
    phonkFileName: str
    phonkSha256: str
    outputFileName: str
    startSeconds: float = 0
    fightStartSeconds: float
    fightEndSeconds: float
    mixProfile: str = "BALANCED_R1"


@app.post("/api/v1/media/highlight/phonk-overlay-preview")
def render_highlight_phonk_overlay(request: HighlightPhonkOverlayRequest):
    if request.formatType != "AMV_PHONK_OVERLAY_PREVIEW_V1":
        raise HTTPException(status_code=400, detail="Invalid phonk overlay preview format")
    from .highlight_phonk_custom import render_phonk_overlay
    try:
        return render_phonk_overlay(
            MEDIA_ROOT,
            source_file_name=request.sourceFileName,
            source_sha256=request.sourceSha256,
            phonk_file_name=request.phonkFileName,
            phonk_sha256=request.phonkSha256,
            output_file_name=request.outputFileName,
            start_seconds=request.startSeconds,
            fight_start_seconds=request.fightStartSeconds,
            fight_end_seconds=request.fightEndSeconds,
            mix_profile=request.mixProfile,
        )
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(status_code=500, detail=f"Phonk overlay preview failed: {type(error).__name__}") from error


@app.get("/api/v1/media/meme/audio-list")
def inspect_meme_sound_assets():
    from .meme_audio_preview import list_meme_audio
    try:
        return list_meme_audio(MEDIA_ROOT)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


class MemeBatchFlatReleaseRequest(BaseModel):
    formatType: str
    batchName: str
    ownerApproved: bool
    files: list[dict]


@app.post("/api/v1/media/meme/batch-flat-replace")
def owner_approved_meme_batch_flat_release(request: MemeBatchFlatReleaseRequest):
    from .meme_batch_flat_archive import replace_batch_one_flat_audio
    if request.formatType != "ANIME_MEME_BATCH_FLAT_V1":
        raise HTTPException(status_code=400, detail="Invalid flat meme batch formatType")
    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type, source="PotentialMan Batch One",
        operation="replace-nested-owner-approved-batch-with-flat-audio-version",
    )
    try:
        result = replace_batch_one_flat_audio(
            MEDIA_ROOT, batch_name=request.batchName,
            owner_approved=request.ownerApproved, files=request.files,
        )
        complete_media_task(
            task_id, task_type, started_at,
            outputDirectory=result["releaseRelativeDirectory"],
            manifestSha256=result["manifestSha256"],
            releaseCount=result["releasedCount"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise HTTPException(
            status_code=500,
            detail=f"Flat meme batch release failed: {type(error).__name__}",
        ) from error


class MemeSoundPreviewRequest(BaseModel):
    formatType: str
    sourceFileName: str
    sourceSha256: str
    audioFileName: str
    audioSha256: str
    outputFileName: str
    startSeconds: float = 0.0
    alignmentMode: str = "MANUAL_START"


@app.post("/api/v1/media/meme/sound-preview")
def render_meme_sound_on_pilot(request: MemeSoundPreviewRequest):
    from .meme_audio_preview import render_meme_sound_preview
    if request.formatType != "ANIME_MEME_SOUND_PREVIEW":
        raise HTTPException(status_code=400, detail="Invalid sound pilot formatType")
    try:
        return render_meme_sound_preview(
            MEDIA_ROOT,
            source_file_name=request.sourceFileName,
            source_sha256=request.sourceSha256,
            audio_file_name=request.audioFileName,
            audio_sha256=request.audioSha256,
            output_file_name=request.outputFileName,
            start_seconds=request.startSeconds,
            alignment_mode=request.alignmentMode,
        )
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500, detail=f"Sound pilot failed: {type(error).__name__}"
        ) from error


# Review-only local Anime Moment Lab emblem animation demos.
# Uses the bundled, SHA-pinned approved emblem, no arbitrary paths or input.
# Owner-reviewed Neon Brush brand: immutable local preview set, no caller-controlled paths.
@app.post("/api/v1/media/aml-neon-brush-previews/render")
def render_aml_neon_brush_motion_previews():
    from .aml_neon_brush_preview import render_aml_neon_brush_previews
    try:
        return render_aml_neon_brush_previews(MEDIA_ROOT)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"AML neon brush preview render failed: {type(error).__name__}",
        ) from error


@app.post("/api/v1/media/aml-watermark-previews/render")
def render_aml_branding_motion_previews():
    from .aml_watermark_preview import render_aml_watermark_previews
    try:
        return render_aml_watermark_previews(MEDIA_ROOT)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"AML watermark preview render failed: {type(error).__name__}",
        ) from error


@app.post("/api/v1/media/render-meme-short")
def render_anime_meme_short(request: MemeRenderRequest):
    validate_output_name(request.outputName)
    return render_meme_short(
        request,
        resolve_source=resolve_creative_video_source,
        run_command=run_command,
        work_root=SOURCE_DIR,
        video_root=VIDEO_DIR,
        grade_filter=PICTURE_GRADE_FILTERS["PREMIUM_SDR_BOLD"],
    )


@app.post(
    "/api/v1/media/render-creative",
    response_model=CreativeRenderResponse
)
def render_creative(
    request: CreativeRenderRequest
):

    validate_output_name(
        request.outputName
    )

    if request.imageFramingPolicy not in {
        "FIT_BLUR",
        "COVER_CROP",
        "SCENE"
    }:
        raise HTTPException(
            status_code=400,
            detail=(
                "imageFramingPolicy must be FIT_BLUR, "
                "COVER_CROP, or SCENE"
            )
        )

    if request.videoFramingPolicy not in {
        "FIT_BLUR",
        "COVER_CROP",
        "SQUARE_CINEMA",
        "SCENE"
    }:
        raise HTTPException(
            status_code=400,
            detail=(
                "videoFramingPolicy must be FIT_BLUR, "
                "COVER_CROP, or SCENE"
            )
        )

    if request.outputFrameRate not in {"30", "24000/1001"}:
        raise HTTPException(
            status_code=400,
            detail="outputFrameRate must be 30 or 24000/1001"
        )

    render_profile = (request.renderProfile or "STANDARD_1080").strip().upper()
    render_profile_settings = _creative_render_profile_settings(render_profile)
    if request.recapSeriesTitle is not None or request.recapTotalParts is not None:
        if (
            request.recapSeriesTitle is None
            or request.recapTotalParts is None
            or request.recapPartNumber is None
            or request.recapPartNumber > request.recapTotalParts
        ):
            raise HTTPException(
                status_code=400,
                detail="New episode recap identity needs title, part and totalParts",
            )
    if (request.recapPartNumber is not None or request.channelBrand) and render_profile not in {
        "NATIVE_SQUARE_1080", "NATIVE_SQUARE_1080_CAS018"
    }:
        raise HTTPException(
            status_code=400,
            detail="Episode recap or Highlight channel branding requires a true native-square profile",
        )
    if request.channelBrand and request.recapPartNumber is not None:
        raise HTTPException(
            status_code=400,
            detail="For a recap use recapSeriesTitle / recapPartNumber; channelBrand is for standalone Highlights",
        )

    # Full-resolution watermark availability is a preflight, not a late
    # compositing-time surprise after expensive source scenes have rendered.
    owner_watermark_png = None
    if request.watermarkStyle == "AML_NEON_BRUSH_GLITCH":
        if render_profile != "NATIVE_SQUARE_1080_CAS018":
            raise HTTPException(
                status_code=400,
                detail="AML Neon Brush Glitch Shift requires native-square CAS018 1080",
            )
        if request.channelBrand or request.recapPartNumber is not None:
            raise HTTPException(
                status_code=400,
                detail="Do not combine old top-right brand with new Neon Brush image",
            )
        from .aml_neon_brush_production import resolve_approved_logo
        try:
            owner_watermark_png = resolve_approved_logo(MEDIA_ROOT)
        except ValueError as exception:
            raise HTTPException(status_code=409, detail=str(exception)) from exception
        if (VIDEO_DIR / request.outputName).exists():
            raise HTTPException(
                status_code=409,
                detail="Immutable branded output filename already exists",
            )


    sorted_scenes = sorted(
        request.scenes,
        key=lambda scene: scene.order
    )

    if render_profile == "PREMIUM_4K_CAS018":
        unsupported_4k_scene = next(
            (
                scene
                for scene in sorted_scenes
                if scene.type not in {"PLAY_SOURCE", "NARRATION_OVER_SOURCE"}
            ),
            None,
        )
        if unsupported_4k_scene is not None:
            raise HTTPException(
                status_code=400,
                detail=(
                    "PREMIUM_4K_CAS018 is currently bounded to moving "
                    "PLAY_SOURCE/NARRATION_OVER_SOURCE scenes; "
                    f"scene {unsupported_4k_scene.order} is "
                    f"{unsupported_4k_scene.type}"
                ),
            )

    if render_profile in {"NATIVE_SQUARE_1080", "NATIVE_SQUARE_1080_CAS018"}:
        # Legacy static FREEZE_FRAME / END paths still allocate portrait canvases.
        # Fail before a costly render rather than mixing 1:1 and 9:16 encodes.
        unsupported_square_scene = next(
            (
                scene
                for scene in sorted_scenes
                if scene.type not in {"PLAY_SOURCE", "NARRATION_OVER_SOURCE"}
            ),
            None,
        )
        if unsupported_square_scene is not None:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Native square production currently requires moving "
                    "PLAY_SOURCE/NARRATION_OVER_SOURCE scenes; "
                    f"scene {unsupported_square_scene.order} is "
                    f"{unsupported_square_scene.type}"
                ),
            )

    sorted_scenes = normalize_source_intervals(
        sorted_scenes,
        request.sourceUrl,
        caption_verified_request=request,
    )

    if request.diagnoseAudioHandoff and (
        len(sorted_scenes) > 4
        or any(scene.type != "PLAY_SOURCE" for scene in sorted_scenes)
        or sum(
            (scene.sourceEndTimeSeconds or 0)
            - (scene.sourceStartTimeSeconds or 0)
            for scene in sorted_scenes
        ) > 30
    ):
        raise HTTPException(
            status_code=400,
            detail="Audio handoff diagnostics require <=4 PLAY_SOURCE scenes totaling <=30 seconds",
        )

    for scene in sorted_scenes:
        validate_creative_scene(scene)
        if (
            render_profile in {"NATIVE_SQUARE_1080", "NATIVE_SQUARE_1080_CAS018"}
            and request.pictureGrade == "PREMIUM_SDR_BOLD"
            and scene.visual is not None
            and scene.visual.pictureGrade not in {None, "PREMIUM_SDR_BOLD"}
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Scene {scene.order} overrides the whole-film SDR BOLD "
                    "grade; remove per-scene visual.pictureGrade overrides"
                ),
            )

    scene_by_order = {scene.order: scene for scene in sorted_scenes}
    for scene in sorted_scenes:
        if scene.narrationVideoBeats:
            if request.videoFramingPolicy not in {"SCENE", "COVER_CROP"}:
                raise HTTPException(
                    status_code=400,
                    detail="Narration VIDEO montage requires SCENE or COVER_CROP framing policy",
                )
            if render_profile not in {"NATIVE_SQUARE_1080", "NATIVE_SQUARE_1080_CAS018"}:
                raise HTTPException(
                    status_code=400,
                    detail="Narration visual montage currently requires native-square 1080 render profile",
                )
            if any(
                edit.sceneOrder == scene.order for edit in request.videoShotEdits or []
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Use narrationVideoBeats or videoShotEdits, not both, in one scene",
                )
    reaction_insert_counts: dict[int, int] = {}
    for insert in request.videoReactionInserts or []:
        reaction_insert_counts[insert.sceneOrder] = (
            reaction_insert_counts.get(insert.sceneOrder, 0) + 1
        )
        if reaction_insert_counts[insert.sceneOrder] > (
            3 if request.amvStyle == "AMV_V3" else 1
        ):
            raise HTTPException(
                status_code=400,
                detail="Too many original-audio-preserving reaction edits in one scene",
            )
        if insert.transition is not None and request.amvStyle != "AMV_V3":
            raise HTTPException(
                status_code=400,
                detail="Animated reaction effects require explicit AMV_V3",
            )
        target = scene_by_order.get(insert.sceneOrder)
        if target is None:
            raise HTTPException(
                status_code=400,
                detail="Reaction insert references a nonexistent scene",
            )
        _validate_original_audio_reaction_insert(target, insert)

    requires_video_source = any(
        scene_requires_video_source(scene)
        for scene in sorted_scenes
    )

    if requires_video_source:
        missing_source_scene = next(
            (
                scene
                for scene in sorted_scenes
                if scene_requires_video_source(scene)
                and scene_video_source_reference(
                    scene,
                    request.sourceUrl,
                ) is None
            ),
            None,
        )
        if missing_source_scene is not None:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Scene {missing_source_scene.order} requires a video "
                    "source. Supply request.sourceUrl or "
                    "scene.visual.source for a VIDEO visual."
                )
            )

    task_type = "CREATIVE_RENDER"
    task_id, task_started_at = start_media_task(
        task_type,
        source=request.sourceUrl,
        outputName=request.outputName,
        sceneCount=len(sorted_scenes),
        requiresVideoSource=requires_video_source,
        outputFrameRate=request.outputFrameRate,
        narrationPlaybackRate=request.narrationPlaybackRate,
        renderProfile=render_profile,
        outputWidth=int(render_profile_settings["width"]),
        outputHeight=int(render_profile_settings["height"]),
    )

    job_id = str(uuid.uuid4())

    work_dir = Path(
        tempfile.mkdtemp(
            prefix=f"creative-{job_id}-",
            dir=str(SOURCE_DIR)
        )
    )

    try:
        source_files: dict[str, Path] = {}
        source_dialogue_cues_by_source: dict[
            str, List[TranscriptCue]
        ] = {}
        latest_source_timestamp_by_source: dict[str, float] = {}

        def source_context_for_scene(
            scene: CreativeScene,
        ) -> tuple[
            Optional[str],
            Optional[Path],
            List[TranscriptCue],
            Optional[List[SourceDialogueWord]],
        ]:
            source_reference = scene_video_source_reference(
                scene,
                request.sourceUrl,
            )
            if source_reference is None:
                return None, None, [], None

            if source_reference not in source_files:
                media_task_progress(
                    task_id,
                    task_type,
                    "RESOLVE_VIDEO_SOURCE",
                    sceneOrder=scene.order,
                    source=source_reference,
                )
                source_files[source_reference] = resolve_creative_video_source(
                    source_reference,
                    work_dir,
                )

            source_file = source_files[source_reference]
            aligned_words = source_dialogue_words_for_source(
                request,
                source_reference,
            )

            if aligned_words is not None:
                return source_reference, source_file, [], aligned_words

            if source_reference not in source_dialogue_cues_by_source:
                media_task_progress(
                    task_id,
                    task_type,
                    "LOAD_SOURCE_DIALOGUE_FALLBACK",
                    sceneOrder=scene.order,
                    source=source_reference,
                )
                source_dialogue_cues_by_source[source_reference] = (
                    load_source_dialogue_cues(
                        source_file,
                        work_dir,
                    )
                )

            return (
                source_reference,
                source_file,
                source_dialogue_cues_by_source[source_reference],
                None,
            )

        rendered_scene_paths = []

        for scene_index, scene in enumerate(sorted_scenes, start=1):
            media_task_progress(
                task_id,
                task_type,
                "RENDER_SCENE",
                sceneIndex=scene_index,
                sceneCount=len(sorted_scenes),
                sceneOrder=scene.order,
                sceneType=scene.type,
                durationSeconds=scene.durationSeconds,
                sourceStartTimeSeconds=scene.sourceStartTimeSeconds,
                sourceEndTimeSeconds=scene.sourceEndTimeSeconds,
            )

            scene_output = (
                work_dir /
                f"scene-{scene.order}.mp4"
            )

            scene_source_reference: Optional[str] = None
            scene_source_file: Optional[Path] = None
            scene_source_dialogue_cues: List[TranscriptCue] = []
            scene_aligned_source_dialogue_words: Optional[
                List[SourceDialogueWord]
            ] = None

            if scene_requires_video_source(scene):
                (
                    scene_source_reference,
                    scene_source_file,
                    scene_source_dialogue_cues,
                    scene_aligned_source_dialogue_words,
                ) = source_context_for_scene(scene)

            if scene.type == "PLAY_SOURCE":
                if scene_source_file is None:
                    raise HTTPException(
                        status_code=400,
                        detail="PLAY_SOURCE requires source video"
                    )

                render_play_source_scene(
                    scene_source_file,
                    scene,
                    scene_output,
                    work_dir,
                    request.videoFramingPolicy,
                    request.outputFrameRate,
                    scene_source_dialogue_cues,
                    scene_aligned_source_dialogue_words,
                    request.videoShotEdits,
                    scene_picture_grade(scene, request.pictureGrade),
                    render_profile,
                    request.videoReactionInserts,
                    request.sourceDialogueCaptionPreset,
                )

                if (
                    scene_source_reference is not None
                    and scene.sourceEndTimeSeconds is not None
                ):
                    latest_source_timestamp_by_source[
                        scene_source_reference
                    ] = scene.sourceEndTimeSeconds

            elif scene.type == "FREEZE_FRAME":
                if scene_source_file is None:
                    raise HTTPException(
                        status_code=400,
                        detail="FREEZE_FRAME requires source video"
                    )

                render_freeze_scene(
                    scene_source_file,
                    scene,
                    scene_output,
                    work_dir,
                    request.videoFramingPolicy,
                    request.outputFrameRate
                )

                if (
                    scene_source_reference is not None
                    and scene.freezeTimeSeconds is not None
                ):
                    latest_source_timestamp_by_source[
                        scene_source_reference
                    ] = scene.freezeTimeSeconds

            elif scene.type == "NARRATION":
                if (
                    scene.visual is not None
                    and scene.visual.type == "IMAGE"
                ):
                    narration_source_reference = None
                    narration_source_file = None
                else:
                    (
                        narration_source_reference,
                        narration_source_file,
                        _,
                        _,
                    ) = source_context_for_scene(scene)

                narration_background_timestamp = (
                    scene.freezeTimeSeconds
                    if scene.freezeTimeSeconds is not None
                    else latest_source_timestamp_by_source.get(
                        narration_source_reference or "",
                        0.0,
                    )
                )

                render_narration_scene(
                    narration_source_file,
                    scene,
                    scene_output,
                    narration_background_timestamp,
                    work_dir,
                    request.imageFramingPolicy,
                    request.videoFramingPolicy,
                    request.outputFrameRate,
                    scene_narration_playback_rate(
                        scene,
                        request.narrationPlaybackRate,
                    ),
                    request.narrationVoice,
                )

            elif scene.type == "NARRATION_OVER_SOURCE":
                if scene_source_file is None:
                    raise HTTPException(
                        status_code=400,
                        detail="NARRATION_OVER_SOURCE requires source video"
                    )

                render_narration_over_source_scene(
                    scene_source_file,
                    scene,
                    scene_output,
                    work_dir,
                    request.videoFramingPolicy,
                    request.outputFrameRate,
                    scene_narration_playback_rate(
                        scene,
                        request.narrationPlaybackRate,
                    ),
                    request.narrationVoice,
                    request.videoShotEdits,
                    scene_picture_grade(scene, request.pictureGrade),
                    render_profile,
                )

                if (
                    scene_source_reference is not None
                    and scene.sourceEndTimeSeconds is not None
                ):
                    latest_source_timestamp_by_source[
                        scene_source_reference
                    ] = scene.sourceEndTimeSeconds

            elif scene.type == "END":
                end_source_reference = scene_video_source_reference(
                    scene,
                    request.sourceUrl,
                )
                end_source_file = source_files.get(
                    end_source_reference or ""
                )
                if (
                    end_source_file is None
                    and end_source_reference is not None
                    and not (
                        scene.visual is not None
                        and scene.visual.type == "IMAGE"
                    )
                ):
                    (
                        _,
                        end_source_file,
                        _,
                        _,
                    ) = source_context_for_scene(scene)

                end_background_timestamp = (
                    scene.freezeTimeSeconds
                    if scene.freezeTimeSeconds is not None
                    else latest_source_timestamp_by_source.get(
                        end_source_reference or "",
                        0.0,
                    )
                )

                render_end_scene(
                    scene,
                    scene_output,
                    work_dir,
                    request.imageFramingPolicy,
                    end_source_file,
                    end_background_timestamp,
                    request.videoFramingPolicy,
                    request.outputFrameRate,
                    scene_narration_playback_rate(
                        scene,
                        request.narrationPlaybackRate,
                    ),
                    request.narrationVoice,
                )

            if not scene_output.exists():
                raise HTTPException(
                    status_code=500,
                    detail=(
                        f"Creative scene "
                        f"{scene.order} was not rendered"
                    )
                )

            rendered_scene_paths.append(scene_output)
            media_task_progress(
                task_id,
                task_type,
                "SCENE_RENDERED",
                sceneOrder=scene.order,
                sceneType=scene.type,
                renderedSceneCount=len(rendered_scene_paths),
                sceneCount=len(sorted_scenes),
            )

        if not rendered_scene_paths:
            raise HTTPException(
                status_code=400,
                detail="No creative scenes were rendered"
            )

        concat_file = (
            work_dir /
            "creative-concat.txt"
        )

        with concat_file.open(
            "w",
            encoding="utf-8"
        ) as file:
            for scene_path in rendered_scene_paths:
                file.write(
                    f"file '{scene_path.as_posix()}'\n"
                )

        output_file = (
            VIDEO_DIR /
            request.outputName
        )
        media_task_progress(
            task_id,
            task_type,
            "FINALIZE_VIDEO",
            outputName=request.outputName,
            renderedSceneCount=len(rendered_scene_paths),
            renderProfile=render_profile,
            outputWidth=int(render_profile_settings["width"]),
            outputHeight=int(render_profile_settings["height"]),
        )
        audio_overlays = prepare_audio_overlays(
            request.audioDesign,
            sorted_scenes,
            rendered_scene_paths,
            work_dir,
        )

        handoff_diagnostics = None
        if request.diagnoseAudioHandoff:
            handoff_diagnostics = {
                "sceneEncodes": [
                    {
                        "sceneOrder": sorted_scenes[i].order,
                        **_probe_creative_audio_handoff_stage(path),
                    }
                    for i, path in enumerate(rendered_scene_paths)
                ],
                "concatInput": _probe_creative_audio_handoff_stage(
                    concat_file, concat_input=True,
                ),
            }

        brand_ass = None
        if request.recapPartNumber is not None:
            from .recap_branding import (
                render_recap_brand_ass,
                render_episode_recap_brand_ass,
            )
            if request.recapSeriesTitle is not None:
                brand_ass = render_episode_recap_brand_ass(
                    request.recapPartNumber,
                    request.recapTotalParts,
                    request.recapSeriesTitle,
                    work_dir / "recap-branding.ass",
                    include_center_ident=request.recapShowCenterIdent,
                )
            else:
                # Preserve completed Source119's previous visual template.
                brand_ass = render_recap_brand_ass(
                    request.recapPartNumber,
                    work_dir / "recap-branding.ass",
                )
        elif request.channelBrand:
            from .recap_branding import render_highlight_brand_ass
            brand_ass = render_highlight_brand_ass(
                work_dir / "highlight-branding.ass",
            )
        # Branded master is assembled privately first, then only promoted to
        # the Windows generated/videos tree after approved image compositing.
        # This prevents an unbranded incomplete MP4 from being mistaken for
        # the requested owner-approved Glitch Shift result.
        mastered_path = (
            work_dir / "pre-logo-master.mp4"
            if owner_watermark_png is not None
            else output_file
        )
        finalize_creative_video(
            concat_file,
            mastered_path,
            audio_overlays,
            brand_ass=brand_ass,
            render_profile=render_profile,
        )
        if owner_watermark_png is not None:
            from .aml_neon_brush_production import apply_glitch_shift_watermark
            if get_audio_duration(mastered_path) < 9.1:
                raise HTTPException(
                    status_code=400,
                    detail="4-second watermark at 5-9s requires >=9.1s video",
                )
            completed_branded_path = work_dir / "owner-logo-branded-master.mp4"
            apply_glitch_shift_watermark(
                mastered_path,
                completed_branded_path,
                owner_watermark_png,
                work_dir,
                request.outputFrameRate,
                run_command,
            )
            os.replace(completed_branded_path, output_file)

        if handoff_diagnostics is not None:
            handoff_diagnostics["finalMaster"] = (
                _probe_creative_audio_handoff_stage(output_file)
            )

        duration_seconds = get_duration(
            output_file
        )

        response = CreativeRenderResponse(
            filePath=(
                f"generated/videos/"
                f"{request.outputName}"
            ),
            durationSeconds=duration_seconds,
            audioHandoffDiagnostics=handoff_diagnostics,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            outputName=request.outputName,
            durationSeconds=duration_seconds,
            renderedSceneCount=len(rendered_scene_paths),
        )
        return response

    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        # Kokoro is cached during this render so multiple narration scenes do
        # not reload the model. Once the video job is over, drop those cached
        # model references before the next request starts WhisperX processing.
        release_tts_resources()

        shutil.rmtree(
            work_dir,
            ignore_errors=True
        )



# ---------------------------------------------------------------------------
# Publication-ready local export. Never called automatically when a render
# completes: the model-led QA gate must first approve the exact revision.
# ---------------------------------------------------------------------------
from .final_short_promotion import PromoteFinalShortRequest, promote_final_short
from .final_short_promotion import (
    PromoteSource119DirectReviewRequest,
    promote_reviewed_source119_direct_render,
    PromoteSource119V57DirectReviewRequest,
    promote_reviewed_source119_v57_direct_render,
    PromoteSource119UroV1DirectReviewRequest,
    PromoteSource119UroV3DirectReviewRequest,
    PromoteSource119UroV4DirectReviewRequest,
    promote_reviewed_source119_uro_v1_direct_render,
    promote_reviewed_source119_uro_v3_direct_render,
    promote_reviewed_source119_uro_v4_direct_render,
)


@app.post("/api/v1/media/final-short/promote")
def promote_qa_approved_final_short(request: PromoteFinalShortRequest):
    """Copy the approved source render into generated/final, never upload to YouTube."""
    return promote_final_short(request, VIDEO_DIR, MEDIA_ROOT / "final")

# Owner-approved JJK S02E02 five-Highlight local final export; copy-only.
# Source manifests were rendered through GitHub controls, not DB media jobs.
@app.post("/api/v1/media/final-short/promote-source87-episode2-highlights")
def promote_owner_approved_source87_episode2_highlights():
    from .episode2_highlights_final import promote_source87_episode2_highlights

    task_type = "VISUAL_FINISH_MASTER"
    task_id, started_at = start_media_task(
        task_type,
        source="source87-jjk-s02e02-highlights",
        operation="promote-five-sha-verified-owner-approved-highlights-copy-only",
    )
    try:
        result = promote_source87_episode2_highlights(VIDEO_DIR, MEDIA_ROOT)
        complete_media_task(
            task_id, task_type, started_at,
            finalDirectory=result["finalDirectory"],
            count=result["count"],
            finalManifestSha256=result["finalManifestSha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        if isinstance(error, FileNotFoundError):
            raise HTTPException(status_code=404, detail=str(error)) from error
        if isinstance(error, ValueError):
            raise HTTPException(status_code=409, detail=str(error)) from error
        raise


@app.post("/api/v1/media/final-short/promote-source119-reviewed")
def promote_qa_approved_source119_direct_review(
    request: PromoteSource119DirectReviewRequest,
):
    """Explicit source119 direct-render provenance; do not fake media job IDs."""
    return promote_reviewed_source119_direct_render(
        request, VIDEO_DIR, MEDIA_ROOT / "final"
    )

@app.post("/api/v1/media/final-short/promote-source119-v57")
def promote_qa_approved_source119_v57_direct_review(
    request: PromoteSource119V57DirectReviewRequest,
):
    """Only exact SHA-reviewed source119 v5.7; no fake DB job or YouTube write."""
    return promote_reviewed_source119_v57_direct_render(
        request, VIDEO_DIR, MEDIA_ROOT / "final"
    )


@app.post("/api/v1/media/final-short/promote-source119-uro-v3")
def promote_qa_approved_source119_uro_v3_direct_review(
    request: PromoteSource119UroV3DirectReviewRequest,
):
    """Promote ONLY exact SHA-reviewed Uro v3, never old v1 or YouTube."""
    return promote_reviewed_source119_uro_v3_direct_render(
        request, VIDEO_DIR, MEDIA_ROOT / "final"
    )

@app.post("/api/v1/media/final-short/promote-source119-uro-v4")
def promote_qa_approved_source119_uro_v4_direct_review(
    request: PromoteSource119UroV4DirectReviewRequest,
):
    """Promote only the SHA-matched Uro v4 one-revision QA pass, never YouTube."""
    return promote_reviewed_source119_uro_v4_direct_render(
        request, VIDEO_DIR, MEDIA_ROOT / "final"
    )


@app.post("/api/v1/media/final-short/promote-source119-uro-v1")
def promote_qa_approved_source119_uro_v1_direct_review(
    request: PromoteSource119UroV1DirectReviewRequest,
):
    """Hash/QA-pinned Uro production Short final local copy; never YouTube."""
    return promote_reviewed_source119_uro_v1_direct_render(
        request, VIDEO_DIR, MEDIA_ROOT / "final"
    )




# ---------------------------------------------------------------------------
# Bounded, original stickman proof-of-concept. Deliberately separate from
# anime ingestion, queue, recap/highlight rendering and publication.
# No caller-supplied paths, script, code, URL or output filename.
# ---------------------------------------------------------------------------
@app.post("/api/v1/media/stickman-v0/render")
def render_local_stickman_v0():
    from .stickman_preview import render_stickman_preview

    task_type = "STICKMAN_V0_PREVIEW"
    task_id, started_at = start_media_task(task_type, subject="two-minute-rule")
    try:
        response = render_stickman_preview(VIDEO_DIR)
        complete_media_task(
            task_id, task_type, started_at,
            status=response["status"],
            outputName="stickman-two-minute-rule-vertical-worker-v1.mp4",
            fullSha256=response["sha256"],
            durationSeconds=response["durationSeconds"],
        )
        return response
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        raise


# ---------------------------------------------------------------------------
# Original Stickman Zombie V1 experiment. Separate from anime, Shorts queue,
# source clips and external publishing. No user-supplied paths or commands.
# ---------------------------------------------------------------------------
@app.post("/api/v1/media/stickman-zombie-v1/render")
def render_stickman_zombie_v1():
    from .stickman_zombie import render

    kind="STICKMAN_ZOMBIE_KOKORO_V1"
    task_id, started_at=start_media_task(kind, subject="zombie-phone-survival")
    try:
        result=render(VIDEO_DIR)
        complete_media_task(
            task_id,kind,started_at,status=result["status"],
            outputName="stickman-zombie-survival-kokoro-cinematic-v1.mp4",
            durationSeconds=result["durationSeconds"],
            sizeBytes=result["sizeBytes"],fullSha256=result["sha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id,kind,started_at,error)
        raise


@app.post("/api/v1/media/stickman-zombie-v2/master-audio")
def master_local_stickman_zombie_v2():
    from .stickman_zombie import master_audio

    kind="STICKMAN_ZOMBIE_V2_AUDIO_MASTER"
    task_id, started_at=start_media_task(kind, source="zombie-kokoro-v1")
    try:
        result=master_audio(VIDEO_DIR)
        complete_media_task(
            task_id,kind,started_at,
            status=result["status"],
            outputName="stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4",
            durationSeconds=result["durationSeconds"],
            fullSha256=result["sha256"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id,kind,started_at,error)
        raise


# ---------------------------------------------------------------------------
# Fixed original stickman whiteboard comic V3. Isolated from episode AI,
# pre-processing, serialized anime queue, and all publication endpoints.
# ---------------------------------------------------------------------------
@app.post("/api/v1/media/stickman-comic-v3/render")
def render_local_whiteboard_stickman_comic_v3():
    from .stickman_comic_v3 import render

    kind="STICKMAN_WHITEBOARD_COMIC_V3"
    task_id,started=start_media_task(kind,subject="zombie-phone-survival-original")
    try:
        answer=render(VIDEO_DIR)
        complete_media_task(
            task_id,kind,started,status=answer["status"],
            outputName="stickman-zombie-whiteboard-comic-action-v3.mp4",
            durationSeconds=answer["durationSeconds"],
            fullSha256=answer["sha256"],ttsEngine=answer["ttsEngine"],
        )
        return answer
    except Exception as error:
        fail_media_task(task_id,kind,started,error)
        raise


# ---------------------------------------------------------------------------
# Immutable V4 original hand-inked whiteboard Short; fixed route with no
# path, user script, external media, anime queue or YouTube side effects.
# ---------------------------------------------------------------------------
@app.post("/api/v1/media/stickman-comic-v4/render")
def render_local_whiteboard_stickman_comic_v4():
    from .stickman_comic_v4 import render

    task_type="STICKMAN_WHITEBOARD_EXPRESSIVE_V4"
    task_id,started=start_media_task(task_type,subject="zombie-phone-expressive-v4")
    try:
        result=render(VIDEO_DIR)
        complete_media_task(
            task_id,task_type,started,status=result["status"],
            outputName="stickman-zombie-whiteboard-expressive-comic-v4.mp4",
            fullSha256=result["sha256"],
            durationSeconds=result["durationSeconds"],
        )
        return result
    except Exception as exc:
        fail_media_task(task_id,task_type,started,exc)
        raise


# ---------------------------------------------------------------------------
# Independent original SVG stickman still renderer, not anime production.
# Exactly one fixed 1080x1920 vector-art benchmark, zero caller options.
# ---------------------------------------------------------------------------
@app.post("/api/v1/media/stickman-run-reference/render")
def render_local_stickman_run_reference():
    from .stickman_static_proxy import call_stickman

    task_type = "STICKMAN_RUN_STATIC_SVG"
    task_id, started_at = start_media_task(task_type, subject="RUN zombie vector artwork")
    try:
        result = call_stickman("render")
        complete_media_task(
            task_id, task_type, started_at, status=result["status"],
            outputName="stickman-run-reference-svg-benchmark-v1.png",
            fullSha256=result["sha256"],
            width=result["width"], height=result["height"],
            sizeBytes=result["sizeBytes"],
            poseRigComplete=False,
        )
        return result
    except Exception as error:
        fail_media_task(task_id, task_type, started_at, error)
        raise


@app.get("/api/v1/media/stickman-run-reference/inspect")
def inspect_local_stickman_run_reference():
    from .stickman_static_proxy import call_stickman
    return call_stickman("inspect")


@app.get("/api/v1/media/stickman-run-reference/preview")
def preview_local_stickman_run_reference():
    from .stickman_static_proxy import call_stickman
    return call_stickman("preview")


# ---------------------------------------------------------------------------
# Isolated, original SVG layered-hero art pose review: STILL PNGs ONLY.
# Existing anime media queue / YouTube publication remain unchanged.
# ---------------------------------------------------------------------------
@app.post("/api/v1/media/stickman-hero-art/render")
def render_local_stickman_layered_hero_art():
    from .stickman_pose_proxy import call_hero_pose

    kind = "STICKMAN_ORIGINAL_ART_POSES_DRAFT"
    task_id, started = start_media_task(kind, subject="neutral-hero-multi-story-draft-0.2")
    try:
        result = call_hero_pose("render")
        complete_media_task(
            task_id, kind, started, status=result["status"],
            outputName="stickman-neutral-hero-pose-sheet-v0-2.png",
            count=result["count"], poseRigComplete=False,
        )
        return result
    except Exception as error:
        fail_media_task(task_id, kind, started, error)
        raise


@app.get("/api/v1/media/stickman-hero-art/inspect")
def inspect_local_stickman_layered_hero_art():
    from .stickman_pose_proxy import call_hero_pose
    return call_hero_pose("inspect")


@app.get("/api/v1/media/stickman-hero-art/preview-run")
def preview_local_stickman_layered_hero_run():
    from .stickman_pose_proxy import call_hero_pose
    return call_hero_pose("preview-run")


@app.get("/api/v1/media/stickman-hero-art/preview-throw")
def preview_local_stickman_layered_hero_throw():
    from .stickman_pose_proxy import call_hero_pose
    return call_hero_pose("preview-throw")


@app.get("/api/v1/media/stickman-hero-art/preview-bus")
def preview_local_stickman_layered_hero_bus():
    from .stickman_pose_proxy import call_hero_pose
    return call_hero_pose("preview-bus")


@app.get("/api/v1/media/stickman-hero-art/preview-sheet")
def preview_local_stickman_layered_hero_sheet():
    from .stickman_pose_proxy import call_hero_pose
    return call_hero_pose("preview-sheet")


# Fixed, original six-second articulated stickman chase MOVEMENT ONLY benchmark.
# No arbitrary caller paths, uploaded media, scripts, model inference or YouTube actions.
@app.post("/api/v1/media/stickman-motion-test-v1/render")
def render_local_stickman_motion_test_v1():
    from .stickman_motion_benchmark import render

    kind = "STICKMAN_MOTION_TEST_V1"
    task_id, started = start_media_task(kind, subject="short-six-second-articulated-zombie-chase")
    try:
        result = render(VIDEO_DIR)
        complete_media_task(
            task_id, kind, started, status=result["status"],
            outputName="stickman-zombie-chase-local-motion-v1.mp4",
            fullSha256=result["sha256"],
            durationSeconds=result["durationSeconds"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id, kind, started, error)
        raise


# Original full-resolution SVG geometry frame-by-frame animation experiment.
# Fixed empty request; independent of anime scripts, media queue and publication.
@app.post("/api/v1/media/stickman-svg-motion-v1/render")
def render_local_stickman_svg_motion_v1():
    from .stickman_svg_motion_v1 import render

    kind="STICKMAN_SVG_MOTION_V1"
    task_id, started=start_media_task(kind,subject="resvg-4sec-pure-vector-hero-and-zombie")
    try:
        result=render(VIDEO_DIR)
        complete_media_task(
            task_id,kind,started,status=result["status"],
            outputName="stickman-svg-vector-chase-v1.mp4",
            fullSha256=result["sha256"],
            durationSeconds=result["durationSeconds"],
        )
        return result
    except Exception as error:
        fail_media_task(task_id,kind,started,error)
        raise

@app.get("/api/v1/media/stickman-svg-motion-v1/preview")
def preview_local_stickman_svg_motion_v1():
    from .stickman_svg_motion_v1 import inspect_preview
    return inspect_preview()


# Original Stickman Film01 mirror acting benchmark — 8sec only.
# Does NOT create the full 120sec film or approve YouTube publication.
@app.post("/api/v1/media/stickman-film01/mirror-acting-v1/render")
def render_stickman_film01_mirror_acting_v1():
    from .stickman_film01_mirror_benchmark import render
    kind = "STICKMAN_FILM01_MIRROR_ACTING_BENCHMARK_V1"
    task_id, started = start_media_task(kind, subject="original-film01-mirror-acting-8sec")
    try:
        result = render(VIDEO_DIR)
        complete_media_task(
            task_id, kind, started, status=result["status"],
            outputName="stickman-film01-mirror-acting-benchmark-v1.mp4",
            fullSha256=result["sha256"],
            durationSeconds=result["durationSeconds"]
        )
        return result
    except Exception as error:
        fail_media_task(task_id, kind, started, error)
        raise


@app.get("/api/v1/media/stickman-film01/mirror-acting-v1/preview")
def preview_stickman_film01_mirror_acting_v1():
    from .stickman_film01_mirror_benchmark import preview
    return preview()


# Film01 hybrid-premium V2: ONE fixed original SVG vector base -> CPU composite PNG.
# Never invoke H264/video, no arbitrary paths, paid inference or user asset.
@app.post("/api/v1/media/stickman-film01/premium-reference-still-v2/render")
def render_stickman_film01_premium_reference_still_v2():
    from .stickman_film01_premium_reference_still_v2 import render
    kind="STICKMAN_FILM01_PREMIUM_REFERENCE_STILL_V2"
    task_id,started=start_media_task(kind,subject="original-film01-premium-cinematic-still-v2")
    try:
        result=render(IMAGE_DIR)
        complete_media_task(task_id,kind,started,status=result["status"],
                            outputName="stickman-film01-premium-reference-still-v2.png",
                            fullSha256=result["pngSha256"],durationSeconds=0)
        return result
    except Exception as error:
        fail_media_task(task_id,kind,started,error)
        raise


@app.get("/api/v1/media/stickman-film01/premium-reference-still-v2/inspect")
def inspect_stickman_film01_premium_reference_still_v2():
    from .stickman_film01_premium_reference_still_v2 import inspect
    return inspect(IMAGE_DIR)


@app.get("/api/v1/media/stickman-film01/premium-reference-still-v2/preview")
def preview_stickman_film01_premium_reference_still_v2():
    from .stickman_film01_premium_reference_still_v2 import preview
    return preview(IMAGE_DIR)


# User-approved look gate: render ONE original native SVG PNG, NEVER video.
@app.post("/api/v1/media/stickman-film01/premium-reference-still-v1/render")
def render_stickman_film01_premium_reference_still_v1():
    from .stickman_film01_premium_reference_still import render
    kind = "STICKMAN_FILM01_PREMIUM_REFERENCE_STILL_V1"
    task_id, started = start_media_task(kind, subject="original-film01-reference-art-single-frame")
    try:
        result = render(VIDEO_DIR.parent / "images")
        complete_media_task(task_id, kind, started, status=result["status"],
                            outputName="stickman-film01-premium-reference-still-v1.png",
                            fullSha256=result["pngSha256"], durationSeconds=0)
        return result
    except Exception as error:
        fail_media_task(task_id, kind, started, error)
        raise


@app.get("/api/v1/media/stickman-film01/premium-reference-still-v1/inspect")
def inspect_stickman_film01_premium_reference_still_v1():
    from .stickman_film01_premium_reference_still import inspect
    return inspect(VIDEO_DIR.parent / "images")


@app.get("/api/v1/media/stickman-film01/premium-reference-still-v1/preview")
def preview_stickman_film01_premium_reference_still_v1():
    from .stickman_film01_premium_reference_still import preview
    return preview()


# Fixed POC only. Original premium 2.5D SVG frames, local H264; no film publication.
@app.post("/api/v1/media/stickman-film01/premium-v1/render")
def render_stickman_film01_premium_v1():
    from .stickman_film01_premium_motion import render
    kind = "STICKMAN_FILM01_PREMIUM_SVG_POC_V1"
    task_id, started = start_media_task(kind, subject="original-film01-premium-mirror-motion-4sec")
    try:
        result = render(VIDEO_DIR)
        complete_media_task(task_id, kind, started, status=result["status"],
                            outputName="stickman-film01-premium-mirror-motion-v1.mp4",
                            fullSha256=result["sha256"], durationSeconds=result["durationSeconds"])
        return result
    except Exception as error:
        fail_media_task(task_id, kind, started, error)
        raise


@app.get("/api/v1/media/stickman-film01/premium-v1/preview")
def preview_stickman_film01_premium_v1():
    from .stickman_film01_premium_motion import preview
    return preview()


# Fishing source-candidate library: extracts immutable RAW post-hook review clips
# from precisely pinned JJK S02E01–E05 sources into Windows generated bind mount.
# It does not edit previous Shorts, add music or create public-ready final videos.
@app.post("/api/v1/media/fishing/scene-bank")
def export_fishing_episode_scene_bank(payload: dict = Body(...)):
    from .fishing_scene_bank import export_episode

    episode = payload.get("episode")
    try:
        return export_episode(MEDIA_ROOT, LOCAL_MEDIA_ROOT, payload, episode)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except subprocess.CalledProcessError as error:
        raise HTTPException(
            status_code=500,
            detail="Fishing source clip extraction failed during FFmpeg processing",
        ) from error


# Fishing supplemental micro-action material. Only the manifest-whitelisted
# JJK Season 2 source windows are allowed; existing Fishing pickups are immutable.
@app.post("/api/v1/media/fishing/action-pickups")
def export_fishing_action_pickups(payload: dict = Body(...)):
    from .fishing_action_pickups import export_action_episode

    try:
        return export_action_episode(MEDIA_ROOT, LOCAL_MEDIA_ROOT, payload, payload.get("episode"))
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except subprocess.CalledProcessError as error:
        raise HTTPException(
            status_code=500,
            detail="Fishing supplemental source action extraction failed",
        ) from error


# Fishing: inspect existing owner-supplied hook footage under the host generated
# and local-media hook folders. No moving, downloading or editing source videos.
@app.get("/api/v1/media/fishing/hooks")
def list_fishing_hook_videos():
    from .fishing_hooks import inventory
    return inventory(MEDIA_ROOT, LOCAL_MEDIA_ROOT)


@app.post("/api/v1/media/fishing/hooks/preview")
def preview_fishing_hook_video(payload: dict = Body(...)):
    from .fishing_hooks import preview
    try:
        return preview(MEDIA_ROOT, LOCAL_MEDIA_ROOT, payload)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except subprocess.CalledProcessError as error:
        raise HTTPException(status_code=500, detail="Hook source frame extraction failed") from error



# Exact-folder Episode 03 reference-image inspection / hash-safe local rename.
@app.get("/api/v1/media/derpy-episode03/references/page/{page_index}")
def derpy_episode03_reference_page(page_index: int):
    from .derpy_episode03_references import page
    try:
        return page(MEDIA_ROOT, page_index)
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/media/derpy-episode03/references/rename")
def derpy_episode03_reference_rename(payload: dict = Body(...)):
    from .derpy_episode03_references import rename
    if set(payload) != {"files"}:
        raise HTTPException(status_code=400, detail="Expected only files list")
    try:
        return rename(MEDIA_ROOT, payload["files"])
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc



# EP003 Batch 1/2: fixed-folder audit and hash-guarded filename repair.
@app.get("/api/v1/media/derpy-episode03/batches/summary")
def derpy_episode03_batches_summary():
    from .derpy_episode03_batches import summary
    try:
        return summary(MEDIA_ROOT)
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/media/derpy-episode03/batches/{batch}/page/{page_index}")
def derpy_episode03_batch_page(batch: int, page_index: int):
    from .derpy_episode03_batches import page
    try:
        return page(MEDIA_ROOT, batch, page_index)
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/media/derpy-episode03/batches/{batch}/detail/{image_index}")
def derpy_episode03_batch_detail(batch: int, image_index: int):
    from .derpy_episode03_batches import detail
    try:
        return detail(MEDIA_ROOT, batch, image_index)
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/media/derpy-episode03/batches/{batch}/rename")
def derpy_episode03_batch_rename(batch: int, payload: dict = Body(...)):
    from .derpy_episode03_batches import rename
    if set(payload) != {"files"}:
        raise HTTPException(status_code=400, detail="Expected only files array")
    try:
        return rename(MEDIA_ROOT, batch, payload["files"])
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/media/derpy-episode03/batches/2/promote-approved")
def derpy_episode03_batch2_promote_approved(payload: dict = Body(...)):
    from .derpy_episode03_batches import promote_approved_replacements
    if set(payload) != {"files"}:
        raise HTTPException(status_code=400, detail="Expected only files array")
    try:
        return promote_approved_replacements(MEDIA_ROOT, payload["files"])
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
