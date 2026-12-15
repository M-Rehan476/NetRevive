"""Local NetRevive dashboard and explicit state-changing controls."""

from __future__ import annotations

import secrets
import threading
import json

from flask import Flask, jsonify, render_template, request, session

from netrevive.controls import get_controls, set_control
from netrevive.client_diagnostics import latest as latest_client_check
from netrevive.client_diagnostics import save as save_client_check, verify_incident
from netrevive.database import connect, get_baseline, initialize
from netrevive.detection import FAULTS
from netrevive.recovery import RecoveryBlocked, recover_one
from netrevive.routeros import RouterError, RouterOSClient, RouterOSWriter
from netrevive.routeros import load_recovery_settings, load_settings
from netrevive.service import poll_once


POLL_SECONDS = 10


def create_app(*, start_monitor: bool = False) -> Flask:
    app = Flask(__name__)
    app.secret_key = secrets.token_bytes(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict")
    latest = {"reachability": "not_checked", "configuration": "unknown",
              "message": "Waiting for first poll", "client_connectivity": "not_measured"}
    lock = threading.Lock()

    @app.before_request
    def local_only():
        if request.host.split(":")[0] not in ("127.0.0.1", "localhost"):
            return jsonify({"error": "Localhost only"}), 403

    def csrf_ok() -> bool:
        supplied = request.headers.get("X-CSRF-Token", "")
        expected = session.get("csrf_token", "")
        return bool(expected and supplied and secrets.compare_digest(supplied, expected))

    def refresh():
        nonlocal latest
        result = poll_once()
        with lock:
            latest = result
        return result

    def monitor_loop():
        nonlocal latest
        while True:
            try:
                current = refresh()
                with connect() as db:
                    controls = get_controls(db)
                if (controls.get("automation_mode") == "automatic"
                        and current.get("configuration") == "fault"
                        and current.get("faults")):
                    settings = load_recovery_settings()
                    with connect() as db:
                        recover_one(db, RouterOSClient(load_settings()),
                                    RouterOSWriter(settings), current["faults"][0]["type"],
                                    source="automatic")
            except (RouterError, RecoveryBlocked, ValueError) as exc:
                with lock:
                    latest = {**latest, "automation_message": str(exc)}
            except Exception:
                with lock:
                    latest = {**latest, "automation_message": "Monitor error; inspect local logs"}
            threading.Event().wait(POLL_SECONDS)

    @app.get("/")
    def home():
        token = session.get("csrf_token") or secrets.token_urlsafe(32)
        session["csrf_token"] = token
        return render_template("index.html", csrf_token=token)

    @app.get("/api/status")
    def status():
        with lock:
            current = dict(latest)
        with connect() as db:
            initialize(db)
            controls = get_controls(db)
            rows = db.execute(
                """SELECT id, fault_type, resource_id, detected_at, last_seen_at,
                   resolved_at, status, action, duration_ms, config_verified,
                   client_verified, error_message FROM incidents ORDER BY id DESC LIMIT 30"""
            ).fetchall()
            counts = dict(db.execute(
                "SELECT status, COUNT(*) FROM incidents GROUP BY status"
            ).fetchall())
            snapshots = [dict(row) for row in db.execute(
                "SELECT id, captured_at, configuration_healthy FROM snapshots ORDER BY id DESC LIMIT 10"
            ).fetchall()]
            baseline = get_baseline(db)
            average_ms = db.execute(
                "SELECT AVG(duration_ms) FROM incidents WHERE config_verified=1 AND duration_ms IS NOT NULL"
            ).fetchone()[0]
            client_check = latest_client_check(db)
        current["client_connectivity"] = (client_check["result"] if client_check and
                                           client_check["fresh"] else
                                           "stale" if client_check else "not_measured")
        return jsonify({"live": current, "controls": controls,
                        "client_check": client_check,
                        "incidents": [dict(row) for row in rows], "incident_counts": counts,
                        "snapshots": snapshots,
                        "baseline_id": baseline["snapshot"]["id"] if baseline else None,
                        "average_recovery_ms": average_ms})

    @app.post("/api/refresh")
    def refresh_route():
        if not csrf_ok():
            return jsonify({"error": "Invalid request token"}), 403
        return jsonify(refresh())

    @app.post("/api/control")
    def control_route():
        if not csrf_ok():
            return jsonify({"error": "Invalid request token"}), 403
        data = request.get_json(silent=True) or {}
        key, value = data.get("key"), data.get("value")
        if key == "automation_mode" and value == "automatic":
            if data.get("confirmation") != "ENABLE AUTOMATIC RECOVERY":
                return jsonify({"error": "Type the exact automatic recovery confirmation"}), 400
            try:
                load_recovery_settings()
            except RouterError as exc:
                return jsonify({"error": str(exc)}), 400
        try:
            with connect() as db:
                initialize(db)
                set_control(db, key, value)
                controls = get_controls(db)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify(controls)

    @app.post("/api/client-check")
    def client_check_route():
        if not csrf_ok():
            return jsonify({"error": "Invalid request token"}), 403
        data = request.get_json(silent=True) or {}
        report_text = data.get("report", "")
        if not isinstance(report_text, str) or len(report_text) > 2048:
            return jsonify({"error": "Diagnostic report is too large"}), 400
        try:
            report = json.loads(report_text)
            with connect() as db:
                initialize(db)
                result = save_client_check(db, report)
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"result": result["result"], "checked_at": result["checked_at"]})

    @app.post("/api/verify-client")
    def verify_client_route():
        if not csrf_ok():
            return jsonify({"error": "Invalid request token"}), 403
        incident_id = (request.get_json(silent=True) or {}).get("incident_id")
        try:
            with connect() as db:
                initialize(db)
                result = verify_incident(db, incident_id)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 409
        return jsonify(result)

    @app.post("/api/recover")
    def recover_route():
        if not csrf_ok():
            return jsonify({"error": "Invalid request token"}), 403
        fault_type = (request.get_json(silent=True) or {}).get("fault_type")
        if fault_type not in {item[0] for item in FAULTS}:
            return jsonify({"error": "Unsupported fault"}), 400
        try:
            writer = RouterOSWriter(load_recovery_settings())
            with connect() as db:
                initialize(db)
                result = recover_one(db, RouterOSClient(load_settings()), writer, fault_type)
        except (RouterError, RecoveryBlocked) as exc:
            return jsonify({"error": str(exc)}), 409
        return jsonify(result)

    if start_monitor:
        threading.Thread(target=monitor_loop, daemon=True, name="netrevive-monitor").start()
    app.refresh_live = refresh
    return app


def main() -> None:
    app = create_app(start_monitor=True)
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
