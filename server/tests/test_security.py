import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.complaint import Complaint
from app.utils.security import create_access_token

client = TestClient(app)

def test_role_based_security_and_complaint_access():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    officer = db.query(User).filter(User.role == "officer").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    complaint = db.query(Complaint).first()
    
    if not (admin and officer and citizen and complaint):
        db.close()
        pytest.skip("Required users or complaint not present in database.")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})
    officer_token = create_access_token({"sub": str(officer.id), "role": officer.role})
    citizen_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})

    # 1. Citizen cannot access admin complaints
    res_cit_admin = client.get("/admin/complaints", headers={"Authorization": f"Bearer {citizen_token}"})
    assert res_cit_admin.status_code == 403

    # 2. Officer cannot access admin complaints
    res_off_admin = client.get("/admin/complaints", headers={"Authorization": f"Bearer {officer_token}"})
    assert res_off_admin.status_code == 403

    # 3. Citizen cannot update department
    res_cit_dept = client.patch(
        f"/admin/complaints/{complaint.complaint_id}/department",
        json={"department_name": "General Municipal Services"},
        headers={"Authorization": f"Bearer {citizen_token}"}
    )
    assert res_cit_dept.status_code == 403

    # 4. Officer cannot update department
    res_off_dept = client.patch(
        f"/admin/complaints/{complaint.complaint_id}/department",
        json={"department_name": "General Municipal Services"},
        headers={"Authorization": f"Bearer {officer_token}"}
    )
    assert res_off_dept.status_code == 403

    # 5. Admin can update department and priority
    res_adm_dept = client.patch(
        f"/admin/complaints/{complaint.complaint_id}/department",
        json={"department_name": "Sanitation & Waste Management", "remarks": "Day 11 verification"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res_adm_dept.status_code == 200
    assert res_adm_dept.json()["department_name"] == "Sanitation & Waste Management"

    res_adm_prio = client.patch(
        f"/admin/complaints/{complaint.complaint_id}/priority",
        json={"priority": "High"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res_adm_prio.status_code == 200
    assert res_adm_prio.json()["priority"] == "High"

    db.close()
