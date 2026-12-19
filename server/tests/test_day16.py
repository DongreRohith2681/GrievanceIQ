import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.utils.security import create_access_token

client = TestClient(app)

def test_day16_officer_performance_apis():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    officer = db.query(User).filter(User.role == "officer").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    if not (admin and officer and citizen):
        db.close()
        pytest.skip("Users missing for Day 16 test")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})
    citizen_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})

    # 1. Summary API
    res_sum = client.get("/admin/officer-performance/summary", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_sum.status_code == 200
    sum_data = res_sum.json()
    assert "total_officers" in sum_data
    assert "active_officers" in sum_data
    assert "total_assigned_complaints" in sum_data

    # 2. Performance Table API
    res_list = client.get("/admin/officer-performance", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_list.status_code == 200
    list_data = res_list.json()
    assert isinstance(list_data, list)

    # 3. Workload Recommendation API
    res_work = client.get("/admin/officer-performance/workload", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_work.status_code == 200
    work_data = res_work.json()
    assert "officers" in work_data
    assert "recommended_officer_id" in work_data

    # 4. Officer Details API
    res_det = client.get(f"/admin/officer-performance/{officer.id}", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_det.status_code == 200
    det_data = res_det.json()
    assert "officer" in det_data
    assert "stats" in det_data
    assert "complaints" in det_data

    # 5. Security: Citizen Forbidden
    res_sec = client.get("/admin/officer-performance/summary", headers={"Authorization": f"Bearer {citizen_token}"})
    assert res_sec.status_code == 403

    db.close()
