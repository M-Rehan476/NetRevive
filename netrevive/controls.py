"""Persist recovery controls; monitor-only is the safe default."""

from __future__ import annotations

import sqlite3


MODES = ("monitor_only", "manual", "automatic")


def get_controls(db: sqlite3.Connection) -> dict[str, str]:
    return dict(db.execute("SELECT key, value FROM settings WHERE key IN "
                           "('automation_mode', 'paused', 'emergency_stop')").fetchall())


def set_control(db: sqlite3.Connection, key: str, value: str) -> None:
    if key == "automation_mode":
        if value not in MODES:
            raise ValueError("Unsupported automation mode")
    elif key in ("paused", "emergency_stop"):
        if value not in ("true", "false"):
            raise ValueError("Control must be true or false")
    else:
        raise ValueError("Unsupported control")
    with db:
        db.execute("UPDATE settings SET value = ? WHERE key = ?", (value, key))


def assert_recovery_allowed(controls: dict, source: str) -> None:
    if controls.get("emergency_stop") != "false":
        raise ValueError("Emergency stop blocks recovery")
    if controls.get("paused") != "false":
        raise ValueError("Recovery is paused")
    mode = controls.get("automation_mode")
    if source == "manual" and mode not in ("manual", "automatic"):
        raise ValueError("Select manual mode before repair")
    if source == "automatic" and mode != "automatic":
        raise ValueError("Automatic recovery is not enabled")
    if source not in ("manual", "automatic"):
        raise ValueError("Unsupported recovery source")
