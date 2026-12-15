"""Dashboard tests do not contact the real router."""

from netrevive import dashboard
from netrevive.database import connect, initialize
from netrevive.routeros import RouterError


def make_app(tmp_path, monkeypatch):
    path = tmp_path / "dashboard.sqlite3"
    monkeypatch.setattr(dashboard, "connect", lambda: connect(path))
    with connect(path) as db:
        initialize(db)
    return dashboard.create_app()


def test_local_dashboard_exposes_separate_unknown_states(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch)
    client = app.test_client()
    assert client.get("/").status_code == 200
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.get_json()
    assert data["live"]["reachability"] == "not_checked"
    assert data["live"]["configuration"] == "unknown"
    assert data["live"]["client_connectivity"] == "not_measured"
    assert data["controls"]["automation_mode"] == "monitor_only"


def test_state_changes_require_csrf_and_reject_arbitrary_fault(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch)
    client = app.test_client()
    client.get("/")
    assert client.post("/api/control", json={"key": "automation_mode", "value": "manual"}).status_code == 403
    with client.session_transaction() as session:
        token = session["csrf_token"]
    headers = {"X-CSRF-Token": token}
    assert client.post("/api/recover", json={"fault_type": "ip/service"}, headers=headers).status_code == 400
    assert client.post("/api/control", json={"key": "automation_mode", "value": "automatic"},
                       headers=headers).status_code == 400
    assert client.post("/api/control", json={"key": "automation_mode", "value": "manual"},
                       headers=headers).status_code == 200
    assert client.get("/api/status").get_json()["controls"]["automation_mode"] == "manual"


def test_automatic_mode_needs_exact_confirmation_and_recovery_settings(tmp_path, monkeypatch):
    def no_recovery_account():
        raise RouterError("Recovery account missing in test")
    monkeypatch.setattr(dashboard, "load_recovery_settings", no_recovery_account)
    app = make_app(tmp_path, monkeypatch)
    client = app.test_client()
    client.get("/")
    with client.session_transaction() as session:
        headers = {"X-CSRF-Token": session["csrf_token"]}
    response = client.post("/api/control", json={"key": "automation_mode", "value": "automatic",
                                                "confirmation": "ENABLE AUTOMATIC RECOVERY"}, headers=headers)
    assert response.status_code == 400
    assert client.get("/api/status").get_json()["controls"]["automation_mode"] == "monitor_only"


def test_rejects_nonlocal_host(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch)
    assert app.test_client().get("/", headers={"Host": "untrusted.example"}).status_code == 403
