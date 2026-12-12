
# syntax=docker/dockerfile:1

FROM python:3.14.11-slim-trixie@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e

ARG APP_VERSION=0.1.0
ARG VCS_REF=unknown

LABEL org.opencontainers.image.title="SentinelGraph" \
      org.opencontainers.image.description="Distributed AI gateway and security intelligence platform" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    ENVIRONMENT=development \
    LOG_LEVEL=INFO \
    LOG_FILE=/var/log/sentinelgraph/sentinelgraph.log

WORKDIR /app

# Create an unprivileged runtime account.
RUN groupadd --gid 10001 sentinelgraph \
    && useradd \
        --uid 10001 \
        --gid 10001 \
        --create-home \
        --shell /usr/sbin/nologin \
        sentinelgraph \
    && mkdir -p /var/log/sentinelgraph \
    && chown 10001:10001 /var/log/sentinelgraph

# Install application dependencies independently of source changes.
COPY requirements.txt .

RUN python -m pip install -r requirements.txt \
    && python -m pip check

# Application source remains root-owned.
COPY app/ ./app/

# Run the application without root privileges.
USER 10001:10001

EXPOSE 8000

STOPSIGNAL SIGTERM

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
