# UB-Mager ML Service

> Machine learning microservice for demand prediction and surge pricing.

## Tech Stack

- **Language:** Python 3.12
- **Framework:** FastAPI
- **ML:** Prophet, scikit-learn
- **Data:** pandas, numpy

## Getting Started

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env

# Run the service
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

- `GET /health` — Health check
- `POST /api/v1/predict/demand` — Demand prediction
- `POST /api/v1/predict/surge` — Surge pricing recommendation
