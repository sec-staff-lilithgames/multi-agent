"""Reusable access to the project backend configuration."""

from __future__ import annotations

from typing import Any

from backend import BackendConfigError, get_default_model_spec, load_backend_config
from camel.models.model_factory import ModelFactory


def create_backend(**overrides: Any):
    """Instantiate the project backend with optional overrides."""
    spec = get_default_model_spec().copy()
    extras = spec.pop("extras", {}) or {}

    overrides = dict(overrides)
    override_extras = overrides.pop("extras", None)
    if override_extras:
        extras.update(override_extras)

    for key, value in list(overrides.items()):
        if key in spec and value is not None:
            spec[key] = overrides.pop(key)

    return ModelFactory.create(**spec, **extras, **overrides)


__all__ = [
    "BackendConfigError",
    "create_backend",
    "get_default_model_spec",
    "load_backend_config",
]
