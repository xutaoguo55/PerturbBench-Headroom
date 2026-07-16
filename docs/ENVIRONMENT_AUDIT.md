# Environment Audit

The reproducible collection command is:

```bash
python3 scripts/environment_audit.py --output reports/environment_audit.json
```

The latest committed machine-readable snapshot is `reports/environment_audit.json`. It records the collection timestamp, Git revision, CPU, memory, disk, Python, package versions, and optional Torch device status. It is an environment observation, not a benchmark result.

Initial implementation snapshot (2026-07-16):

- Host: macOS on Apple M1; Metal available.
- CPU: 8 logical cores; memory: 8 GiB.
- Disk available at project creation: approximately 20 GiB.
- Python: 3.9.6.
- Available scientific packages include NumPy, pandas, SciPy, scikit-learn, AnnData, Scanpy, PyTorch, Typer, Pydantic, and pytest.
- Hydra was not detected; initial configuration will use TOML/JSON/YAML-compatible plain mappings rather than making Hydra a requirement.

This is an environment observation, not a benchmark result.
