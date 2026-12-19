# Backend Architecture - CivicFix / GrievanceIQ

## Architecture Directory Structure

```
server/
├── app/
│   ├── database.py          # SQLAlchemy engine & session factory
│   ├── main.py              # FastAPI app instance, CORS middleware, startup lifespan
│   ├── models/              # SQLAlchemy ORM Models
│   │   ├── user.py
│   │   ├── complaint.py
│   │   ├── complaint_history.py
│   │   ├── assignment_history.py
│   │   └── complaint_activity.py
│   ├── routes/              # FastAPI Routers
│   │   ├── auth.py
│   │   ├── complaints.py
│   │   ├── admin_dashboard.py
│   │   ├── admin_analytics.py
│   │   ├── admin_complaints.py
│   │   ├── admin_users.py
│   │   ├── admin_officer_performance.py
│   │   ├── officer.py
│   │   └── ml.py
│   ├── schemas/             # Pydantic Validation Models
│   │   ├── user_schema.py
│   │   ├── complaint_schema.py
│   │   ├── status_schema.py
│   │   ├── assignment_schema.py
│   │   ├── department_schema.py
│   │   └── priority_schema.py
│   ├── services/            # Core Business Logic & ML
│   │   ├── ml_service.py
│   │   ├── workflow_service.py
│   │   ├── activity_service.py
│   │   └── duplicate_service.py
│   └── utils/               # Security hashing & FastAPI dependencies
│       ├── security.py
│       └── dependencies.py
├── tests/                   # Pytest automated test suites
│   ├── test_day13_14.py
│   ├── test_day15.py
│   ├── test_day16.py
│   ├── test_ml_integration.py
│   ├── test_security.py
│   └── test_workflow.py
├── requirements.txt
└── pytest.ini
```

## Module Responsibilities
- **`app/main.py`**: Application bootstrap, CORS configuration, and lifespan hook initializing the database schema and singleton ML models.
- **`app/services/ml_service.py`**: Loads and manages serialized Scikit-learn model artifacts (`.joblib`) once on startup.
- **`app/services/workflow_service.py`**: Centralized category-to-department mapping rules.
- **`app/services/activity_service.py`**: Automatically records operational history into `complaint_activities`.
- **`app/services/duplicate_service.py`**: Performs TF-IDF and cosine similarity matching over complaint descriptions.
- **`app/utils/dependencies.py`**: Enforces JWT verification and role requirements (`require_admin`, `require_officer`).
