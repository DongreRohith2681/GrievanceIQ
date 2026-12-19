# Database Architecture - CivicFix / GrievanceIQ

CivicFix utilizes PostgreSQL with SQLAlchemy ORM models. All tables are automatically initialized on startup.

---

## Entity Relationship Diagram (Mermaid)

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
        text remarks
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
    complaints ||--o{ complaint_status_history : "tracks lifecycle transitions"
    complaints ||--o{ complaint_assignment_history : "tracks officer reassignments"
    complaints ||--o{ complaint_activities : "audits timeline events"
```

---

## Detailed Schema Specifications

### 1. `users`
- **Primary Key**: `id` (Integer)
- **Unique Constraints**: `email`
- **Indexes**: `id`, `email`
- **Columns**:
  - `id`: Integer
  - `full_name`: String(100)
  - `email`: String(150)
  - `hashed_password`: String(255)
  - `phone`: String(15)
  - `role`: String(20) (`citizen`, `officer`, `admin`)
  - `is_active`: Boolean
  - `created_at`: DateTime(timezone=True)

### 2. `complaints`
- **Primary Key**: `id` (Integer)
- **Unique Constraints**: `complaint_id`
- **Indexes**: `id`, `complaint_id`, `user_id`
- **Foreign Keys**: `user_id` -> `users.id`, `department_id` -> `users.id`
- **Columns**:
  - `id`: Integer
  - `complaint_id`: String(32) (e.g. `CF-2026-XXXXXX`)
  - `user_id`: Integer
  - `title`: String(150)
  - `description`: Text
  - `category`: String(80)
  - `location`: String(255)
  - `priority`: String(20) (`Critical`, `High`, `Normal`, `Medium`, `Low`)
  - `status`: String(30) (`Submitted`, `Pending`, `Under Review`, `Assigned`, `In Progress`, `Resolved`, `Closed`, `Rejected`)
  - `department_id`: Integer (Assigned Officer)
  - `assigned_department`: String(100)
  - `is_escalated`: Boolean
  - `escalated_at`: DateTime(timezone=True)
  - `escalation_reason`: Text
  - `reopen_requested`: Boolean
  - `reopen_reason`: Text
  - `created_at`: DateTime(timezone=True)
  - `updated_at`: DateTime(timezone=True)

### 3. `complaint_status_history`
- **Primary Key**: `id`
- **Foreign Keys**: `complaint_id` -> `complaints.id`, `updated_by` -> `users.id`
- **Indexes**: `complaint_id`

### 4. `complaint_assignment_history`
- **Primary Key**: `id`
- **Foreign Keys**: `complaint_id` -> `complaints.id`, `previous_officer_id` -> `users.id`, `new_officer_id` -> `users.id`, `assigned_by` -> `users.id`
- **Indexes**: `complaint_id`

### 5. `complaint_activities`
- **Primary Key**: `id`
- **Foreign Keys**: `complaint_id` -> `complaints.id`, `performed_by_id` -> `users.id`
- **Indexes**: `id`, `complaint_id`
