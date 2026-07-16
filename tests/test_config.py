from pathlib import Path

import pytest

from perturbshift_uq.config import load_synthetic_smoke_config


def test_smoke_config_is_strict(tmp_path: Path) -> None:
    config = tmp_path / "bad.json"
    config.write_text('{"context_mode": "invalid"}', encoding="utf-8")
    with pytest.raises(ValueError, match="context_mode"):
        load_synthetic_smoke_config(config)
