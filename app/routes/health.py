from fastapi import APIRouter
from datetime import datetime
from app.models.demand_predictor import demand_predictor

router = APIRouter()

start_time = datetime.now()


@router.get("/health")
async def health_check():
    uptime = (datetime.now() - start_time).total_seconds()
    model_status = "trained" if demand_predictor.model else "not_trained"

    return {
        "status": "healthy",
        "service": "ub-mager-ml",
        "uptime_seconds": int(uptime),
        "model_status": model_status,
        "last_trained": demand_predictor.last_trained.isoformat() if demand_predictor.last_trained else None,
    }
