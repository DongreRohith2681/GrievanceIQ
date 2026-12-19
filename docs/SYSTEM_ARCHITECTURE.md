# System Architecture - CivicFix / GrievanceIQ

## Architecture Diagram (Mermaid)

```mermaid
graph TD
    subgraph Frontend [React + Vite + Tailwind CSS]
        UI[Client Browser]
        AuthCtx[Auth Context & JWT State]
        Pages[Views: Citizen, Admin, Officer]
        Router[React Router & Protected Routes]
    end

    subgraph Backend [FastAPI Backend Server]
        API[FastAPI App & Lifespan]
        Security[JWT Auth & RBAC Dependencies]
        
        subgraph Routers [API Routers]
            AuthRoute[/auth]
            ComplaintRoute[/complaints]
            AdminRoute[/admin/*]
            OfficerRoute[/officer/*]
            MLRoute[/ml/*]
        end

        subgraph Services [Business & ML Services]
            WorkflowSvc[Workflow & Department Mapping]
            ActivitySvc[Activity Audit Trail Service]
            DuplicateSvc[TF-IDF & Cosine Similarity Service]
            MLService[Singleton ML Service]
        end
    end

    subgraph Database [PostgreSQL Database]
        PG[(PostgreSQL DB)]
    end

    subgraph MLArtifacts [Trained Scikit-Learn Models]
        NYC[NYC Text Classifier .joblib]
        BMC[BMC Structured Classifier .joblib]
    end

    UI --> Router
    Router --> Pages
    Pages --> AuthCtx
    AuthCtx -->|Axios + Bearer Token| API
    
    API --> Security
    Security --> AuthRoute
    Security --> ComplaintRoute
    Security --> AdminRoute
    Security --> OfficerRoute
    Security --> MLRoute

    ComplaintRoute --> WorkflowSvc
    ComplaintRoute --> ActivitySvc
    ComplaintRoute --> DuplicateSvc
    AdminRoute --> ActivitySvc
    OfficerRoute --> ActivitySvc

    AuthRoute --> PG
    ComplaintRoute --> PG
    AdminRoute --> PG
    OfficerRoute --> PG

    MLRoute --> MLService
    MLService --> NYC
    MLService --> BMC
```
