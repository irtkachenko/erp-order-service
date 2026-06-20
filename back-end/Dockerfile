# ──────────────────────────────────────────────
#  Stage 1: base — спільний шар
# ──────────────────────────────────────────────
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system dependencies for psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt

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

RUN addgroup --system app && adduser --system --ingroup app app

USER app

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).read()"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
