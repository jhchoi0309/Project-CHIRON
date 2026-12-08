FROM python:3.14.10-slim-trixie
WORKDIR /opt/chiron
LABEL org.opencontainers.image.version="0.4.2-contest.1" \
      io.project-chiron.core.revision="bf3f45be102b5a2f987f7fc1ac99d92578d5165c" \
      org.opencontainers.image.source="https://github.com/jhchoi0309/Project-CHIRON"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PYTHONPATH=/opt/chiron/src:/opt/chiron/deploy/be-my-agent:/opt/chiron/deploy/contest042
RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade zlib1g libsqlite3-0 \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' zlib1g)" ge '1:1.3.dfsg+really1.3.1-1+deb13u1' \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libsqlite3-0)" ge '3.46.1-7+deb13u2' \
    && rm -rf /var/lib/apt/lists/*
COPY configs/distribution-constraints.txt ./constraints.txt
RUN python -m pip install --no-cache-dir --only-binary=:all: --constraint constraints.txt uvicorn==0.54.0 \
    && python -m pip check
COPY src/chiron/ ./src/chiron/
COPY deploy/be-my-agent/official_seed.py deploy/be-my-agent/v040-notices.json deploy/be-my-agent/copilot_v040.py deploy/be-my-agent/copilot_v040_im_poet.LICENSE ./deploy/be-my-agent/
COPY deploy/contest042/evidence042.py deploy/contest042/gateway042.py deploy/contest042/verify042.py ./deploy/contest042/
USER 10001:10001
RUN python -S deploy/contest042/verify042.py
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/readyz', timeout=2).close()"]
CMD ["python", "-m", "uvicorn", "gateway042:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-proxy-headers", "--no-server-header", "--limit-concurrency", "8", "--lifespan", "off", "--ws", "none"]
