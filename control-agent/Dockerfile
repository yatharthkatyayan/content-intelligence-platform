FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        openssh-client \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY app.py /app/app.py
COPY test_app.py /app/test_app.py

RUN mkdir -p \
    /app/state \
    /app/cloud-artifacts \
    /app/analysis-proxy \
    /app/ssh

CMD ["python", "-u", "/app/app.py"]
