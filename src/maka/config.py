"""Configuration loading for MAKA."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "configs"


class Config(dict):
    """Dict with attribute access and dotted get()."""

    def __getattr__(self, item: str) -> Any:
        try:
            return wrap(self[item])
        except KeyError as exc:  # pragma: no cover - defensive
            raise AttributeError(str(exc)) from exc

    def get_path(self, dotted: str, default: Any = None) -> Any:
        node: Any = self
        for part in dotted.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node


def wrap(obj: Any) -> Any:
    if isinstance(obj, dict) and not isinstance(obj, Config):
        return Config(obj)
    return obj


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def load_config(name: str = "default") -> Config:
    return Config(load_yaml(CONFIG_DIR / f"{name}.yaml"))


def load_model_profiles() -> Config:
    return Config(load_yaml(CONFIG_DIR / "model_profiles.yaml"))


def project_path(*parts: str) -> Path:
    return PROJECT_ROOT.joinpath(*parts)


_CONFIG_CACHE: dict[str, Config] = {}


def get_config(name: str = "default") -> Config:
    if name not in _CONFIG_CACHE:
        _CONFIG_CACHE[name] = load_config(name)
    return copy.deepcopy(_CONFIG_CACHE[name])
