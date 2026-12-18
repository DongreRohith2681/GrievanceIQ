import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.ml_service import ml_service

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_ml_service_loaded():
    # Ensure models are loaded or mocked for test
    if not ml_service.nyc_loaded:
        ml_service.load_models()
    # If artifact files exist, they should load successfully
    assert ml_service.nyc_model_path.exists() == ml_service.nyc_loaded
    assert ml_service.bmc_model_path.exists() == ml_service.bmc_loaded

def test_predict_nyc_endpoint():
    if not ml_service.nyc_loaded:
        pytest.skip("NYC model artifact not loaded")
    
    response = client.post(
        "/ml/predict/nyc",
        json={"description": "Large pothole on the main road creating severe traffic hazard."}
    )
    assert response.status_code == 200
    data = response.json()
    assert "predicted_category" in data
    assert isinstance(data["predicted_category"], str)
    assert len(data["predicted_category"]) > 0

def test_predict_bmc_endpoint():
    if not ml_service.bmc_loaded:
        pytest.skip("BMC model artifact not loaded")
    
    payload = {
        "year": 2024,
        "month": 6,
        "is_monsoon_season": 1,
        "complaint_time_of_day": "Morning",
        "ward_code": "W01",
        "ward_area": "Colaba",
        "zone": "Zone 1",
        "ward_type": "Urban",
        "population_density": 15000.0,
        "ward_slum_percentage": 10.0,
        "complaint_channel": "Mobile App",
        "severity": "Medium",
        "has_photo_evidence": 1,
        "has_gps_location": 1,
        "media_attention": 0,
        "politically_sensitive": 0,
        "complainant_type": "Citizen",
        "property_type": "Residential",
        "repeat_complainant": 0,
        "prior_complaints_count": 0,
        "contractor_category": "Internal",
        "infrastructure_age_years": 5.0,
        "months_since_last_maintained": 12.0
    }
    response = client.post("/ml/predict/bmc", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predicted_category" in data
    assert isinstance(data["predicted_category"], str)
    assert len(data["predicted_category"]) > 0

def test_predict_nyc_invalid():
    # Missing description or invalid payload
    response = client.post("/ml/predict/nyc", json={})
    assert response.status_code == 422
