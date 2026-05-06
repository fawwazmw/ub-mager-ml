# CLAUDE.md — UB-Mager ML Service

> Context file for AI assistants working on this codebase.

## Project Overview

Machine learning microservice for the **UB-Mager** ride-hailing platform. Provides demand prediction and surge pricing calculations based on historical ride data.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.12 |
| Framework | FastAPI |
| ML Models | Prophet (time series), scikit-learn |
| Data | pandas, numpy |
| Database | PostgreSQL (read-only, via psycopg2) |
| HTTP Client | httpx |
| Server | Uvicorn |
| Package Manager | uv (with pyproject.toml) |

## Project Structure

```
app/
├── main.py           → FastAPI app entry point, router registration
├── routes/
│   ├── health.py     → Health check endpoint
│   └── prediction.py → Demand & surge prediction endpoints
├── models/
│   ├── demand_predictor.py  → Prophet-based demand forecasting
│   └── surge_calculator.py  → Surge pricing logic
└── data/
    └── preprocessor.py      → Data preprocessing utilities

tests/                → Test suite (pytest)
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/predict/demand` | Demand prediction |
| POST | `/api/v1/predict/surge` | Surge pricing recommendation |

## Commands

```bash
# Setup (using uv)
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt

# Setup (using pip)
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --port 8000

# Run tests
pytest tests/ -v

# Docker
docker build -t ub-mager-ml .
docker run -p 8000:8000 ub-mager-ml
```

## Environment Variables

Copy `.env.example` to `.env`. Key variables:
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` — PostgreSQL (read-only access to ride data)
- `API_BASE_URL` — UB-Mager API base URL
- `PORT` — Service port (default: 8000)

## Conventions

- **Entry point**: `app.main:app` (FastAPI instance)
- **Router pattern**: Routers in `app/routes/`, included in `main.py`
- **ML models**: Classes in `app/models/`, instantiated per-request or cached
- **Data flow**: Route handler → preprocessor → model → response
- **Type hints**: Use Python type hints everywhere (FastAPI relies on them)
- **Pydantic**: Use Pydantic models for request/response validation

## Architecture Notes

- This service is **stateless** — no model persistence between restarts (models retrain on startup or per-request from DB data)
- Connects to the same PostgreSQL database as the API (read-only) to fetch historical ride data
- Called by the API service and the Dashboard for demand predictions

## Related Repos

- `ub-mager-api` — Main backend API (Go/Gin, port 8081)
- `ub-mager-dashboard` — Admin dashboard (Next.js, port 3000)
- `ub-mager-docs` — Bruno API collection
