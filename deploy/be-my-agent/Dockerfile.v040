FROM python:3.14.10-slim-trixie
WORKDIR /opt/chiron
LABEL org.opencontainers.image.version="0.4.0-build.3" \
      org.opencontainers.image.revision="2d0d301e5824c28f29a71bdca9a28aa5c5d37fca" \
      org.opencontainers.image.source="https://github.com/jhchoi0309/Project-CHIRON"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade zlib1g libsqlite3-0 \
    && apt-get install -y --no-install-recommends fonts-nanum \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' zlib1g)" ge '1:1.3.dfsg+really1.3.1-1+deb13u1' \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libsqlite3-0)" ge '3.46.1-7+deb13u2' \
    && rm -rf /var/lib/apt/lists/*
COPY configs/distribution-constraints.txt ./constraints.txt
COPY deploy/be-my-agent/requirements-v040.txt ./
COPY deploy/be-my-agent/project_chiron-0.4.0-py3-none-any.whl ./
RUN echo "6b6d82d637f80444c701875617593ef0f23b4516f97a48e70681794462bebb05  project_chiron-0.4.0-py3-none-any.whl" | sha256sum -c - \
    && python -m pip install --no-cache-dir --only-binary=:all: --constraint constraints.txt --constraint requirements-v040.txt './project_chiron-0.4.0-py3-none-any.whl[mcp,application-documents]' \
    && python -m pip check
COPY deploy/be-my-agent/seed.py deploy/be-my-agent/official_seed.py deploy/be-my-agent/v040_seed.py deploy/be-my-agent/v040-notices.json ./
COPY deploy/be-my-agent/managed.py deploy/be-my-agent/managed_v040.py deploy/be-my-agent/contest_output.py deploy/be-my-agent/contest_engines.py deploy/be-my-agent/contest_intelligence.py deploy/be-my-agent/contest_optimization.py deploy/be-my-agent/contest_security.py ./
COPY deploy/be-my-agent/copilot_v040.py deploy/be-my-agent/copilot_v040_im_poet.LICENSE ./
RUN python v040_seed.py \
    && chmod 0444 public-data/public.sqlite3 \
    && chmod 0555 public-data
ENV CHIRON_FREEZE=1
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/readyz', timeout=2).close()"]
CMD ["python", "managed_v040.py"]
