FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements/ requirements/

FROM base AS production
RUN pip install --upgrade pip && pip install -r requirements/prod.txt
COPY . .
RUN mkdir -p /app/staticfiles \
    && useradd -m -u 1000 appuser \
    && chown -R appuser:appuser /app
USER appuser
EXPOSE 8000

FROM base AS development
RUN pip install --upgrade pip && pip install -r requirements/dev.txt
COPY . .
EXPOSE 8000
