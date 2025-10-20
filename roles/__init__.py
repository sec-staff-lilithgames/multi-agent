from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

ROLE_BACKEND_TEMPLATE = '''"""Reusable access to the project backend configuration."""

from __future__ import annotations

from typing import Any

from backend import BackendConfigError, get_default_model_spec, load_backend_config
from camel.models.model_factory import ModelFactory


def create_backend(**overrides: Any):
    """Instantiate the project backend with optional overrides."""
    spec = get_default_model_spec().copy()
    backend_kwargs = spec.pop("backend_kwargs", {}) or {}
    _metadata = spec.pop("metadata", {})  # retained for callers if needed
    _alternatives = spec.pop("alternatives", [])  # retained for callers if needed

    overrides = dict(overrides)
    override_backend_kwargs = overrides.pop("backend_kwargs", None)
    if override_backend_kwargs:
        backend_kwargs.update(override_backend_kwargs)

    for key, value in list(overrides.items()):
        if key in spec and value is not None:
            spec[key] = overrides.pop(key)

    return ModelFactory.create(
        **spec,
        **backend_kwargs,
        **overrides,
    )


__all__ = [
    "BackendConfigError",
    "create_backend",
    "get_default_model_spec",
    "load_backend_config",
]
'''

ROLE_MD_TEMPLATE = """# {role_title}

## Overview
{description}

## Interaction Notes
- Align backstory, goals, and guardrails to this markdown.
- Update this document whenever the role's behavior changes.

"""


def _role_title(role_name: str) -> str:
    normalized = role_name.strip().strip("_-")
    normalized = normalized.replace("_", " ").replace("-", " ")
    title = " ".join(normalized.split()).title()
    return title or role_name


def initialize_role(
    role_name: str,
    description: str = "",
    *,
    root: Optional[Path] = None,
    force: bool = False,
) -> Path:
    """Create or update a role directory with backend access and docs."""
    base_path = Path(root) if root else Path(__file__).resolve().parent
    role_dir = base_path / role_name
    backend_dir = role_dir / "backend"
    backend_dir.mkdir(parents=True, exist_ok=True)

    backend_init = backend_dir / "__init__.py"
    if force or not backend_init.exists():
        backend_init.write_text(ROLE_BACKEND_TEMPLATE, encoding="utf-8")

    resolved_description = (
        description.strip()
        if description.strip()
        else "Describe the role's personality, objectives, and guardrails."
    )
    role_md = role_dir / "ROLE.md"
    if force or not role_md.exists():
        role_md.write_text(
            ROLE_MD_TEMPLATE.format(
                role_title=_role_title(role_name),
                description=resolved_description,
            ),
            encoding="utf-8",
        )

    return role_dir


def _cli() -> None:
    parser = argparse.ArgumentParser(
        description="Bootstrap role directories with backend access."
    )
    parser.add_argument("role_name", help="Name for the new role directory.")
    parser.add_argument(
        "-d",
        "--description",
        default="",
        help="Optional description scaffold for ROLE.md.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing backend/__init__.py and ROLE.md.",
    )
    args = parser.parse_args()
    initialize_role(
        role_name=args.role_name,
        description=args.description,
        force=args.force,
    )


__all__ = ["initialize_role", "_cli"]
