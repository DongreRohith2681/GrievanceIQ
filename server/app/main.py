from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.complaints import router as complaints_router
from app.routes.admin_dashboard import router as admin_dashboard_router
from app.routes.admin_analytics import router as admin_analytics_router
from app.routes.admin_officer_performance import router as admin_officer_performance_router
from app.routes.admin_complaints import router as admin_complaints_router
from app.routes.admin_users import router as admin_users_router
from app.routes.officer import router as officer_router
from app.routes.ml import router as ml_router
from app.services.ml_service import ml_service
from app.models import Complaint, User

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except SQLAlchemyError:
        logger.warning(
            "PostgreSQL is unavailable. Start PostgreSQL before using database endpoints."
        )
    # Load ML models on startup (singleton)
    ml_service.load_models()
    yield


app = FastAPI(
    title="CivicFix API",
    description="Smart Civic Complaint Management System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(complaints_router)
app.include_router(admin_dashboard_router)
app.include_router(admin_analytics_router)
app.include_router(admin_officer_performance_router)
app.include_router(admin_complaints_router)
app.include_router(admin_users_router)
app.include_router(officer_router)
app.include_router(ml_router)


@app.get("/")
def home():
    return {"message": "Welcome to CivicFix API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-test")
def database_test():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"message": "PostgreSQL connected successfully!", "status": "healthy"}
    except Exception:
        return {"message": "Database connection failed", "status": "unhealthy"}
