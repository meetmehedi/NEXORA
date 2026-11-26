FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System dependencies for Pillow, psycopg, and Tailwind CLI download
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    libwebp-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

# Compile Tailwind CSS using standalone CLI (no Node server required)
RUN ARCH=$(uname -m) && \
    if [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then \
        TAILWIND_ARCH="linux-arm64"; \
    else \
        TAILWIND_ARCH="linux-x64"; \
    fi && \
    curl -sSL "https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-${TAILWIND_ARCH}" -o /tmp/tailwindcss && \
    chmod +x /tmp/tailwindcss && \
    /tmp/tailwindcss -i static/src/input.css -o static/css/main.css --minify && \
    rm -f /tmp/tailwindcss

# Collect static files with dummy build-time env values
RUN DEBUG=False SECRET_KEY=build-only-placeholder-key-for-collectstatic-only \
    ALLOWED_HOSTS=localhost python manage.py collectstatic --noinput

RUN addgroup --system nexora && adduser --system --ingroup nexora nexora && \
    mkdir -p /app/media && chown -R nexora:nexora /app/media /app/staticfiles
USER nexora

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py setup_roles && gunicorn config.wsgi:application -c gunicorn.conf.py"]
