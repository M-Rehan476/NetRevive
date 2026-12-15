"""Persist read-only fault observations without creating duplicate incidents."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

from netrevive.detection import FAULTS


KNOWN_FAULT_TYPES = {item[0] for item in FAULTS}


def record_detection(connection: sqlite3.Connection, result: dict) -> dict:
    """Open, refresh, or resolve observations from one complete router read.

    Blocked detection is uncertain and leaves existing incidents unchanged.
    Router/API errors must be handled before calling this function.
    """
    status = result.get("status")
    if status == "blocked":
        return {"opened": [], "still_open": [], "resolved": []}
    if status not in ("healthy", "fault"):
        raise ValueError("Unknown detection status")
    faults = result.get("faults")
    if not isinstance(faults, list) or (status == "healthy" and faults) or (status == "fault" and not faults):
        raise ValueError("Detection status and faults disagree")

    keys = set()
    for fault in faults:
        if fault.get("type") not in KNOWN_FAULT_TYPES or not fault.get("resource_id"):
            raise ValueError("Unsupported fault")
        key = (fault["type"], fault["resource_id"])
        if key in keys:
            raise ValueError("Duplicate fault in one detection pass")
        keys.add(key)

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    changes = {"opened": [], "still_open": [], "resolved": []}
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        open_rows = connection.execute(
            """SELECT id, fault_type, resource_id, recovery_started_at, recovery_finished_at
               FROM incidents WHERE status = 'observed'"""
        ).fetchall()
        open_by_key = {(row["fault_type"], row["resource_id"]): row["id"] for row in open_rows}

        for fault in faults:
            key = (fault["type"], fault["resource_id"])
            incident_id = open_by_key.get(key)
            if incident_id is not None:
                connection.execute(
                    "UPDATE incidents SET last_seen_at = ? WHERE id = ?", (now, incident_id)
                )
                changes["still_open"].append(incident_id)
            else:
                cursor = connection.execute(
                    """INSERT INTO incidents
                       (fault_type, resource_id, detected_at, last_seen_at, status,
                        previous_json, expected_json)
                       VALUES (?, ?, ?, ?, 'observed', ?, ?)""",
                    (fault["type"], fault["resource_id"], now, now,
                     json.dumps({fault["property"]: fault["actual"]}),
                     json.dumps({fault["property"]: fault["expected"]})),
                )
                changes["opened"].append(cursor.lastrowid)

        for key, incident_id in open_by_key.items():
            if key not in keys:
                row = next(row for row in open_rows if row["id"] == incident_id)
                if row["recovery_started_at"] and not row["recovery_finished_at"]:
                    continue
                connection.execute(
                    """UPDATE incidents SET status = 'resolved', resolved_at = ?
                       WHERE id = ?""",
                    (now, incident_id),
                )
                changes["resolved"].append(incident_id)
    return changes
