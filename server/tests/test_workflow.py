import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.workflow_service import get_department_for_category, get_allowed_transitions

client = TestClient(app)

def test_department_mapping():
    assert get_department_for_category("Road Maintenance") == "Roads & Infrastructure Department"
    assert get_department_for_category("Water Supply") == "Water Supply & Sewage Board"
    assert get_department_for_category("Unknown Category") == "General Municipal Services"

def test_workflow_transitions():
    assert "Assigned" in get_allowed_transitions("Submitted", "admin")
    assert "Resolved" in get_allowed_transitions("In Progress", "officer")
    assert get_allowed_transitions("Resolved", "admin") == ["Closed"]

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
