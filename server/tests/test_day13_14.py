import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.complaint import Complaint
from app.models.complaint_activity import ComplaintActivity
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

def test_day13_activity_lifecycle_and_access_control():
    db = SessionLocal()
    citizen1 = db.query(User).filter(User.role == "citizen").first()
    other_citizens = db.query(User).filter(User.role == "citizen", User.id != citizen1.id).all()
    if not citizen1 or not other_citizens:
        db.close()
        pytest.skip("Multiple citizens needed for test")
    
    citizen2 = other_citizens[0]
    admin = db.query(User).filter(User.role == "admin").first()

    cit1_token = create_access_token({"sub": str(citizen1.id), "role": citizen1.role})
    cit2_token = create_access_token({"sub": str(citizen2.id), "role": citizen2.role})
    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})

    # 1. Citizen 1 creates a complaint
    complaint_payload = {
        "title": "Broken pipe leaking on street",
        "description": "Continuous water leakage causing hazard for traffic and pedestrians.",
        "category": "Water Supply",
        "location": "Sector 4 Main Road",
        "priority": "Normal"
    }
    create_res = client.post("/complaints/", json=complaint_payload, headers={"Authorization": f"Bearer {cit1_token}"})
    assert create_res.status_code == 201
    created_data = create_res.json()
    cid = created_data["complaint_id"]

    # 2. Check activities for newly created complaint
    act_res = client.get(f"/complaints/{cid}/activities", headers={"Authorization": f"Bearer {cit1_token}"})
    assert act_res.status_code == 200
    activities = act_res.json()
    assert len(activities) >= 1
    assert any(a["activity_type"] == "COMPLAINT_SUBMITTED" for a in activities)

    # 3. Citizen 2 tries to view Citizen 1's activities -> 403 Forbidden
    unauthorized_res = client.get(f"/complaints/{cid}/activities", headers={"Authorization": f"Bearer {cit2_token}"})
    assert unauthorized_res.status_code == 403

    # 4. Admin updates priority
    priority_res = client.patch(f"/admin/complaints/{cid}/priority", json={"priority": "High", "remarks": "Critical pipeline"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert priority_res.status_code == 200

    # 5. Admin updates department (from Water Supply & Sewage Board to Roads & Infrastructure Department)
    dept_res = client.patch(f"/admin/complaints/{cid}/department", json={"department_name": "Roads & Infrastructure Department", "remarks": "Routing to roads department"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert dept_res.status_code == 200

    # 6. Verify activities recorded priority and department changes
    act_res2 = client.get(f"/complaints/{cid}/activities", headers={"Authorization": f"Bearer {cit1_token}"})
    assert act_res2.status_code == 200
    types = [a["activity_type"] for a in act_res2.json()]
    assert "PRIORITY_CHANGED" in types
    assert "DEPARTMENT_CHANGED" in types

    db.close()

def test_day14_analytics_apis():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    officer = db.query(User).filter(User.role == "officer").first()
    if not (admin and citizen):
        db.close()
        pytest.skip("Admin or citizen missing")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})
    citizen_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})
    officer_token = create_access_token({"sub": str(officer.id), "role": officer.role}) if officer else None

    # Summary
    res = client.get("/admin/analytics/summary", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    data = res.json()
    assert "total_complaints" in data
    assert "pending_complaints" in data
    assert "resolved_complaints" in data
    assert "high_priority_complaints" in data
    assert "critical_priority_complaints" in data

    # Status distribution
    res_status = client.get("/admin/analytics/status-distribution", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_status.status_code == 200
    assert isinstance(res_status.json(), list)

    # Category distribution
    res_cat = client.get("/admin/analytics/category-distribution", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_cat.status_code == 200
    assert isinstance(res_cat.json(), list)

    # Department distribution
    res_dept = client.get("/admin/analytics/department-distribution", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_dept.status_code == 200
    assert isinstance(res_dept.json(), list)

    # Resolution performance
    res_perf = client.get("/admin/analytics/resolution-performance", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_perf.status_code == 200
    perf_data = res_perf.json()
    assert "resolution_percentage" in perf_data
    assert "average_resolution_hours" in perf_data
    assert "fastest_resolution_hours" in perf_data
    assert "overdue_complaints" in perf_data

    # Officer performance
    res_off = client.get("/admin/analytics/officer-performance", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_off.status_code == 200
    assert isinstance(res_off.json(), list)

    # Monthly trends (valid and invalid filters)
    res_trends = client.get("/admin/analytics/monthly-trends?months_count=6", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_trends.status_code == 200
    assert len(res_trends.json()) == 6

    # Invalid query filter (months_count > 24)
    res_invalid_trends = client.get("/admin/analytics/monthly-trends?months_count=50", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_invalid_trends.status_code == 422

    # Security check: citizen forbidden
    res_cit = client.get("/admin/analytics/summary", headers={"Authorization": f"Bearer {citizen_token}"})
    assert res_cit.status_code == 403

    # Security check: officer forbidden
    if officer_token:
        res_off_sec = client.get("/admin/analytics/summary", headers={"Authorization": f"Bearer {officer_token}"})
        assert res_off_sec.status_code == 403

    db.close()
