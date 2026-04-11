# Hugging Face Spaces (Docker) — Streamlit + FastAPI in one container.
# Exposes port 7860 as required by https://huggingface.co/docs/hub/spaces-sdks-docker
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x /app/scripts/hf_start.sh

ENV PYTHONUNBUFFERED=1
# Streamlit calls FastAPI on the same machine (server-side httpx; not browser CORS).
ENV API_BASE_URL=http://127.0.0.1:8000

EXPOSE 7860

CMD ["/bin/bash", "/app/scripts/hf_start.sh"]
