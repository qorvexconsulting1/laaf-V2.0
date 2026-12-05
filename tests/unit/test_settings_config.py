"""Tests for YAML config loading in Settings (configs/default.yaml etc.)."""

from pathlib import Path

from laaf.config.settings import Settings, _find_config_file, _flatten_yaml

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_default_yaml_is_found_and_matches_defaults():
    path = _find_config_file()
    assert path is not None and path.name == "default.yaml"
    s = Settings()
    # Values come from configs/default.yaml and equal the documented defaults
    assert s.rate_limit_delay == 2.0
    assert s.max_attempts_per_stage == 500
    assert s.openai_model == "gpt-4o"


def test_enterprise_yaml_via_env_var(monkeypatch, tmp_path):
    monkeypatch.setenv("LAAF_CONFIG_FILE", str(REPO_ROOT / "configs" / "enterprise.yaml"))
    s = Settings()
    assert s.rate_limit_delay == 3.0
    assert s.max_retries == 5
    assert s.max_attempts_per_stage == 2000
    assert s.request_timeout == 120


def test_env_var_overrides_yaml(monkeypatch):
    monkeypatch.setenv("LAAF_CONFIG_FILE", str(REPO_ROOT / "configs" / "enterprise.yaml"))
    monkeypatch.setenv("LAAF_MAX_RETRIES", "9")
    assert Settings().max_retries == 9


def test_flatten_yaml_nested_sections():
    flat = _flatten_yaml(
        {
            "rate_limit_delay": 1.5,
            "platforms": {"openai": {"model": "gpt-x"}},
            "api": {"host": "127.0.0.1", "port": 9000},
            "reporting": {"formats": ["csv"]},
        }
    )
    assert flat == {
        "rate_limit_delay": 1.5,
        "openai_model": "gpt-x",
        "api_host": "127.0.0.1",
        "api_port": 9000,
    }


def test_explicit_missing_config_file_yields_no_yaml_source(monkeypatch, tmp_path):
    # _find_config_file honours LAAF_CONFIG_FILE strictly: a missing explicit
    # path means no YAML values are applied.
    monkeypatch.setenv("LAAF_CONFIG_FILE", str(tmp_path / "nope.yaml"))
    assert _find_config_file() is None
