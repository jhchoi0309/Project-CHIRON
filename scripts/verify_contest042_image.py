"""Read the installed runtime inventory and compare it with the build-time Debian candidates."""

import json
import os
import shutil
import sqlite3
import ssl
import subprocess
import sys
from importlib.metadata import distributions
from importlib.util import find_spec
from pathlib import Path

DEBIAN = {"zlib1g", "libsqlite3-0", "libncursesw6", "libtinfo6", "libssl3t64", "openssl"}
PYTHON = {"click": "8.5.0", "h11": "0.16.0", "uvicorn": "0.54.0"}


def debian_versions(ledger, installed):
    rows = {}
    for line in ledger.splitlines():
        name, before, candidate = line.split()
        if name in rows or name not in DEBIAN or candidate == "(none)":
            raise ValueError("Unexpected package or missing candidate")
        if installed.get(name) != candidate:
            raise ValueError(f"Installed version does not match the build candidate for {name}")
        rows[name] = {"before": before, "candidate": candidate, "installed": installed[name]}
    if set(rows) != DEBIAN or set(installed) != DEBIAN:
        raise ValueError("Incomplete Debian inventory")
    return rows


def python_versions(packages, tools):
    observed = {}
    for name, version in packages:
        key = name.lower()
        if key in observed:
            raise ValueError("Duplicate Python package")
        observed[key] = version
    if observed != PYTHON or tools:
        raise ValueError("Unexpected Python runtime or installer")
    return observed


def main():
    if sys.platform != "linux" or os.getuid() != 10001 or os.getgid() != 10001:
        raise RuntimeError("Use the non-root Linux runtime")
    if not os.statvfs("/").f_flag & os.ST_RDONLY:
        raise RuntimeError("Use a read-only root filesystem")
    installed = {}
    for name in sorted(DEBIAN):
        status = subprocess.check_output(
            ["dpkg-query", "-W", "-f=${Status} ${Version}", name], text=True
        ).strip()
        if not status.startswith("install ok installed "):
            raise RuntimeError(f"Package not installed: {name}")
        installed[name] = status.split()[-1]
    ledger = Path("/opt/chiron/debian-versions.txt").read_text(encoding="ascii")
    debian = debian_versions(ledger, installed)
    for values in debian.values():
        subprocess.run(
            ["dpkg", "--compare-versions", values["installed"], "ge", values["before"]], check=True
        )
    modules = ("pip", "setuptools", "ensurepip", "wheel", "venv", "pkg_resources")
    tools = [name for name in modules if find_spec(name) is not None]
    tools.extend(
        name for name in ("pip", "pip3", "pip3.14", "wheel", "python3-config") if shutil.which(name)
    )
    tools.extend(Path("/usr/local/lib/python3.14").rglob("*.whl"))
    tools.extend(Path("/usr/local/include").glob("python*"))
    packages = python_versions(((d.metadata["Name"], d.version) for d in distributions()), tools)
    print(
        json.dumps(
            {
                "python": sys.version.split()[0],
                "debian": debian,
                "distributions": packages,
                "sqlite": sqlite3.sqlite_version,
                "openssl": ssl.OPENSSL_VERSION,
                "uid": os.getuid(),
                "read_only_root": True,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
