FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --timeout 300 --retries 5 -r requirements.txt

COPY app.py /app/app.py
COPY test_app.py /app/test_app.py

EXPOSE 8092

CMD ["python", "-u", "/app/app.py"]
