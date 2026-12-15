"""SQLite storage for snapshots, approved baseline, settings and incidents."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_DATABASE = Path("netrevive.sqlite3")


def connect(path: Path = DEFAULT_DATABASE) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize(connection: sqlite3.Connection) -> None:
    with connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY,
                captured_at TEXT NOT NULL,
                router_identity TEXT,
                router_version TEXT,
                configuration_healthy INTEGER NOT NULL CHECK (configuration_healthy IN (0, 1)),
                resources_json TEXT NOT NULL,
                checks_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS approved_baseline (
                singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                snapshot_id INTEGER NOT NULL REFERENCES snapshots(id),
                approved_at TEXT NOT NULL,
                approval_note TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY,
                fault_type TEXT NOT NULL,
                resource_id TEXT NOT NULL,
                detected_at TEXT NOT NULL,
                last_seen_at TEXT,
                resolved_at TEXT,
                status TEXT NOT NULL,
                previous_json TEXT NOT NULL,
                expected_json TEXT NOT NULL,
                action TEXT,
                attempt_count INTEGER NOT NULL DEFAULT 0,
                recovery_started_at TEXT,
                recovery_finished_at TEXT,
                duration_ms INTEGER,
                config_verified INTEGER CHECK (config_verified IN (0, 1)),
                client_verified INTEGER CHECK (client_verified IN (0, 1)),
                error_message TEXT
            );
            CREATE TABLE IF NOT EXISTS verifications (
                id INTEGER PRIMARY KEY,
                incident_id INTEGER NOT NULL REFERENCES incidents(id),
                checked_at TEXT NOT NULL,
                kind TEXT NOT NULL CHECK (kind IN ('configuration', 'client')),
                result TEXT NOT NULL,
                details_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS client_checks (
                id INTEGER PRIMARY KEY,
                checked_at TEXT NOT NULL,
                recorded_at TEXT NOT NULL,
                address TEXT NOT NULL,
                gateway TEXT NOT NULL,
                gateway_ping INTEGER NOT NULL CHECK (gateway_ping IN (0, 1)),
                internet_ping INTEGER NOT NULL CHECK (internet_ping IN (0, 1)),
                dns_ok INTEGER NOT NULL CHECK (dns_ok IN (0, 1)),
                result TEXT NOT NULL CHECK (result IN ('healthy', 'degraded')),
                incident_id INTEGER UNIQUE REFERENCES incidents(id)
            );
        """)
        connection.executemany(
            "INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)",
            [("automation_mode", "monitor_only"), ("paused", "false"),
             ("emergency_stop", "false")],
        )
        # Existing Phase 5 databases predate these incident timestamps.
        incident_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(incidents)")
        }
        for name in ("last_seen_at", "resolved_at"):
            if name not in incident_columns:
                connection.execute(f"ALTER TABLE incidents ADD COLUMN {name} TEXT")
        if "attempt_count" not in incident_columns:
            connection.execute("ALTER TABLE incidents ADD COLUMN attempt_count INTEGER NOT NULL DEFAULT 0")
        client_columns = {row["name"] for row in connection.execute("PRAGMA table_info(client_checks)")}
        if "incident_id" not in client_columns:
            connection.execute("ALTER TABLE client_checks ADD COLUMN incident_id INTEGER REFERENCES incidents(id)")
            for row in connection.execute(
                "SELECT incident_id, details_json FROM verifications WHERE kind='client'"
            ):
                check_id = json.loads(row["details_json"]).get("client_check_id")
                if type(check_id) is int:
                    connection.execute(
                        "UPDATE client_checks SET incident_id=? WHERE id=? AND incident_id IS NULL",
                        (row["incident_id"], check_id),
                    )
        connection.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS one_incident_per_client_check "
            "ON client_checks(incident_id) WHERE incident_id IS NOT NULL"
        )
        connection.execute(
            """CREATE UNIQUE INDEX IF NOT EXISTS one_open_incident_per_fault
               ON incidents(fault_type, resource_id) WHERE status = 'observed'"""
        )


def save_snapshot(connection: sqlite3.Connection, snapshot: dict) -> int:
    with connection:
        cursor = connection.execute(
            """INSERT INTO snapshots
               (captured_at, router_identity, router_version, configuration_healthy,
                resources_json, checks_json) VALUES (?, ?, ?, ?, ?, ?)""",
            (snapshot["captured_at"], snapshot["router_identity"],
             snapshot["router_version"], int(snapshot["configuration_healthy"]),
             json.dumps(snapshot["resources"], sort_keys=True),
             json.dumps(snapshot["checks"], sort_keys=True)),
        )
        return cursor.lastrowid


def get_snapshot(connection: sqlite3.Connection, snapshot_id: int) -> dict | None:
    row = connection.execute("SELECT * FROM snapshots WHERE id = ?", (snapshot_id,)).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"], "captured_at": row["captured_at"],
        "router_identity": row["router_identity"],
        "router_version": row["router_version"],
        "configuration_healthy": bool(row["configuration_healthy"]),
        "resources": json.loads(row["resources_json"]),
        "checks": json.loads(row["checks_json"]),
    }


def get_baseline(connection: sqlite3.Connection) -> dict | None:
    row = connection.execute(
        "SELECT snapshot_id, approved_at, approval_note FROM approved_baseline WHERE singleton = 1"
    ).fetchone()
    if row is None:
        return None
    return {"snapshot": get_snapshot(connection, row["snapshot_id"]),
            "approved_at": row["approved_at"], "approval_note": row["approval_note"]}


def approve_baseline(
    connection: sqlite3.Connection, snapshot_id: int, *, approval_note: str
) -> None:
    """Only call after explicit student approval of the displayed snapshot ID."""
    if not approval_note.strip():
        raise ValueError("An explicit approval note is required")
    snapshot = get_snapshot(connection, snapshot_id)
    if snapshot is None or not snapshot["configuration_healthy"]:
        raise ValueError("Only an existing healthy snapshot can become the baseline")
    latest_id = connection.execute("SELECT MAX(id) FROM snapshots").fetchone()[0]
    if latest_id != snapshot_id:
        raise ValueError("Only the most recent snapshot can become the baseline")
    with connection:
        connection.execute(
            """INSERT INTO approved_baseline(singleton, snapshot_id, approved_at, approval_note)
               VALUES (1, ?, ?, ?)
               ON CONFLICT(singleton) DO UPDATE SET snapshot_id=excluded.snapshot_id,
               approved_at=excluded.approved_at, approval_note=excluded.approval_note""",
            (snapshot_id, datetime.now(timezone.utc).isoformat(timespec="seconds"),
             approval_note.strip()),
        )
