# Database Schema & Architecture - CivicFix / GrievanceIQ

CivicFix uses PostgreSQL managed via SQLAlchemy ORM. All tables are automatically created on startup if missing.

---

## ER Diagram (Mermaid)

```mermaid
erDiagram
    users {
        int id PK
        string full_name
        string email UK
        string hashed_password
        string phone
        string role
        boolean is_active
        datetime created_at
    }

    complaints {
        int id PK
        string complaint_id UK
        int user_id FK
        string title
        text description
        string category
        string location
        string priority
        string status
        int department_id FK
        string assigned_department
        boolean is_escalated
        datetime escalated_at
        text escalation_reason
        boolean reopen_requested
        text reopen_reason
        datetime created_at
        datetime updated_at
    }

    complaint_status_history {
        int id PK
        int complaint_id FK
        string previous_status
        string new_status
        int updated_by FK
        text remarks
        datetime created_at
    }

    complaint_assignment_history {
        int id PK
        int complaint_id FK
        int previous_officer_id FK
        int new_officer_id FK
        int department_id
        int assigned_by FK
        datetime created_at
    }

    complaint_activities {
        int id PK
        int complaint_id FK
        string activity_type
        string previous_value
        string new_value
        text description
        int performed_by_id FK
        string performed_by_role
        datetime created_at
    }

    users ||--o{ complaints : "submits"
    users ||--o{ complaints : "is assigned as officer"
    complaints ||--o{ complaint_status_history : "has status history"
    complaints ||--o{ complaint_assignment_history : "has assignment history"
    complaints ||--o{ complaint_activities : "has audit trail"
```

---

## Table Specifications

### 1. `users`
- Primary users across citizen, officer, and admin roles.
- **Columns**:
  - `id`: Integer (PK, Auto-increment)
  - `full_name`: String(100), Not Null
  - `email`: String(255), Unique, Index, Not Null
  - `hashed_password`: String(255), Not Null
  - `phone`: String(30), Nullable
  - `role`: String(20), Default `"citizen"`, Not Null (`citizen`, `officer`, `admin`)
  - `is_active`: Boolean, Default `True`, Not Null
  - `created_at`: DateTime(timezone=True), Server Default `NOW()`

### 2. `complaints`
- Core grievance entity.
- **Columns**:
  - `id`: Integer (PK, Auto-increment)
  - `complaint_id`: String(32), Unique, Index, Not Null (e.g. `CF-2026-XXXXXX`)
  - `user_id`: Integer, ForeignKey (`users.id`), Index, Not Null
  - `title`: String(150), Not Null
  - `description`: Text, Not Null
  - `category`: String(80), Not Null
  - `location`: String(255), Not Null
  - `priority`: String(20), Default `"Normal"`, Not Null (`Critical`, `High`, `Normal`, `Medium`, `Low`)
  - `status`: String(30), Default `"Submitted"`, Not Null (`Submitted`, `Pending`, `Under Review`, `Assigned`, `In Progress`, `Resolved`, `Closed`, `Rejected`)
  - `department_id`: Integer, ForeignKey (`users.id`), Nullable (Assigned Officer User ID)
  - `assigned_department`: String(100), Nullable (Municipal department name)
  - `is_escalated`: Boolean, Default `False`, Not Null
  - `escalated_at`: DateTime(timezone=True), Nullable
  - `escalation_reason`: Text, Nullable
  - `reopen_requested`: Boolean, Default `False`, Not Null
  - `reopen_reason`: Text, Nullable
  - `created_at`: DateTime(timezone=True), Server Default `NOW()`
  - `updated_at`: DateTime(timezone=True), Server Default `NOW()`

### 3. `complaint_status_history`
- Records lifecycle state transitions and remarks.
- **Columns**:
  - `id`: Integer (PK)
  - `complaint_id`: Integer, ForeignKey (`complaints.id`), Cascade Delete
  - `previous_status`: String(30)
  - `new_status`: String(30)
  - `updated_by`: Integer, ForeignKey (`users.id`)
  - `remarks`: Text, Nullable
  - `created_at`: DateTime(timezone=True), Server Default `NOW()`

### 4. `complaint_assignment_history`
- Tracks officer reassignments and department adjustments.

### 5. `complaint_activities`
- Centralized audit trail capturing all operational events (`COMPLAINT_SUBMITTED`, `DEPARTMENT_CHANGED`, `PRIORITY_CHANGED`, `STATUS_CHANGED`, `COMPLAINT_RESOLVED`, etc.).
