"""Load project configuration and resolve paths from the repository root."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

CONFIG_FILENAME = "configs/config.yaml"


def project_root() -> Path:
    """Return the repository root by walking up from this file.

    The root is the directory that contains ``configs/config.yaml``.
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / CONFIG_FILENAME).is_file():
            return parent
    raise FileNotFoundError(f"Could not find {CONFIG_FILENAME} above {here}")


def load_yaml(path: Path) -> dict[str, Any]:
    """Read one YAML mapping from ``path``."""
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle)
    if not isinstance(loaded, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return loaded


def load_config(path: Path | None = None) -> dict[str, Any]:
    """Load the main config file and check the keys later phases rely on."""
    config_path = path or (project_root() / CONFIG_FILENAME)
    config = load_yaml(config_path)
    missing = [key for key in ("project", "paths", "tasks", "training", "collection", "models") if key not in config]
    if missing:
        raise ValueError(f"Missing config sections: {', '.join(missing)}")
    if not isinstance(config["tasks"], list) or not config["tasks"]:
        raise ValueError("tasks must be a non-empty list")
    return config


def load_labels(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load the annotation label schema referenced by the main config."""
    config = config or load_config()
    return load_yaml(project_root() / config["paths"]["labels"])


def load_dataset_registry(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load the dataset registry. An empty list is valid at project start."""
    config = config or load_config()
    return load_yaml(project_root() / config["paths"]["dataset_registry"])


def resolve_path(relative: str, root: Path | None = None) -> Path:
    """Resolve a config path against the repository root."""
    return (root or project_root()) / relative
