# Developer Setup Guide - CivicFix / GrievanceIQ

## Prerequisites
- Python 3.10+
- Node.js 18+ & npm
- PostgreSQL 14+

---

## 1. Repository Setup & Clone
```bash
git clone https://github.com/your-org/CivicFix_Project.git
cd CivicFix_Project
```

---

## 2. Backend Setup (`/server`)

1. Navigate to server directory:
   ```bash
   cd server
   ```
2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   # On Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure PostgreSQL database connection in environment or `.env`:
   ```env
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/civicfix
   SECRET_KEY=your-secure-jwt-secret-key-min-32-chars
   ```
5. Run backend server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   *Interactive API Docs available at*: `http://127.0.0.1:8000/docs`

---

## 3. Frontend Setup (`/client`)

1. Navigate to client directory:
   ```bash
   cd client
   ```
2. Install node modules:
   ```bash
   npm install
   ```
3. Run development server:
   ```bash
   npm run dev
   ```
   *Frontend application available at*: `http://localhost:5173`
