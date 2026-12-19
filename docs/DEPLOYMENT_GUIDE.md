# Deployment Guide - CivicFix / GrievanceIQ

## Architecture Overview
- **Frontend**: Single Page Application (SPA) built with React and Vite. Served statically.
- **Backend**: Python FastAPI REST service running under Uvicorn/Gunicorn.
- **Database**: PostgreSQL 14+.
- **Machine Learning**: Pre-trained Scikit-learn models loaded into memory as singletons on backend startup.

## Health Check Endpoint
The backend exposes a health check endpoint for orchestrators (Kubernetes, Docker, AWS ECS):
- **URL**: `GET /health`
- **Response**: `{"status": "healthy"}`
- **Database Connectivity Test**: `GET /db-test`
