from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class BackendConfigError(RuntimeError):
    """Raised when backend configuration cannot be loaded or is invalid."""


_CONFIG_CACHE: Optional[Dict[str, Any]] = None
DEFAULT_CONFIG_FILENAME = "model_config.json"


def _resolve_config_path(config_path: Optional[str] = None) -> Path:
    """Resolve the backend config path, honoring explicit and env overrides."""
    env_path = os.getenv("BACKEND_CONFIG_PATH")
    candidate = config_path or env_path

    if candidate:
        path = Path(candidate).expanduser().resolve()
    else:
        path = Path(__file__).resolve().parent / DEFAULT_CONFIG_FILENAME

    if not path.is_file():
        raise BackendConfigError(
            f"Backend configuration file not found at {path}"
        )

    return path


def load_backend_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load the backend configuration from disk.

    Results are cached unless an explicit path is provided.
    """
    global _CONFIG_CACHE

    if config_path is None and _CONFIG_CACHE is not None:
        return _CONFIG_CACHE

    path = _resolve_config_path(config_path)
    with path.open("r", encoding="utf-8") as infile:
        config = json.load(infile)

    if not isinstance(config, dict):
        raise BackendConfigError(
            f"Backend configuration must be a JSON object, got {type(config)}"
        )

    if config_path is None:
        _CONFIG_CACHE = config

    return config


def get_default_model_spec() -> Dict[str, Any]:
    """Return normalized model parameters for ModelFactory."""
    config = load_backend_config()

    platform = config.get("model_platform")
    model_type = config.get("model_type")
    if not platform:
        raise BackendConfigError("Missing `model_platform` in backend config.")
    if not model_type:
        raise BackendConfigError("Missing `model_type` in backend config.")

    model_config_dict = config.get("model_config") or None

    client = config.get("client") or {}
    api_key = client.get("api_key")
    url = client.get("base_url")
    timeout = client.get("timeout")
    max_retries = client.get("max_retries", 3)

    backend_kwargs = config.get("backend_kwargs") or {}

    metadata = config.get("metadata") or config.get("extras") or {}
    alternatives = config.get("alternatives") or []

    return {
        "model_platform": platform,
        "model_type": model_type,
        "model_config_dict": model_config_dict,
        "api_key": api_key,
        "url": url,
        "timeout": timeout,
        "max_retries": max_retries,
        "backend_kwargs": backend_kwargs,
        "metadata": metadata,
        "alternatives": alternatives,
    }
