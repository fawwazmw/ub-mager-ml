from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "ub-mager-ml"
    assert "uptime_seconds" in data
    assert "model_status" in data


def test_demand_endpoint_default():
    response = client.post("/api/v1/predict/demand", json={})
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert len(data["predictions"]) == 6
    assert data["model_type"] in ("prophet", "heuristic")


def test_demand_endpoint_custom_hours():
    response = client.post("/api/v1/predict/demand", json={"hours_ahead": 3})
    assert response.status_code == 200
    data = response.json()
    assert len(data["predictions"]) == 3


def test_demand_endpoint_validation():
    response = client.post("/api/v1/predict/demand", json={"hours_ahead": 0})
    assert response.status_code == 422

    response = client.post("/api/v1/predict/demand", json={"hours_ahead": 25})
    assert response.status_code == 422


def test_surge_endpoint():
    response = client.post("/api/v1/predict/surge", json={})
    assert response.status_code == 200
    data = response.json()
    assert "surge_multiplier" in data
    assert 1.0 <= data["surge_multiplier"] <= 2.0
    assert "demand_supply_ratio" in data
    assert "searching_rides" in data
    assert "available_drivers" in data


def test_heatmap_endpoint():
    response = client.post("/api/v1/predict/heatmap?days=7")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total_rides" in data
    assert "period_days" in data
