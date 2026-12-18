import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.complaint import Complaint
from app.utils.security import create_access_token

client = TestClient(app)

def test_day13_activities_api():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    complaint = db.query(Complaint).first()
    if not (admin and complaint):
        db.close()
        pytest.skip("Admin or complaint missing")

    token = create_access_token({"sub": str(admin.id), "role": admin.role})
    res = client.get(f"/complaints/{complaint.complaint_id}/activities", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert isinstance(res.json(), list)
    db.close()

def test_day14_analytics_apis():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    if not (admin and citizen):
        db.close()
        pytest.skip("Admin or citizen missing")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})
    citizen_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})

    # Summary
    res = client.get("/admin/analytics/summary", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    data = res.json()
    assert "total_complaints" in data
    assert "pending_complaints" in data
    assert "resolved_complaints" in data

    # Department distribution
    res_dept = client.get("/admin/analytics/department-distribution", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_dept.status_code == 200
    assert isinstance(res_dept.json(), list)

    # Resolution performance
    res_perf = client.get("/admin/analytics/resolution-performance", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_perf.status_code == 200
    assert "resolution_percentage" in res_perf.json()

    # Officer performance
    res_off = client.get("/admin/analytics/officer-performance", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_off.status_code == 200
    assert isinstance(res_off.json(), list)

    # Monthly trends
    res_trends = client.get("/admin/analytics/monthly-trends?months_count=6", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_trends.status_code == 200
    assert len(res_trends.json()) == 6

    # Security check: citizen forbidden
    res_cit = client.get("/admin/analytics/summary", headers={"Authorization": f"Bearer {citizen_token}"})
    assert res_cit.status_code == 403

    db.close()
