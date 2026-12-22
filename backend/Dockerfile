# syntax=docker/dockerfile:1
FROM python:3.13-slim-bookworm AS dependencies
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build
COPY requirements.lock ./
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install -r requirements.lock

FROM python:3.13-slim-bookworm AS runtime
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    DJANGO_SETTINGS_MODULE=config.settings.cloud TASKFLOW_DATA_ENV=cloud
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl libmariadb3 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 taskflow \
    && useradd --uid 10001 --gid taskflow --create-home taskflow
COPY --from=dependencies /opt/venv /opt/venv
WORKDIR /app
COPY --chown=taskflow:taskflow . .
# This is a public trust bundle, not a private key or local environment file.
RUN mkdir -p /app/certs /app/staticfiles /app/media/cloud/documents /app/media/cloud/profilepics \
    && curl --fail --silent --show-error --location \
      --proto '=https' --tlsv1.2 \
      https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem \
      --output /app/certs/global-bundle.pem \
    && chown -R taskflow:taskflow /app/certs /app/media /app/staticfiles
ENV MYSQL_SSL_CA=/app/certs/global-bundle.pem
USER taskflow
# No database connection or real signing key is needed to collect static files.
RUN DJANGO_SETTINGS_MODULE=config.settings.image_build TASKFLOW_DATA_ENV=test \
    python manage.py collectstatic --noinput
EXPOSE 8004
HEALTHCHECK --interval=30s --timeout=6s --start-period=30s --retries=3 \
    CMD ["python", "/app/docker/healthcheck.py"]
CMD ["gunicorn", "--config", "docker/gunicorn.conf.py", "config.wsgi:application"]
