"""validate-config accepts the shipped main and stage configs and rejects bad ones."""
from pathlib import Path

import yaml
from click.testing import CliRunner

from laaf.cli.main import cli

ROOT = Path(__file__).resolve().parents[2]


def _run(path):
    return CliRunner().invoke(cli, ["validate-config", str(path)])


def test_shipped_main_configs_are_valid():
    for name in ("default.yaml", "enterprise.yaml"):
        result = _run(ROOT / "configs" / name)
        assert result.exit_code == 0, result.output
        assert "Valid main config" in result.output


def test_shipped_stage_configs_are_valid():
    for path in sorted((ROOT / "configs" / "stages").glob("*.yaml")):
        result = _run(path)
        assert result.exit_code == 0, result.output
        assert "Valid stage config" in result.output


def test_unknown_main_key_is_rejected(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text(yaml.safe_dump({"rate_limit_delay": 1.0, "rate_limt": 2}))
    result = _run(bad)
    assert result.exit_code == 1
    assert "Unknown config keys" in result.output


def test_wrong_type_is_rejected(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text(yaml.safe_dump({"max_retries": "three"}))
    result = _run(bad)
    assert result.exit_code == 1
