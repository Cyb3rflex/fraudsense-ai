import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check_no_model():
    """Test health endpoint responds immediately (whether model is loaded or not)."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "model_loaded" in data

def test_predict_validation_error():
    """Test the validation constraints of the predict endpoint."""
    bad_payload = {
        "transaction_id": "txn_123",
         # missing user_id
        "amount": -50.0, # invalid negative amount
        "merchant_category": "retail",
        "device_id": "dev_123",
        "ip_address": "127", # invalid if we added strict IP checks, but we accept string here
        "location_country": "USA", # too long, expects 2 chars
        "time_since_last_txn": -10, # invalid
        "velocity_24h": -1 # invalid
    }
    
    response = client.post("/api/v1/predict", json=bad_payload)
    assert response.status_code == 422 # Unprocessable Entity
    
    errors = response.json()["detail"]
    assert len(errors) > 0 # Should have multiple validation failures

def test_predict_no_model_fails():
    """Test prediction fails gracefully if model hasn't been trained/loaded."""
    # This assumes the test runs before `scripts/train.py` creates the artifact
    payload = {
        "transaction_id": "txn_12345",
        "user_id": "user_999",
        "amount": 100.0,
        "merchant_category": "food",
        "device_id": "dev_xyz",
        "ip_address": "1.1.1.1",
        "location_country": "US",
        "time_since_last_txn": 3600,
        "velocity_24h": 1
    }
    
    # Check if a model is actually loaded in the app instance first to conditionally run
    from app.services.prediction_service import prediction_service
    if prediction_service.model is None:
        response = client.post("/api/v1/predict", json=payload)
        assert response.status_code == 503
        assert "Model is not loaded" in response.json()["detail"]
