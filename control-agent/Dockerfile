# Use a stable Debian release rather than the moving python:3.12-slim
# (Trixie) apt indexes. The October 27 Windows updater hit repeated CDN
# timeouts/404 for trixie/main amd64 Packages before any project code ran.
FROM python:3.12-slim-bookworm

# Do not wait indefinitely on a flaky Debian mirror. HTTPS avoids some
# transparent HTTP-proxy stale cache responses; bounded retries/timeouts make
# network failures actionable without changing the required SSH tooling.
RUN set -eux; \
    sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources; \
    rm -rf /var/lib/apt/lists/*; \
    apt-get -o Acquire::Retries=3 -o Acquire::https::Timeout=35 update; \
    apt-get -o Acquire::Retries=3 -o Acquire::https::Timeout=35 install -y --no-install-recommends \
        openssh-client \
        ca-certificates; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY app.py /app/app.py
COPY gpu_esrgan_trial.py /app/gpu_esrgan_trial.py
COPY gpu_anime6b_fullshort.py /app/gpu_anime6b_fullshort.py
COPY whisperx_recovery.py /app/whisperx_recovery.py
COPY whisperx_episode_job.py /app/whisperx_episode_job.py
COPY whisperx_scoped_repair.py /app/whisperx_scoped_repair.py
COPY subdl_caption_probe.py /app/subdl_caption_probe.py
COPY test_app.py /app/test_app.py
COPY test_subdl_caption_probe.py /app/test_subdl_caption_probe.py
COPY test_local_jjk_cc_inspection.py /app/test_local_jjk_cc_inspection.py
COPY test_gpu_esrgan_trial.py /app/test_gpu_esrgan_trial.py
COPY test_gpu_anime6b_fullshort.py /app/test_gpu_anime6b_fullshort.py
COPY test_whisperx_recovery.py /app/test_whisperx_recovery.py
COPY test_whisperx_episode_job.py /app/test_whisperx_episode_job.py
COPY test_whisperx_scoped_repair.py /app/test_whisperx_scoped_repair.py

RUN mkdir -p \
    /app/state \
    /app/cloud-artifacts \
    /app/analysis-proxy \
    /app/ssh

CMD ["python", "-u", "/app/app.py"]
