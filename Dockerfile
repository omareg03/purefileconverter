FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive \
    PORT=8000 \
    HOME=/tmp

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice-writer \
    libreoffice-calc \
    ffmpeg \
    fonts-liberation \
    fonts-crosextra-carlito \
    fonts-crosextra-caladea \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Security: Pillow 13.0+ fixes all known CVEs (incl. CVE-2026-40192). moviepy 2.2.1 still pins
# pillow<12 in metadata but works with 13.x (verified: MP4->MP3, WAV->MP3, MP3->MP4). --no-deps skips the resolver conflict.
RUN pip install --no-cache-dir --no-deps "Pillow>=13.0.0"

COPY --chown=root:root . .

RUN useradd --uid 10001 --no-create-home --home-dir /tmp --shell /usr/sbin/nologin appuser \
    && install -d -m 0700 -o appuser -g appuser /tmp/cleanfileconverter /tmp/cleanfileconverter_lo_profile \
    && chown -R root:root /app && chmod -R a-w /app

USER appuser

EXPOSE $PORT
CMD uvicorn server:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips="*"
