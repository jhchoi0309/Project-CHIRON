FROM python:3.14.10-slim-trixie AS python-base

FROM python-base AS dependencies
COPY configs/distribution-constraints.txt /build/constraints.txt
RUN python -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: \
        --prefix=/runtime --constraint /build/constraints.txt mcp==1.30.0 uvicorn==0.54.0 \
    && PYTHONPATH=/runtime/lib/python3.14/site-packages python -m pip check

FROM python-base AS public-data
WORKDIR /build
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/build/src:/build/deploy/be-my-agent:/build/deploy/contest042
COPY src/chiron ./src/chiron/
COPY deploy/be-my-agent/official_seed.py deploy/be-my-agent/v040-notices.json \
     deploy/be-my-agent/contest_output.py deploy/be-my-agent/seed.py ./deploy/be-my-agent/
COPY deploy/contest042/catalog042.py deploy/contest042/official-notices-20261209.json ./deploy/contest042/
COPY deploy/contest_seven/catalog_seven.py ./deploy/contest_seven/
RUN python deploy/contest_seven/catalog_seven.py \
    && chmod 0444 /opt/chiron/public-data/public.sqlite3 \
    && chmod 0555 /opt/chiron/public-data

FROM python-base AS runtime
WORKDIR /opt/chiron
LABEL org.opencontainers.image.version="0.4.2-seven-provenance.1" \
      io.project-chiron.core.revision="bf3f45be102b5a2f987f7fc1ac99d92578d5165c" \
      org.opencontainers.image.source="https://github.com/jhchoi0309/Project-CHIRON"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CHIRON_FREEZE=1 \
    PYTHONPATH=/opt/chiron/src:/opt/chiron/deploy/contest_seven:/opt/chiron/deploy/contest_scan:/opt/chiron/deploy/be-my-agent:/opt/chiron/deploy/contest042
RUN set -eu; \
    export LC_ALL=C; \
    packages="zlib1g libsqlite3-0 libncursesw6 libtinfo6 libssl3t64 openssl"; \
    apt-get -o APT::Update::Error-Mode=any update; \
    for package in $packages; do \
        before=$(dpkg-query -W -f='${Version}' "$package"); \
        candidate=$(apt-cache policy "$package" | awk '/^  Candidate:/ {print $2}'); \
        test -n "$candidate" && test "$candidate" != "(none)" || exit 1; \
        printf '%s %s %s\n' "$package" "$before" "$candidate"; \
    done > /opt/chiron/debian-versions.txt; \
    apt-get install -y --no-install-recommends --only-upgrade $packages \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' zlib1g)" ge '1:1.3.dfsg+really1.3.1-1+deb13u1' \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libsqlite3-0)" ge '3.46.1-7+deb13u2' \
    && rm -rf /var/lib/apt/lists/*
RUN python -m pip uninstall --disable-pip-version-check --yes setuptools wheel pip \
    && rm -rf /usr/local/lib/python3.14/ensurepip /usr/local/lib/python3.14/venv \
        /usr/local/include/python3.14 /usr/local/lib/python3.14/config-3.14-* \
        /usr/local/lib/pkgconfig/python* /usr/local/bin/python*-config
COPY --from=dependencies /runtime/ /usr/local/
COPY --from=public-data /opt/chiron/public-data/ /opt/chiron/public-data/
COPY src/chiron ./src/chiron/
COPY deploy/be-my-agent/official_seed.py deploy/be-my-agent/v040-notices.json \
     deploy/be-my-agent/contest_output.py deploy/be-my-agent/seed.py ./deploy/be-my-agent/
COPY deploy/contest042/catalog042.py deploy/contest042/official-notices-20261209.json ./deploy/contest042/
COPY deploy/contest_scan/managed_compat.py ./deploy/contest_scan/
COPY deploy/contest_seven/catalog_seven.py deploy/contest_seven/seven.py \
     deploy/contest_seven/verify_seven.py ./deploy/contest_seven/
USER 10001:10001
RUN python deploy/contest_seven/verify_seven.py
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/readyz', timeout=2).close()"]
CMD ["python", "deploy/contest_seven/seven.py"]
