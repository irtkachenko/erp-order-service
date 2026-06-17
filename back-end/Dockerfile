# ──────────────────────────────────────────────
#  Stage 1: base — спільний шар
# ──────────────────────────────────────────────
FROM python:3.11-slim AS base

WORKDIR /app

# Install system dependencies for psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

# ──────────────────────────────────────────────
#  Stage 2: development — hot-reload (docker compose)
# ──────────────────────────────────────────────
FROM base AS development

# Код монтується через volume — не копіюємо
CMD ["uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]

# ──────────────────────────────────────────────
#  Stage 3: production — статична збірка
# ──────────────────────────────────────────────
FROM base AS production

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
