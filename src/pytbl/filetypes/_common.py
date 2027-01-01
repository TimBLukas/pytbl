"""Helpers shared by the file-format modules."""

from __future__ import annotations

import os
from pathlib import Path


def normalize_path(path: str | os.PathLike[str]) -> Path:
    """Convert a string or path-like object to a ``Path``.

    Raises:
        TypeError: If ``path`` is not a string or path-like object.
    """
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError(f"Expected str or os.PathLike, got {type(path).__name__}")
    return Path(path)


def file_signature(path: Path) -> tuple[int, int] | None:
    """Return ``(mtime_ns, size)`` for ``path``, or ``None`` if it is missing.

    Used by the read caches to detect changes on disk. Nanosecond mtime plus
    size catches rewrites that a float ``st_mtime`` comparison can miss.
    """
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return (stat.st_mtime_ns, stat.st_size)
