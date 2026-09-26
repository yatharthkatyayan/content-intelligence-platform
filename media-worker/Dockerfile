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
        libsndfile1 \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install Deno for yt-dlp YouTube JavaScript challenges.
# yt-dlp currently recommends Deno as its JavaScript runtime.
RUN curl -fsSL https://deno.land/install.sh | sh \
    && ln -s /root/.deno/bin/deno /usr/local/bin/deno

# Install yt-dlp together with its default dependencies,
# including the yt-dlp-ejs challenge solver package.
RUN python -m pip install --no-cache-dir --upgrade \
    "yt-dlp[default]" \
    yt-dlp-ejs

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

RUN mkdir -p /app/generated/media \
    /app/generated/videos

EXPOSE 8090

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8090"]