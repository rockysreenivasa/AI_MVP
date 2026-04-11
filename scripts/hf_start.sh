#!/bin/bash
set -euo pipefail
uvicorn backend.main:app --host 127.0.0.1 --port 8000 &
for _ in $(seq 1 30); do
  if curl -sf "http://127.0.0.1:8000/api/health" >/dev/null; then
    break
  fi
  sleep 1
done
exec streamlit run streamlit_app/app.py \
  --server.port 7860 \
  --server.address 0.0.0.0 \
  --server.headless true
