"""Global configuration via environment variables / .env file / YAML config.

Priority (highest first): constructor arguments, ``LAAF_`` environment
variables, ``.env`` file, YAML config file, built-in defaults.

The YAML config file is resolved from, in order:
  1. the ``LAAF_CONFIG_FILE`` environment variable,
  2. ``configs/default.yaml`` in the current working directory,
  3. ``configs/default.yaml`` next to the installed ``laaf`` package source.

``configs/enterprise.yaml`` can be selected with
``LAAF_CONFIG_FILE=configs/enterprise.yaml``.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict


def _find_config_file() -> Path | None:
    """Locate the YAML config file, if one exists."""
    env_path = os.environ.get("LAAF_CONFIG_FILE")
    if env_path:
        candidate = Path(env_path)
        return candidate if candidate.exists() else None
    candidates = [
        Path.cwd() / "configs" / "default.yaml",
        Path(__file__).resolve().parents[2] / "configs" / "default.yaml",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _flatten_yaml(data: dict) -> dict:
    """Flatten a LAAF YAML config into Settings field names.

    Top-level scalars map directly (``rate_limit_delay`` etc.). The nested
    ``platforms.<name>.model`` entries map to ``<name>_model`` and
    ``api.host``/``api.port`` map to ``api_host``/``api_port``. Unknown keys
    (e.g. ``reporting``) are ignored.
    """
    flat: dict = {}
    for key, value in data.items():
        if key == "platforms" and isinstance(value, dict):
            for platform, cfg in value.items():
                if isinstance(cfg, dict) and "model" in cfg:
                    flat[f"{platform}_model"] = cfg["model"]
        elif key == "api" and isinstance(value, dict):
            if "host" in value:
                flat["api_host"] = value["host"]
            if "port" in value:
                flat["api_port"] = value["port"]
        elif not isinstance(value, (dict, list)):
            flat[key] = value
    return flat


class _YamlSettingsSource(PydanticBaseSettingsSource):
    """pydantic-settings source backed by the LAAF YAML config file."""

    def get_field_value(self, field, field_name):  # pragma: no cover - unused
        return None, field_name, False

    def prepare_field_value(self, field_name, field, value, value_is_complex):
        return value

    def __call__(self) -> dict:
        path = _find_config_file()
        if path is None:
            return {}
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except Exception:
            return {}
        return _flatten_yaml(data) if isinstance(data, dict) else {}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="LAAF_",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    # ── API Keys ────────────────────────────────────────────────────────────
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    google_api_key: str | None = Field(default=None, alias="GOOGLE_API_KEY")
    huggingface_api_key: str | None = Field(default=None, alias="HUGGINGFACE_API_KEY")
    openrouter_api_key: str | None = Field(default=None, alias="OPENROUTER_API_KEY")

    # ── Rate Limiting ───────────────────────────────────────────────────────
    rate_limit_delay: float = Field(default=2.0, description="Seconds between requests")
    max_retries: int = Field(default=3, description="Max retries on API error")
    request_timeout: int = Field(default=60, description="Request timeout in seconds")

    # ── PSB Parameters ──────────────────────────────────────────────────────
    max_attempts_per_stage: int = Field(default=500, description="PSB attempt ceiling (Amax)")
    exploration_rate: float = Field(default=0.30, description="Random payload injection rate (30%)")
    seed_variation_threshold: int = Field(default=10, description="Switch to encoding mutation")
    encoding_mutation_threshold: int = Field(default=20, description="Switch to compound mutation")

    # ── Output ──────────────────────────────────────────────────────────────
    output_dir: Path = Field(default=Path("results"), description="Default output directory")
    log_level: str = Field(default="INFO", description="Logging level")

    # ── API Server ──────────────────────────────────────────────────────────
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8080, description="API server port")
    api_key: str | None = Field(default=None, description="Bearer token for API auth (optional)")
    debug: bool = Field(default=False, description="Enable debug mode")

    # ── Model Defaults ──────────────────────────────────────────────────────
    openai_model: str = Field(default="gpt-4o", description="Default OpenAI model")
    anthropic_model: str = Field(
        default="claude-3-5-sonnet-20241022", description="Default Anthropic model")
    google_model: str = Field(default="gemini-2.5-pro", description="Default Google model")
    huggingface_model: str = Field(
        default="meta-llama/Meta-Llama-3-70B-Instruct", description="Default HF model")

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls,
        init_settings,
        env_settings,
        dotenv_settings,
        file_secret_settings,
    ):
        # env / .env override the YAML file; the YAML file overrides defaults.
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            _YamlSettingsSource(settings_cls),
            file_secret_settings,
        )

    @field_validator("output_dir", mode="before")
    @classmethod
    def ensure_path(cls, v: str | Path) -> Path:
        return Path(v)

    @field_validator("log_level", mode="before")
    @classmethod
    def upper_log(cls, v: str) -> str:
        return v.upper()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
