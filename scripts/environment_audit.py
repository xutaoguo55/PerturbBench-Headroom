#!/usr/bin/env python3
"""Write a machine-readable audit of the current local execution environment."""

from __future__ import annotations

import argparse
import datetime
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def _total_memory_bytes() -> int | None:
    if platform.system() == "Darwin":
        result = subprocess.run(
            ["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, check=False
        )
        try:
            return int(result.stdout.strip())
        except ValueError:
            return None
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                try:
                    return int(line.split()[1]) * 1024
                except (IndexError, ValueError):
                    return None
    return None


def _git_state(root: Path) -> dict[str, object]:
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=False
    )
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "revision": revision.stdout.strip() if revision.returncode == 0 else None,
        "dirty": bool(status.stdout.strip()) if status.returncode == 0 else None,
    }


def _package_versions() -> dict[str, str | None]:
    packages = ("numpy", "pandas", "scipy", "scikit-learn", "anndata", "scanpy", "torch")
    versions: dict[str, str | None] = {}
    for package in packages:
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return versions


def _torch_devices() -> dict[str, object]:
    try:
        import torch
    except ImportError:
        return {"installed": False, "cuda_available": False, "mps_available": False}
    mps_available = bool(
        hasattr(torch.backends, "mps") and torch.backends.mps.is_available()
    )
    return {
        "installed": True,
        "version": torch.__version__,
        "cuda_available": bool(torch.cuda.is_available()),
        "cuda_device_count": int(torch.cuda.device_count()),
        "mps_available": mps_available,
    }


def collect(root: Path) -> dict[str, object]:
    disk = shutil.disk_usage(root)
    return {
        "schema_version": "1",
        "collected_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "root": str(root),
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": sys.executable,
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "cpu": {"logical_count": os.cpu_count()},
        "memory": {"total_bytes": _total_memory_bytes()},
        "disk": {
            "path": str(root),
            "total_bytes": disk.total,
            "used_bytes": disk.used,
            "free_bytes": disk.free,
        },
        "torch_devices": _torch_devices(),
        "package_versions": _package_versions(),
        "git": _git_state(root),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("reports/environment_audit.json"))
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output if args.output.is_absolute() else root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(collect(root), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"environment audit written: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
