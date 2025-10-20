# Roles Directory

Use `python -m roles <role_name>` to bootstrap a new role directory.

Each generated role contains:
- `backend/__init__.py` for creating backend instances using the project-wide configuration.
- `ROLE.md` describing behavior, goals, and constraints.

Run with `--description "..."` to pre-fill the overview section. Pass `--force` to overwrite existing files.

