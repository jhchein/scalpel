"""Configuration loader for Scalpel CLI."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Config:
    """Azure AI Foundry endpoint configuration."""

    endpoint: str  # e.g., "https://xxx.cognitiveservices.azure.com/openai/deployments/gpt-5.1"
    api_version: str  # e.g., "2024-05-01-preview"


class ConfigError(Exception):
    """Error loading or parsing configuration."""

    pass


def load_config(path: Path | str | None = None) -> Config:
    """
    Load configuration from YAML file.

    Args:
        path: Path to config file. If None, looks for config.yaml in current directory.

    Returns:
        Config object with endpoint settings.

    Raises:
        ConfigError: If file not found or invalid.
    """
    if path is None:
        path = Path("config.yaml")
    elif isinstance(path, str):
        path = Path(path)

    if not path.exists():
        raise ConfigError(
            f"Configuration file not found: {path}\nCopy config.example.yaml to config.yaml and fill in your values."
        )

    try:
        with open(path, "r", encoding="utf-8") as f:
            data: dict[str, Any] = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML in {path}: {e}") from e

    if not isinstance(data, dict):
        raise ConfigError(f"Config file must contain a YAML object, got {type(data)}")

    # Extract required fields
    endpoint = data.get("endpoint")
    api_version = data.get("api_version")

    if not endpoint:
        raise ConfigError("Config missing required field: endpoint")
    if not api_version:
        raise ConfigError("Config missing required field: api_version")

    return Config(endpoint=endpoint, api_version=api_version)
