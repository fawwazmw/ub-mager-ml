import pandas as pd
from datetime import datetime, timedelta
from typing import Optional

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False

from app.data.preprocessor import fetch_ride_history, aggregate_hourly_demand


class DemandPredictor:
    def __init__(self):
        self.model: Optional[object] = None
        self.last_trained: Optional[datetime] = None
        self.train_interval = timedelta(hours=1)

    def needs_retrain(self) -> bool:
        if self.model is None or self.last_trained is None:
            return True
        return datetime.now() - self.last_trained > self.train_interval

    def train(self) -> bool:
        df = fetch_ride_history(days=30)
        hourly = aggregate_hourly_demand(df)

        if hourly.empty or len(hourly) < 24:
            return False

        if not PROPHET_AVAILABLE:
            self.model = "fallback"
            self.last_trained = datetime.now()
            return True

        model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=False,
            changepoint_prior_scale=0.05,
        )
        model.fit(hourly)
        self.model = model
        self.last_trained = datetime.now()
        return True

    def predict(self, hours_ahead: int = 6) -> list[dict]:
        if self.needs_retrain():
            if not self.train():
                return self._fallback_prediction(hours_ahead)

        if not PROPHET_AVAILABLE or self.model == "fallback":
            return self._fallback_prediction(hours_ahead)

        future = self.model.make_future_dataframe(periods=hours_ahead, freq="h")
        forecast = self.model.predict(future)

        predictions = []
        now = datetime.now().replace(minute=0, second=0, microsecond=0)

        for i in range(1, hours_ahead + 1):
            target_time = now + timedelta(hours=i)
            row = forecast[forecast["ds"] == target_time]

            if row.empty:
                row = forecast.tail(1)

            predicted = max(0, int(row["yhat"].values[0]))
            lower = max(0, int(row["yhat_lower"].values[0]))
            upper = max(0, int(row["yhat_upper"].values[0]))

            predictions.append({
                "time": target_time.isoformat(),
                "hour": target_time.hour,
                "predicted_rides": predicted,
                "lower_bound": lower,
                "upper_bound": upper,
            })

        return predictions

    def _fallback_prediction(self, hours_ahead: int) -> list[dict]:
        now = datetime.now().replace(minute=0, second=0, microsecond=0)
        peak_hours = {7, 8, 9, 12, 13, 17, 18, 19}

        predictions = []
        for i in range(1, hours_ahead + 1):
            target_time = now + timedelta(hours=i)
            hour = target_time.hour

            if hour in peak_hours:
                base = 8
            elif 6 <= hour <= 22:
                base = 4
            else:
                base = 1

            predictions.append({
                "time": target_time.isoformat(),
                "hour": hour,
                "predicted_rides": base,
                "lower_bound": max(0, base - 2),
                "upper_bound": base + 3,
            })

        return predictions


demand_predictor = DemandPredictor()
