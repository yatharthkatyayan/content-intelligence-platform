FROM python:3.12-slim

WORKDIR /app

COPY app.py /app/app.py
COPY test_app.py /app/test_app.py

RUN mkdir -p /app/state

CMD ["python", "-u", "/app/app.py"]
