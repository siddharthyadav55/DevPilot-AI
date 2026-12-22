# DevPilot AI

Status: Phases 1-16 written (the AI model, Docker files and browser are not yet verified). See docs/DEPLOYMENT.md.

## Run on Windows 11 (PowerShell)
Install Python 3.12 and Node.js 22 LTS first.

Terminal 1, backend:

    cd backend
    py -3.12 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    copy .env.example .env
    .venv\Scripts\python -m alembic upgrade head
    .venv\Scripts\python -m pytest
    .venv\Scripts\python -m uvicorn app.main:app --reload

Terminal 2, frontend:

    cd frontend
    npm install
    npm test
    npm run dev

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

## Check that everything works
With the backend running, in a third PowerShell window from the project folder:

    backend\.venv\Scripts\python scripts\smoke_test.py

It registers a throwaway account, uploads a tiny project, indexes it, searches and asks the AI a question.
The first run downloads the embedding model, so it can take several minutes.
Automated tests: `cd backend` then `.venv\Scripts\python -m pytest`, and `npm test` in `frontend`.
