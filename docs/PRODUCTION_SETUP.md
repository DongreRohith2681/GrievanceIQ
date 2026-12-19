# Production Setup Guide - CivicFix / GrievanceIQ

## 1. Environment Configuration
Ensure all environment variables are correctly populated on your production server. Never commit `.env` files to source control.

- **Backend**: Configure `server/.env` using `server/.env.example` as a template.
- **Frontend**: Configure `client/.env` using `client/.env.example` as a template.

---

## 2. Backend Production Deployment (FastAPI + Uvicorn + PostgreSQL)

1. **Install Dependencies**:
   ```bash
   cd server
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
2. **Database Initialization**:
   Ensure PostgreSQL is running and the database exists. FastAPI automatically runs `Base.metadata.create_all(bind=engine)` on startup.
3. **Start Production Process**:
   Use Gunicorn with Uvicorn worker workers:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

---

## 3. Frontend Production Deployment (React + Vite)

1. **Build Static Bundle**:
   ```bash
   cd client
   npm install
   npm run build
   ```
2. **Serve Output**:
   Serve the resulting `client/dist` directory using Nginx, Apache, or a static hosting provider (Vercel, Netlify).
