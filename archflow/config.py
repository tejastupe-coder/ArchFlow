from __future__ import annotations

import os
import tomllib
from pathlib import Path

DEFAULTS = {
    "general": {"max_results": 8, "show_categories": True, "theme": "dark"},
    "commands": {
        "terminal": "auto",
        "file_manager": "auto",
        "browser": "xdg-open",
    },
    "power": {
        "lock": "loginctl lock-session",
        "logout": "loginctl terminate-user $USER",
        "suspend": "systemctl suspend",
        "reboot": "systemctl reboot",
        "shutdown": "systemctl poweroff",
    },
}


def config_path() -> Path:
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "archflow" / "config.toml"


def load_config() -> dict:
    path = config_path()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_serialize_defaults(), encoding="utf-8")
    try:
        with path.open("rb") as handle:
            loaded = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError):
        loaded = {}

    merged = {section: values.copy() for section, values in DEFAULTS.items()}
    for section, values in loaded.items():
        if section in merged and isinstance(values, dict):
            merged[section].update(values)
    try:
        merged["general"]["max_results"] = max(
            1, min(30, int(merged["general"].get("max_results", 8)))
        )
    except (TypeError, ValueError):
        merged["general"]["max_results"] = 8

    if merged["general"].get("theme") not in {"dark", "light", "system"}:
        merged["general"]["theme"] = "dark"
    return merged


def _serialize_defaults() -> str:
    return """[general]
max_results = 8
show_categories = true
theme = "dark"

[commands]
terminal = "auto"
file_manager = "auto"
browser = "xdg-open"

[power]
lock = "loginctl lock-session"
logout = "loginctl terminate-user $USER"
suspend = "systemctl suspend"
reboot = "systemctl reboot"
shutdown = "systemctl poweroff"
"""
