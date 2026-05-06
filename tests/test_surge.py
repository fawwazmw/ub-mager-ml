from app.models.surge_calculator import SurgeCalculator


def test_surge_no_drivers():
    calc = SurgeCalculator()
    surge = calc.predict_surge(predicted_demand=5, current_drivers=0, hour=10)
    assert surge == 2.0


def test_surge_balanced():
    calc = SurgeCalculator()
    surge = calc.predict_surge(predicted_demand=3, current_drivers=5, hour=10)
    assert surge == 1.0


def test_surge_high_demand():
    calc = SurgeCalculator()
    surge = calc.predict_surge(predicted_demand=10, current_drivers=3, hour=10)
    assert surge >= 1.7


def test_surge_peak_hour_bonus():
    calc = SurgeCalculator()
    off_peak = calc.predict_surge(predicted_demand=5, current_drivers=4, hour=10)
    peak = calc.predict_surge(predicted_demand=5, current_drivers=4, hour=8)
    assert peak >= off_peak


def test_surge_capped_at_2x():
    calc = SurgeCalculator()
    surge = calc.predict_surge(predicted_demand=100, current_drivers=1, hour=8)
    assert surge <= 2.0


def test_surge_minimum_1x():
    calc = SurgeCalculator()
    surge = calc.predict_surge(predicted_demand=1, current_drivers=100, hour=3)
    assert surge >= 1.0
