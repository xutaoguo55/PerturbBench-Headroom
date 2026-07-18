"""Audit release inputs and locally executable quality gates without fabricating results."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

REQUIRED_FILES = (
    "PLAN.md",
    "README.md",
    "REPRODUCIBILITY_CHECKLIST.md",
    "LIMITATIONS.md",
    "MODEL_CARD.md",
    "docs/MODEL_CARD.md",
    "docs/BENCHMARK_PROTOCOL.md",
    "docs/DATASETS.md",
    "docs/COMPLETION_AUDIT.md",
    "Dockerfile",
    "requirements.lock",
    "pyproject.toml",
    "reports/environment_audit.json",
)


def command_status(
    root: Path, command: list[str], env: dict[str, str] | None = None
) -> dict[str, object]:
    result = subprocess.run(command, cwd=root, capture_output=True, text=True, env=env)
    return {
        "command": " ".join(command),
        "returncode": result.returncode,
        "passed": result.returncode == 0,
        "stdout_tail": result.stdout[-500:],
        "stderr_tail": result.stderr[-500:],
    }


def container_audit(root: Path, engines: dict[str, bool]) -> tuple[list[dict[str, object]], bool]:
    """Build and run the release image only when a Docker-compatible engine exists."""
    engine = next((name for name in ("docker", "podman") if engines[name]), None)
    if engine is None:
        return [], False
    tag = f"perturbshift-uq-audit:{uuid.uuid4().hex[:12]}"
    checks = [command_status(root, [engine, "build", "--tag", tag, "."])]
    if checks[0]["passed"]:
        checks.append(
            command_status(
                root,
                [
                    engine,
                    "run",
                    "--rm",
                    tag,
                    "smoke",
                    "--config",
                    "configs/synthetic_smoke.json",
                    "--output-dir",
                    "/tmp/perturbshift_container_smoke",
                ],
            )
        )
    return checks, all(bool(check["passed"]) for check in checks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("reports/release_audit.json"))
    args = parser.parse_args()
    root = args.root.resolve()
    required = {path: (root / path).is_file() for path in REQUIRED_FILES}
    tracked = (
        subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True)
        .stdout.decode()
        .split("\0")
    )
    oversized = []
    for relative in tracked:
        if (
            relative
            and (root / relative).is_file()
            and (root / relative).stat().st_size > 50_000_000
        ):
            oversized.append(relative)

    with tempfile.TemporaryDirectory(prefix="perturbshift_uq_wheel_") as wheel_dir:
        target_dir = Path(tempfile.mkdtemp(prefix="perturbshift_uq_target_"))
        build_dir = root / "build"
        build_preexisting = build_dir.is_dir()
        checks = [
            command_status(root, ["python3", "-m", "pytest", "-q"]),
            command_status(
                root, ["python3", "-m", "ruff", "check", "src", "tests", "scripts"]
            ),
            command_status(root, ["python3", "-m", "mypy", "src"]),
            command_status(
                root,
                [
                    "python3",
                    "-m",
                    "perturbshift_uq.cli",
                    "dataset",
                    "validate",
                    "--registry-dir",
                    "configs/datasets",
                ],
            ),
            command_status(
                root,
                ["python3", "-m", "pip", "wheel", ".", "--no-deps", "--wheel-dir", wheel_dir],
            ),
        ]
        wheel_files = sorted(Path(wheel_dir).glob("*.whl"))
        if wheel_files:
            checks.extend(
                [
                    command_status(
                        root,
                        [
                            "python3",
                            "-m",
                            "pip",
                            "install",
                            "--no-deps",
                            "--target",
                            str(target_dir),
                            str(wheel_files[0]),
                        ],
                    ),
                    command_status(
                        root,
                        ["python3", "-m", "perturbshift_uq.cli", "--help"],
                        env={**os.environ, "PYTHONPATH": str(target_dir)},
                    ),
                ]
            )
        else:
            checks.append(
                {
                    "command": "wheel output inspection",
                    "returncode": 1,
                    "passed": False,
                    "stdout_tail": "",
                    "stderr_tail": "no wheel was produced",
                }
            )
        shutil.rmtree(target_dir, ignore_errors=True)
        if not build_preexisting and build_dir.is_dir():
            shutil.rmtree(build_dir)
    engines = {
        name: shutil.which(name) is not None
        for name in ("docker", "podman", "apptainer", "singularity")
    }
    container_checks, container_build_verified = container_audit(root, engines)
    payload = {
        "required_files": required,
        "missing_required_files": [path for path, present in required.items() if not present],
        "tracked_files_over_50MB": oversized,
        "quality_checks": checks,
        "wheel_files": [path.name for path in wheel_files],
        "container_engines": engines,
        "container_checks": container_checks,
        "container_build_verified": container_build_verified,
        "notes": [
            "Container build is false unless an image build and smoke are actually executed.",
            "This audit does not convert missing external data or hardware into a pass.",
        ],
    }
    output = args.output if args.output.is_absolute() else root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    failed = bool(payload["missing_required_files"] or oversized) or any(
        not check["passed"] for check in checks + container_checks
    )
    print(f"release audit written: {output}")
    print(
        f"quality={'pass' if not failed else 'fail'}; "
        f"container_build_verified={container_build_verified}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
