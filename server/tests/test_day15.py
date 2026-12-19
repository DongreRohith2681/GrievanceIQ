import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.complaint import Complaint
from app.models.complaint_activity import ComplaintActivity
from app.utils.security import create_access_token

client = TestClient(app)

def test_day15_advanced_search_and_filtering():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    if not (admin and citizen):
        db.close()
        pytest.skip("Admin or citizen missing")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})

    # Search by category
    res = client.get("/admin/complaints?search=Road", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    data = res.json()
    assert "items" in data
    assert "total" in data
    assert "pages" in data

    # Filtering by priority and status
    res_filt = client.get("/admin/complaints?priority=Normal&status=Submitted", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_filt.status_code == 200
    for item in res_filt.json()["items"]:
        assert item["priority"] == "Normal"
        assert item["status"] == "Submitted"

    # Sorting
    for sort_option in ["newest", "oldest", "priority", "recently_updated", "unresolved_first"]:
        res_sort = client.get(f"/admin/complaints?sort={sort_option}&page=1&page_size=5", headers={"Authorization": f"Bearer {admin_token}"})
        assert res_sort.status_code == 200
        assert len(res_sort.json()["items"]) <= 5

    db.close()


def test_day15_duplicate_detection_privacy():
    db = SessionLocal()
    citizen = db.query(User).filter(User.role == "citizen").first()
    if not citizen:
        db.close()
        pytest.skip("Citizen missing")

    token = create_access_token({"sub": str(citizen.id), "role": citizen.role})

    # Query with description similar to existing reports
    payload = {
        "title": "Water leakage",
        "description": "Continuous water leakage causing severe road damage and flooding.",
        "category": "Water Supply"
    }
    res = client.post("/complaints/check-duplicates", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    similar_items = res.json()
    assert isinstance(similar_items, list)

    for item in similar_items:
        # Verify NO Citizen PII is exposed
        assert "citizen" not in item
        assert "full_name" not in item
        assert "email" not in item
        assert "phone" not in item
        # Verify required fields
        assert "complaint_id" in item
        assert "similarity_score" in item
        assert "department_name" in item
        assert 0.0 <= item["similarity_score"] <= 1.0

    db.close()


def test_day15_escalation_workflow():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    if not (admin and citizen):
        db.close()
        pytest.skip("Admin or citizen missing")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})
    cit_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})

    # Citizen creates a high-priority complaint
    c_res = client.post("/complaints/", json={
        "title": "Severe transformer sparking",
        "description": "Dangerous exposed electrical sparking near residential apartments.",
        "category": "Electricity",
        "location": "Avenue 7 Substation",
        "priority": "High"
    }, headers={"Authorization": f"Bearer {cit_token}"})
    assert c_res.status_code == 201
    cid = c_res.json()["complaint_id"]

    # Citizen cannot escalate -> 403 Forbidden
    unauth_esc = client.post(f"/admin/complaints/{cid}/escalate", json={"reason": "Overdue"}, headers={"Authorization": f"Bearer {cit_token}"})
    assert unauth_esc.status_code == 403

    # Admin escalates complaint
    esc_res = client.post(f"/admin/complaints/{cid}/escalate", json={"reason": "Breached SLA turnaround duration"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert esc_res.status_code == 200
    esc_data = esc_res.json()
    assert esc_data["is_escalated"] is True
    assert esc_data["escalation_reason"] == "Breached SLA turnaround duration"

    # Avoid duplicate escalation events
    esc_repeat = client.post(f"/admin/complaints/{cid}/escalate", json={"reason": "Repeat"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert esc_repeat.status_code == 200
    assert esc_repeat.json()["message"] == "Complaint is already escalated"

    # Verify activity recorded
    act_res = client.get(f"/complaints/{cid}/activities", headers={"Authorization": f"Bearer {admin_token}"})
    activities = act_res.json()
    assert any(a["activity_type"] == "COMPLAINT_ESCALATED" for a in activities)

    db.close()


def test_day15_reopen_request_and_admin_approval():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == "admin").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    other_cit = db.query(User).filter(User.role == "citizen", User.id != citizen.id).first()
    if not (admin and citizen and other_cit):
        db.close()
        pytest.skip("Users missing")

    admin_token = create_access_token({"sub": str(admin.id), "role": admin.role})
    cit_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})
    other_cit_token = create_access_token({"sub": str(other_cit.id), "role": other_cit.role})

    # Create complaint
    c_res = client.post("/complaints/", json={
        "title": "Street drainage clogged",
        "description": "Drainage water accumulating and not flowing into storm drains.",
        "category": "Drainage",
        "location": "Street 12 Corner",
        "priority": "Normal"
    }, headers={"Authorization": f"Bearer {cit_token}"})
    assert c_res.status_code == 201
    cid = c_res.json()["complaint_id"]

    # 1. Cannot request reopen while Submitted -> 409
    reopen_fail = client.post(f"/complaints/{cid}/reopen-request", json={"reason": "Still not fixed"}, headers={"Authorization": f"Bearer {cit_token}"})
    assert reopen_fail.status_code == 409

    # Admin transitions to In Progress then Resolved
    client.patch(f"/admin/complaints/{cid}/status", json={"status": "In Progress", "remarks": "Starting work"}, headers={"Authorization": f"Bearer {admin_token}"})
    st_res = client.patch(f"/admin/complaints/{cid}/status", json={"status": "Resolved", "remarks": "Drain unblocked"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert st_res.status_code == 200

    # 2. Other citizen cannot request reopen for citizen 1's complaint -> 403 Forbidden
    other_reopen = client.post(f"/complaints/{cid}/reopen-request", json={"reason": "Intruder attempt"}, headers={"Authorization": f"Bearer {other_cit_token}"})
    assert other_reopen.status_code == 403

    # 3. Citizen requests reopen with valid reason
    reopen_ok = client.post(f"/complaints/{cid}/reopen-request", json={"reason": "Water started overflowing again after rain yesterday."}, headers={"Authorization": f"Bearer {cit_token}"})
    assert reopen_ok.status_code == 200
    assert reopen_ok.json()["reopen_requested"] is True

    # 4. Repeated request rejected -> 409
    reopen_dup = client.post(f"/complaints/{cid}/reopen-request", json={"reason": "Duplicate attempt"}, headers={"Authorization": f"Bearer {cit_token}"})
    assert reopen_dup.status_code == 409

    # 5. Citizen cannot approve reopen -> 403 Forbidden
    cit_appr = client.post(f"/admin/complaints/{cid}/reopen-approval", json={"approved": True, "remarks": "Self approval"}, headers={"Authorization": f"Bearer {cit_token}"})
    assert cit_appr.status_code == 403

    # 6. Admin approves reopening
    admin_appr = client.post(f"/admin/complaints/{cid}/reopen-approval", json={"approved": True, "remarks": "Approved for re-inspection by field team."}, headers={"Authorization": f"Bearer {admin_token}"})
    assert admin_appr.status_code == 200
    appr_data = admin_appr.json()
    assert appr_data["status"] == "In Progress"
    assert appr_data["reopen_requested"] is False

    # 7. Check activities logged COMPLAINT_REOPEN_REQUESTED and COMPLAINT_REOPENED
    act_res = client.get(f"/complaints/{cid}/activities", headers={"Authorization": f"Bearer {cit_token}"})
    activities = act_res.json()
    act_types = [a["activity_type"] for a in activities]
    assert "COMPLAINT_REOPEN_REQUESTED" in act_types
    assert "COMPLAINT_REOPENED" in act_types

    db.close()


def test_day15_officer_search_and_authorization():
    db = SessionLocal()
    officer = db.query(User).filter(User.role == "officer").first()
    citizen = db.query(User).filter(User.role == "citizen").first()
    if not (officer and citizen):
        db.close()
        pytest.skip("Officer or citizen missing")

    officer_token = create_access_token({"sub": str(officer.id), "role": officer.role})
    citizen_token = create_access_token({"sub": str(citizen.id), "role": citizen.role})

    # Officer can search their assigned complaints
    res = client.get("/officer/complaints?search=CF&sort=newest&page=1&page_size=10", headers={"Authorization": f"Bearer {officer_token}"})
    assert res.status_code == 200
    assert "items" in res.json()
    assert "pages" in res.json()

    # Citizen cannot access officer complaints endpoint -> 403 Forbidden
    unauth = client.get("/officer/complaints", headers={"Authorization": f"Bearer {citizen_token}"})
    assert unauth.status_code == 403

    db.close()
