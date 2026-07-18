from pathlib import Path

from scripts import release_audit


def test_release_quality_scope_includes_scripts() -> None:
    source = Path(release_audit.__file__).read_text(encoding="utf-8")
    assert '"ruff", "check", "src", "tests", "scripts"' in source


def test_container_audit_is_pending_without_engine(tmp_path: Path) -> None:
    checks, verified = release_audit.container_audit(
        tmp_path,
        {"docker": False, "podman": False, "apptainer": False, "singularity": False},
    )
    assert checks == []
    assert verified is False


def test_container_audit_runs_build_and_smoke_for_docker(
    monkeypatch, tmp_path: Path
) -> None:
    commands: list[list[str]] = []

    def fake_status(root: Path, command: list[str], env=None) -> dict[str, object]:
        assert root == tmp_path
        commands.append(command)
        return {"command": " ".join(command), "passed": True, "returncode": 0}

    monkeypatch.setattr(release_audit, "command_status", fake_status)
    checks, verified = release_audit.container_audit(
        tmp_path,
        {"docker": True, "podman": False, "apptainer": False, "singularity": False},
    )
    assert len(checks) == 2
    assert verified is True
    assert commands[0][:3] == ["docker", "build", "--tag"]
    assert commands[1][:3] == ["docker", "run", "--rm"]
    assert "--output-dir" in commands[1]
    assert (
        commands[1][commands[1].index("--output-dir") + 1]
        == "/tmp/perturbshift_container_smoke"
    )
