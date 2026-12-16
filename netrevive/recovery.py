"""Narrow, explicitly controlled repair of one approved configuration property."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from time import perf_counter

from netrevive.controls import assert_recovery_allowed, get_controls
from netrevive.database import get_baseline
from netrevive.detection import detect_faults
from netrevive.incidents import record_detection
from netrevive.snapshot import build_snapshot


COOLDOWN_SECONDS = 60
MAX_ATTEMPTS = 3


class RecoveryBlocked(Exception):
    """A safety or control check stopped the repair before a router write."""


class IncidentDeferred(RecoveryBlocked):
    """This fault cannot be repaired this poll, but another one may be eligible."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _reserve(db: sqlite3.Connection, fault: dict, source: str) -> int:
    """Reserve an existing observed incident against concurrent repair attempts."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        try:
            assert_recovery_allowed(get_controls(db), source)
        except ValueError as exc:
            raise RecoveryBlocked(str(exc)) from None
        row = db.execute(
            """SELECT id, attempt_count, recovery_started_at, recovery_finished_at
               FROM incidents WHERE fault_type=? AND resource_id=? AND status='observed'""",
            (fault["type"], fault["resource_id"]),
        ).fetchone()
        if row is None:
            raise IncidentDeferred("Observed incident is no longer open")
        if row["attempt_count"] >= MAX_ATTEMPTS:
            raise IncidentDeferred("Attempt limit reached for this incident")
        last_start = row["recovery_started_at"]
        last_finish = row["recovery_finished_at"]
        if last_start:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(last_start)).total_seconds()
            if not last_finish and age < 120:
                raise IncidentDeferred("Another repair attempt may still be running")
            if last_finish and age < COOLDOWN_SECONDS:
                raise IncidentDeferred("Repair cooldown is active")
        db.execute(
            """UPDATE incidents SET recovery_started_at=?, recovery_finished_at=NULL,
               attempt_count=attempt_count+1, action=?, error_message=NULL
               WHERE id=?""",
            (_utc_now(), f"{source}: restore {fault['property']} on {fault['resource']}", row["id"]),
        )
        return row["id"]


def recover_one(db: sqlite3.Connection, reader, writer, fault_type: str, *, source: str = "manual") -> dict:
    """Re-read, confirm, PATCH one property, and verify from a separate read.

    The reader and writer are fixed-endpoint clients. No browser-provided RouterOS
    path, record ID, or property reaches the writer.
    """
    baseline_row = get_baseline(db)
    if baseline_row is None:
        raise RecoveryBlocked("No approved baseline")
    try:
        assert_recovery_allowed(get_controls(db), source)
    except ValueError as exc:
        raise RecoveryBlocked(str(exc)) from None

    baseline = baseline_row["snapshot"]
    before = build_snapshot(reader.snapshot())
    detected = detect_faults(before, baseline)
    if detected["status"] == "blocked":
        raise RecoveryBlocked("Router identity or unrelated configuration changed")
    fault = next((item for item in detected["faults"] if item["type"] == fault_type), None)
    if fault is None:
        raise IncidentDeferred("Requested fault is not present on the live router")
    record_detection(db, detected)
    incident_id = _reserve(db, fault, source)

    started = perf_counter()
    write_error = None
    try:
        writer.restore(fault)
    except Exception as exc:
        write_error = str(exc)

    try:
        after = build_snapshot(reader.snapshot())
        verified = detect_faults(after, baseline)
        config_verified = (verified["status"] != "blocked" and
                           all(item["type"] != fault_type for item in verified["faults"]))
    except Exception as exc:
        verified = None
        config_verified = False
        write_error = write_error or f"Readback unavailable: {type(exc).__name__}"

    finished = _utc_now()
    duration_ms = int((perf_counter() - started) * 1000)
    with db:
        db.execute(
            """UPDATE incidents SET recovery_finished_at=?, duration_ms=?,
               config_verified=?, status=?, resolved_at=?, error_message=?
               WHERE id=?""",
            (finished, duration_ms, int(config_verified),
             "resolved" if config_verified else "observed",
             finished if config_verified else None, write_error, incident_id),
        )
        db.execute(
            """INSERT INTO verifications(incident_id, checked_at, kind, result, details_json)
               VALUES (?, ?, 'configuration', ?, ?)""",
            (incident_id, finished, "pass" if config_verified else "fail",
             json.dumps({"fault_type": fault_type,
                         "readback_status": verified["status"] if verified else "unavailable"})),
        )
    return {"incident_id": incident_id, "config_verified": config_verified,
            "client_verified": None, "duration_ms": duration_ms, "error": write_error}


def recover_next(db: sqlite3.Connection, reader, writer, faults: list[dict]) -> dict | None:
    """Attempt one automatic write per poll while skipping ineligible incidents."""
    first_deferred = None
    for fault in faults:
        try:
            return recover_one(db, reader, writer, fault["type"], source="automatic")
        except IncidentDeferred as exc:
            if first_deferred is None:
                first_deferred = exc
    if first_deferred is not None:
        raise first_deferred
    return None
