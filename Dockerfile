FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HMI_TRANSCRIBER_DATA_ROOT=/data \
    HMI_TRANSCRIBER_WORKSPACE_ROOT=/data/workspace \
    HMI_TRANSCRIBER_MODEL_STORAGE_PATH=/data/models \
    HMI_TRANSCRIBER_TEMP_ROOT=/data/temp \
    HMI_TRANSCRIBER_MODEL_SUBDIR=ARK-ASR-3B \
    HMI_TRANSCRIBER_OFFLINE_MODE=true \
    HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER=ark-asr-transformers \
    HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME=AutoArk-AI/ARK-ASR-3B \
    HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH=/data/models/ARK-ASR-3B \
    HMI_TRANSCRIBER_DEFAULT_ASR_DEVICE=cpu \
    HMI_TRANSCRIBER_DEFAULT_ASR_COMPUTE_TYPE=auto \
    HMI_TRANSCRIBER_DEFAULT_DIARIZATION_PROVIDER=simple \
    HMI_TRANSCRIBER_DEFAULT_DIARIZATION_MODEL_NAME=simple-timeline

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY . /app

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir \
        --extra-index-url https://download.pytorch.org/whl/cpu \
        --constraint constraints-docker.txt \
        .

RUN mkdir -p /data/workspace /data/models /data/temp

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
