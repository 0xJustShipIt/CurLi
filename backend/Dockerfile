FROM python:3.13-slim

WORKDIR /app

# Copy and install dependencies first (layer cache)
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e "."

# Copy application source
COPY app/ ./app/

# Cloud Run injects $PORT at runtime (default 8080)
ENV PORT=8080
EXPOSE 8080

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port $PORT"]
