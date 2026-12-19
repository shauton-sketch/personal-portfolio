"""Content loading utilities for structured bilingual JSON data."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

SUPPORTED_LANGS: tuple[str, ...] = ("zh", "en")
DEFAULT_LANG: str = "zh"

_cache: dict[str, tuple[float, dict[str, Any]]] = {}
_IS_VERCEL = bool(os.getenv("VERCEL"))


def load_content(lang: str) -> dict[str, Any]:
    """Load and return content dictionary for the given language code.

    In local development, reloads automatically when the JSON file changes.
    On Vercel (read-only serverless bundle), caches in memory after first read.
    """
    if lang not in SUPPORTED_LANGS:
        raise ValueError(f"Unsupported language: {lang}")

    json_path = DATA_DIR / f"{lang}.json"
    mtime = json_path.stat().st_mtime

    cached = _cache.get(lang)
    if cached and (_IS_VERCEL or cached[0] == mtime):
        return cached[1]

    with json_path.open("r", encoding="utf-8") as f:
        data: dict[str, Any] = json.load(f)

    _cache[lang] = (mtime, data)
    return data


def get_project_with_neighbors(
    lang: str, slug: str
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None]:
    """Return (project, prev_project, next_project) for a given slug."""
    content = load_content(lang)
    projects: list[dict[str, Any]] = content.get("projects", [])

    for idx, project in enumerate(projects):
        if project.get("slug") == slug:
            prev_project = projects[idx - 1] if idx > 0 else projects[-1] if len(projects) > 1 else None
            next_project = projects[(idx + 1) % len(projects)] if len(projects) > 1 else None
            return project, prev_project, next_project

    return None, None, None


def get_all_project_slugs(lang: str = DEFAULT_LANG) -> list[str]:
    """Return all project slugs for sitemap generation."""
    content = load_content(lang)
    return [item["slug"] for item in content.get("projects", [])]
