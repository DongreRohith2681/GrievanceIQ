# Environment Variables - CivicFix / GrievanceIQ

## Backend (`server/.env`)
| Variable | Description | Example / Default |
| :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection URI | `postgresql://user:pass@localhost:5432/civicfix` |
| `SECRET_KEY` | JWT signing secret key (min 32 chars) | `super-secret-jwt-key-change-in-production` |
| `ALGORITHM` | JWT hashing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifespan in minutes | `1440` |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins | `http://localhost:5173,http://127.0.0.1:5173` |

## Frontend (`client/.env`)
| Variable | Description | Example / Default |
| :--- | :--- | :--- |
| `VITE_API_URL` | Base URL for FastAPI backend | `http://127.0.0.1:8000` |
