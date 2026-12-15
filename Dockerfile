FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    JERUK_MODE=cloud \
    JERUK_MODEL_PATH=/app/models/jeruk11n.onnx \
    JERUK_DATA_DIR=/tmp/jeruk-runtime
WORKDIR /app
COPY requirements.cloud.lock.txt ./
RUN python -m pip install --no-cache-dir -r requirements.cloud.lock.txt
COPY app ./app
COPY supabase ./supabase
COPY models/jeruk11n.onnx models/jeruk11n.json ./models/
RUN useradd --create-home --uid 10001 jeruk
USER jeruk
EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn app.asgi:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --no-access-log --no-proxy-headers"]
