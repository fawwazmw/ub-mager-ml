from datetime import datetime
from app.data.preprocessor import get_current_supply_demand


class SurgeCalculator:
    MIN_SURGE = 1.0
    MAX_SURGE = 2.0

    PEAK_HOURS = {7, 8, 9, 12, 13, 17, 18, 19}
    PEAK_BONUS = 0.1

    def calculate(self, zone: str = "") -> dict:
        state = get_current_supply_demand()

        searching = state["searching_rides"]
        available = state["available_drivers"]
        active = state["active_rides"]

        if available == 0:
            ratio = 3.0 if searching > 0 else 1.0
        else:
            ratio = searching / available

        base_surge = 1.0
        if ratio > 2.0:
            base_surge = 2.0
        elif ratio > 1.5:
            base_surge = 1.7
        elif ratio > 1.0:
            base_surge = 1.4
        elif ratio > 0.7:
            base_surge = 1.2
        elif ratio > 0.5:
            base_surge = 1.1

        hour = datetime.now().hour
        if hour in self.PEAK_HOURS:
            base_surge += self.PEAK_BONUS

        surge = max(self.MIN_SURGE, min(self.MAX_SURGE, round(base_surge, 2)))

        return {
            "surge_multiplier": surge,
            "demand_supply_ratio": round(ratio, 2),
            "searching_rides": searching,
            "available_drivers": available,
            "active_rides": active,
            "is_peak_hour": hour in self.PEAK_HOURS,
            "zone": zone or "ALL",
        }

    def predict_surge(self, predicted_demand: int, current_drivers: int, hour: int) -> float:
        if current_drivers == 0:
            return self.MAX_SURGE

        ratio = predicted_demand / current_drivers

        surge = 1.0
        if ratio > 2.0:
            surge = 2.0
        elif ratio > 1.5:
            surge = 1.7
        elif ratio > 1.0:
            surge = 1.4
        elif ratio > 0.7:
            surge = 1.2

        if hour in self.PEAK_HOURS:
            surge += self.PEAK_BONUS

        return max(self.MIN_SURGE, min(self.MAX_SURGE, round(surge, 2)))


surge_calculator = SurgeCalculator()
