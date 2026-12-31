from fastapi.testclient import TestClient


def test_list_breaks(client: TestClient) -> None:
    response = client.get("/api/breaks")
    assert response.status_code == 200
    assert len(response.json()) == 6


def test_get_break_not_found(client: TestClient) -> None:
    assert client.get("/api/breaks/NOPE").status_code == 404


def test_triage_break_returns_structured_result(client: TestClient) -> None:
    response = client.post("/api/breaks/BRK-0001/triage")
    assert response.status_code == 200
    body = response.json()
    assert body["break_type"] == "ssi_mismatch"
    assert set(body) >= {"break_type", "severity", "missing_fields", "next_step", "confidence"}


def test_ssi_endpoint_masks_account_number(client: TestClient) -> None:
    body = client.get("/api/ssi/CP-001").json()
    assert body["account_number"].endswith("5566")
    assert "0011223344" not in body["account_number"]
