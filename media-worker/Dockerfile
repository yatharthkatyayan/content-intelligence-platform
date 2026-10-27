FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ffmpeg \
        ca-certificates \
        curl \
        unzip \
        espeak-ng \
        libespeak1 \
        fonts-dejavu \
        fonts-montserrat \
        libsndfile1 \
        libgomp1 \
        libcairo2 \
    && rm -rf /var/lib/apt/lists/*

# Install Deno for yt-dlp YouTube JavaScript challenges.
# yt-dlp currently recommends Deno as its JavaScript runtime.
RUN curl -fsSL https://deno.land/install.sh | sh \
    && ln -s /root/.deno/bin/deno /usr/local/bin/deno

# Install yt-dlp and retain downloaded Python packages in the
# BuildKit pip cache so future image rebuilds don't re-download them.
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install \
        --timeout 1000 \
        --retries 10 \
        --upgrade \
        "yt-dlp[default]" \
        yt-dlp-ejs

WORKDIR /app

# Keep requirements separate from application source.
# Changes under app/ therefore do not invalidate heavy dependency layers.
COPY requirements.txt .

# Install CPU-only PyTorch explicitly.
#
# WhisperX requires the PyTorch 2.8 family, but the normal PyPI Linux
# package can pull very large CUDA/NVIDIA dependencies.
# This media worker currently runs inference on CPU, so use the official
# PyTorch CPU wheel repository instead.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install \
        --timeout 1000 \
        --retries 10 \
        --index-url https://download.pytorch.org/whl/cpu \
        "torch==2.8.0+cpu" \
        "torchvision==0.23.0+cpu" \
        "torchaudio==2.8.0+cpu"

# Install all remaining media-worker dependencies.
#
# Because CPU-only Torch is already installed, WhisperX should reuse it
# instead of installing the CUDA/NVIDIA PyTorch stack.
#
# The BuildKit pip cache also preserves downloaded packages between
# rebuilds if this installation layer ever needs to run again.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install \
        --timeout 1000 \
        --retries 10 \
        -r requirements.txt

# Kokoro uses spaCy for English text processing.
# Install the model at image build time so production rendering does not
# download it at runtime.
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m spacy download en_core_web_sm

# Prefetch the anime face detector model into the image.
#
# Do not put the model directory behind a BuildKit cache mount here.
# We want the model files included in the final image so the worker does
# not need to download them when processing a Short.
RUN python -c "from anime_face_detector import create_detector; create_detector('yolov3', device='cpu', flip_test=False)"

# Application code is copied only after all heavy dependencies and model
# setup. Normal source/test changes therefore keep those layers cached.
# AMV V2 caption font (SIL OFL 1.1) is pinned to the official Google
# Fonts release; instantiate a real static Bold face so PIL text widths and
# FFmpeg/libass fontconfig rendering use exactly the same 700-weight outlines.
# Build after the large inference dependencies to keep those cached.
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install --no-deps "fonttools==4.60.1" \
    && mkdir -p /usr/local/share/fonts/truetype/fredoka \
    && curl --fail --location --silent --show-error --retry 3 \
        'https://raw.githubusercontent.com/google/fonts/eda3fe521878f70de0e2d91fd6d800f93f8c4758/ofl/fredoka/Fredoka%5Bwdth%2Cwght%5D.ttf' \
        --output /tmp/Fredoka-variable.ttf \
    && python -m fontTools.varLib.instancer \
        /tmp/Fredoka-variable.ttf wdth=100 wght=700 \
        --output=/usr/local/share/fonts/truetype/fredoka/Fredoka-Bold.ttf \
    && fc-cache -f \
    && fc-match -f '%{file}' 'Fredoka:style=Bold' | grep -F 'Fredoka-Bold.ttf' \
    && rm /tmp/Fredoka-variable.ttf

COPY app ./app
# Ship owner's SHA-pinned original high-detail arrow for opt-in layered video.
COPY assets ./assets
# Validate all shipped Python modules before replacing a running Windows worker.
# Prevent import-time syntax errors from passing subset-only unit checks.
RUN python -m compileall -q app
COPY gpu-esrgan-anime6b-full-video.py /app/gpu-esrgan-anime6b-full-video.py

RUN mkdir -p \
    /app/generated/media \
    /app/generated/videos \
    /app/analysis-proxy

EXPOSE 8090

CMD ["uvicorn", "app.application:app", "--host", "0.0.0.0", "--port", "8090"]
