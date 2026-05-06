from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Optional
from app.models.demand_predictor import demand_predictor
from app.models.surge_calculator import surge_calculator
from app.data.preprocessor import fetch_ride_history, aggregate_zone_demand

router = APIRouter()


class DemandRequest(BaseModel):
    hours_ahead: int = Field(default=6, ge=1, le=24)
    zone: Optional[str] = None


class DemandPrediction(BaseModel):
    time: str
    hour: int
    predicted_rides: int
    lower_bound: int
    upper_bound: int


class DemandResponse(BaseModel):
    predictions: list[DemandPrediction]
    model_type: str
    zone: str


@router.post("/predict/demand", response_model=DemandResponse)
async def predict_demand(request: DemandRequest):
    predictions = demand_predictor.predict(request.hours_ahead)

    model_type = "prophet" if demand_predictor.model and demand_predictor.model != "fallback" else "heuristic"

    return DemandResponse(
        predictions=[DemandPrediction(**p) for p in predictions],
        model_type=model_type,
        zone=request.zone or "ALL",
    )


class SurgeRequest(BaseModel):
    zone: Optional[str] = None


class SurgeResponse(BaseModel):
    surge_multiplier: float
    demand_supply_ratio: float
    searching_rides: int
    available_drivers: int
    active_rides: int
    is_peak_hour: bool
    zone: str


@router.post("/predict/surge", response_model=SurgeResponse)
async def predict_surge(request: SurgeRequest):
    result = surge_calculator.calculate(request.zone or "")
    return SurgeResponse(**result)


class HeatmapCell(BaseModel):
    zone: str
    hour: int
    count: int
    intensity: float


class HeatmapResponse(BaseModel):
    data: list[HeatmapCell]
    total_rides: int
    period_days: int


@router.post("/predict/heatmap")
async def demand_heatmap(days: int = 7):
    df = fetch_ride_history(days=days)
    zone_data = aggregate_zone_demand(df)

    if zone_data.empty:
        return HeatmapResponse(data=[], total_rides=0, period_days=days)

    max_count = zone_data["count"].max() if not zone_data.empty else 1

    cells = []
    for _, row in zone_data.iterrows():
        cells.append(HeatmapCell(
            zone=row["zone"] or "UNKNOWN",
            hour=int(row["hour"]),
            count=int(row["count"]),
            intensity=round(row["count"] / max_count, 2) if max_count > 0 else 0,
        ))

    return HeatmapResponse(
        data=cells,
        total_rides=int(zone_data["count"].sum()),
        period_days=days,
    )
