from fastapi.testclient import TestClient

from app import app


def test_scenarios_and_health():
    with TestClient(app) as client:
        assert client.get("/api/health").json()["status"] == "ok"
        assert len(client.get("/api/scenarios").json()) == 3


def test_simulation_has_timeline_and_safety_metrics():
    with TestClient(app) as client:
        response = client.post("/api/simulate", json={"scenario_id": "pedestrian", "speed_kph": 48, "weather": "rain"})
    body = response.json()
    assert response.status_code == 200
    assert len(body["observation"]["timeline"]) == 8
    assert body["metrics"]["minimum_ttc_s"] > 0
    assert isinstance(body["metrics"]["safe"], bool)


def test_unknown_scenario_is_rejected():
    with TestClient(app) as client:
        response = client.post("/api/simulate", json={"scenario_id": "unknown"})
    assert response.status_code == 422
