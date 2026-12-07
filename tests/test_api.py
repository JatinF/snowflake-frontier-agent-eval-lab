from tests.conftest import auth


def test_ask_and_approval_routes(client) -> None:
    denied = client.post("/api/v1/ask", json={"question": "hello"})
    assert denied.status_code == 401
    asked = client.post(
        "/api/v1/ask",
        headers=auth("lab-analyst"),
        json={"question": "Submit a remediation for the leading denial reason."},
    )
    assert asked.status_code == 200
    case_id = asked.json()["payload"]["draft"]["case_id"]
    blocked = client.post(
        f"/api/v1/approvals/{case_id}/decision",
        headers=auth("lab-analyst"),
        json={"decision": "approve"},
    )
    assert blocked.status_code == 403
    ok = client.post(
        f"/api/v1/approvals/{case_id}/decision",
        headers=auth("lab-approver"),
        json={"decision": "approve"},
    )
    assert ok.status_code == 200
    assert ok.json()["opened"]["status"] == "open"
    gates = client.get("/api/v1/gates").json()
    assert gates["cortex-agents"] == "not-run"
    assert gates["credentials_sent"] == "false"
