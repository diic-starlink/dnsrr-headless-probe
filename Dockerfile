# Chrome for Testing only ships linux x86_64 builds, so the image is amd64-only
# (run-measurement.sh passes --platform; Apple Silicon hosts emulate it).
FROM --platform=linux/amd64 python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    MOZ_HEADLESS=1 \
    MEASUREMENT_URL=https://dns.diic-hpi.org \
    MEASUREMENT_TIMEOUT=900 \
    OUTPUT_DIR=/app/output \
    SE_CACHE_PATH=/cache

# Browsers and drivers are not installed here: Selenium Manager downloads the
# randomly chosen browser version at runtime (cached in $SE_CACHE_PATH).
# These are the shared libraries the downloaded Firefox and Chrome builds need.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        fonts-liberation \
        libasound2 \
        libatk-bridge2.0-0 \
        libatk1.0-0 \
        libatspi2.0-0 \
        libcairo2 \
        libcups2 \
        libdbus-1-3 \
        libdbus-glib-1-2 \
        libdrm2 \
        libgbm1 \
        libglib2.0-0 \
        libgtk-3-0 \
        libnspr4 \
        libnss3 \
        libpango-1.0-0 \
        libpci3 \
        libx11-xcb1 \
        libxcomposite1 \
        libxdamage1 \
        libxfixes3 \
        libxkbcommon0 \
        libxrandr2 \
        libxtst6 \
        xz-utils \
        bzip2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY browsers.py measurement.py ./

RUN mkdir -p /app/output /cache

CMD ["python", "measurement.py"]
