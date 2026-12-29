# Automated CV Duplicate Detection System

A full-stack recruitment web application that automatically detects duplicate CVs and similar candidate profiles using NLP (**TF-IDF** and **Cosine Similarity**), extracts candidate information, flags potential duplicates for HR review, and exports downloadable duplicate detection reports.

## Project Structure

```text
automated-CV-duplicate-detection-system/
├── task.txt
├── README.md
├── .gitignore
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── routers/
│   │   └── services/
│   ├── tests/
│   └── data/
├── frontend/
│   ├── package.json
│   └── src/
└── sample_cvs/
```

## Quick Start

### 1. Backend (FastAPI)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs will be available at `http://localhost:8000/docs`.

### 2. Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
The web app will be available at `http://localhost:5173`.

### 3. Run Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
