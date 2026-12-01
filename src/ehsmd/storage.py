"""Paths for original data files.

Raw files are immutable. Callers receive a destination only when that file
does not already exist.
"""

from __future__ import annotations

from pathlib import Path


def raw_output_path(raw_dir: Path, filename: str) -> Path:
    """Return a new file path inside ``raw_dir`` or refuse to overwrite.

    ``filename`` must be a single path segment. Existing files, including
    partial downloads, are left untouched.
    """
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("filename must be a non-empty string")
    if filename in {".", ".."} or Path(filename).name != filename:
        raise ValueError("filename must be a single path segment")

    destination = raw_dir / filename
    if destination.exists():
        raise FileExistsError(f"Refusing to overwrite original data: {destination}")
    return destination
