from fastapi import FastAPI
from app.routes import health, prediction

app = FastAPI(
    title="UB-Mager ML Service",
    description="Demand prediction and surge pricing for UB-Mager",
    version="1.0.0",
)

app.include_router(health.router, tags=["Health"])
app.include_router(prediction.router, prefix="/api/v1", tags=["Prediction"])
