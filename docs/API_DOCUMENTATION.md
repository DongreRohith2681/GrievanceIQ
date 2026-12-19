# API Documentation - CivicFix / GrievanceIQ

CivicFix / GrievanceIQ exposes a robust FastAPI backend supporting citizen grievance submission, role-based administration, municipal officer workflows, machine learning categorization, SLA tracking, and audit activity timelines.

---

## 1. Authentication Endpoints (`/auth`)

### Register User
- **Method**: `POST`
- **Path**: `/auth/register`
- **Purpose**: Register a new citizen account.
- **Auth**: None (Public)
- **Request Body**:
  ```json
  {
    "full_name": "Jane Doe",
    "email": "jane@example.com",
    "password": "securepassword123",
    "phone": "555-0199"
  }
  ```
- **Response**: `201 Created`
  ```json
  {
    "id": 1,
    "full_name": "Jane Doe",
    "email": "jane@example.com",
    "role": "citizen",
    "is_active": true,
    "created_at": "2026-12-19T06:00:00Z"
  }
  ```
- **Errors**: `409 Conflict` (Email already registered).

### Login User
- **Method**: `POST`
- **Path**: `/auth/login`
- **Purpose**: Authenticate credentials and receive a JWT access token.
- **Auth**: None (Public)
- **Request Body**:
  ```json
  {
    "email": "jane@example.com",
    "password": "securepassword123"
  }
  ```
- **Response**: `200 OK`
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "full_name": "Jane Doe",
      "email": "jane@example.com",
      "role": "citizen",
      "is_active": true
    }
  }
  ```
- **Errors**: `401 Unauthorized` (Incorrect email or password).

---

## 2. Complaint Endpoints (`/complaints`)

### Submit Complaint
- **Method**: `POST`
- **Path**: `/complaints/`
- **Purpose**: Submit a new civic grievance.
- **Auth**: Required (`Bearer Token`)
- **Role**: `citizen`
- **Request Body**:
  ```json
  {
    "title": "Large pothole on main road",
    "description": "Hazardous pothole causing vehicle damage near sector 4.",
    "category": "Road Maintenance",
    "location": "Sector 4 Main Road",
    "priority": "Normal"
  }
  ```
- **Response**: `201 Created` (Returns complaint payload).

### Check Duplicate Complaints
- **Method**: `POST`
- **Path**: `/complaints/check-duplicates`
- **Purpose**: Surface potential duplicate reports using TF-IDF & cosine similarity (Non-PII safe).
- **Auth**: Required (`Bearer Token`)
- **Request Body**:
  ```json
  {
    "description": "Pothole on road near sector 4",
    "category": "Road Maintenance"
  }
  ```
- **Response**: `200 OK` (List of similar complaint summaries with similarity scores).

### Get Complaint Activities (Timeline)
- **Method**: `GET`
- **Path**: `/complaints/{complaint_id}/activities`
- **Purpose**: Retrieve chronological audit activities.
- **Auth**: Required (`Bearer Token`)
- **Role**: Authorized citizen (owner), assigned officer, or admin.
- **Response**: `200 OK` (List of activity objects).

### Request Complaint Reopen
- **Method**: `POST`
- **Path**: `/complaints/{complaint_id}/reopen-request`
- **Purpose**: Request reopening of a Resolved or Closed complaint.
- **Auth**: Required (`Bearer Token`)
- **Role**: Complaint owner (`citizen`)
- **Request Body**:
  ```json
  {
    "reason": "The issue has recurred after heavy rain."
  }
  ```
- **Response**: `200 OK` (Updated complaint object).

---

## 3. Machine Learning Endpoints (`/ml`)

### Predict NYC Category (Text Classification)
- **Method**: `POST`
- **Path**: `/ml/predict/nyc`
- **Purpose**: Classify complaint description into CivicFix category using TF-IDF + Logistic Regression.
- **Auth**: None / Optional
- **Request Body**:
  ```json
  {
    "description": "There is a large pothole on the road."
  }
  ```
- **Response**: `200 OK`
  ```json
  {
    "predicted_category": "Road Maintenance",
    "confidence": 0.5331
  }
  ```

### Predict BMC Category (Structured Classification)
- **Method**: `POST`
- **Path**: `/ml/predict/bmc`
- **Purpose**: Classify structured tabular features using Random Forest.
- **Auth**: None / Optional
- **Request Body**: (Structured feature fields matching training schema).
- **Response**: `200 OK` (Predicted category and confidence).

---

## 4. Admin Endpoints (`/admin`)

### Admin Dashboard Stats
- **Method**: `GET`
- **Path**: `/admin/dashboard/stats`
- **Auth**: Required (`Admin Role`)

### Admin Complaints List & Advanced Filtering
- **Method**: `GET`
- **Path**: `/admin/complaints`
- **Query Params**: `search`, `status`, `priority`, `category`, `department`, `officer_id`, `submitted_from`, `submitted_to`, `is_overdue`, `is_escalated`, `reopen_requested`, `sort`, `page`, `page_size`.
- **Auth**: Required (`Admin Role`)

### Update Complaint Department
- **Method**: `PATCH`
- **Path**: `/admin/complaints/{complaint_id}/department`
- **Request Body**:
  ```json
  {
    "department_name": "Water Supply & Sewage Board",
    "remarks": "Reassigned for specialized inspection."
  }
  ```
- **Auth**: Required (`Admin Role`)

### Update Complaint Priority
- **Method**: `PATCH`
- **Path**: `/admin/complaints/{complaint_id}/priority`
- **Request Body**:
  ```json
  {
    "priority": "High",
    "remarks": "Escalated due to public hazard."
  }
  ```
- **Auth**: Required (`Admin Role`)

### Assign Complaint Officer
- **Method**: `PATCH`
- **Path**: `/admin/complaints/{complaint_id}/assignment`
- **Request Body**:
  ```json
  {
    "officer_id": 3
  }
  ```
- **Auth**: Required (`Admin Role`)

### Escalate Complaint
- **Method**: `POST`
- **Path**: `/admin/complaints/{complaint_id}/escalate`
- **Request Body**:
  ```json
  {
    "reason": "Breached standard SLA turnaround."
  }
  ```
- **Auth**: Required (`Admin Role`)

### Approve/Reject Reopen Request
- **Method**: `POST`
- **Path**: `/admin/complaints/{complaint_id}/reopen-approval`
- **Request Body**:
  ```json
  {
    "approved": true,
    "remarks": "Approved for field re-inspection."
  }
  ```
- **Auth**: Required (`Admin Role`)

### Officer Performance & Analytics
- **GET** `/admin/officer-performance/summary`
- **GET** `/admin/officer-performance`
- **GET** `/admin/officer-performance/workload`
- **GET** `/admin/officer-performance/{officer_id}`
- **GET** `/admin/analytics/summary`
- **GET** `/admin/analytics/status-distribution`
- **GET** `/admin/analytics/department-distribution`
- **GET** `/admin/analytics/category-distribution`
- **GET** `/admin/analytics/monthly-trends`
- **GET** `/admin/analytics/resolution-performance`

---

## 5. Officer Endpoints (`/officer`)

### Officer Dashboard Stats
- **Method**: `GET`
- **Path**: `/officer/dashboard/stats`
- **Auth**: Required (`Officer Role`)

### Assigned Complaints List & Search
- **Method**: `GET`
- **Path**: `/officer/complaints`
- **Query Params**: `search`, `status`, `priority`, `category`, `is_overdue`, `is_escalated`, `sort`, `page`, `page_size`.
- **Auth**: Required (`Officer Role`)

### Update Complaint Status / Progress Note
- **Method**: `PATCH`
- **Path**: `/officer/complaints/{complaint_id}/status`
- **Request Body**:
  ```json
  {
    "status": "In Progress",
    "remarks": "Repair team dispatched to location."
  }
  ```
- **Auth**: Required (`Officer Role`)
