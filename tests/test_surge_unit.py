PEAK_HOURS = {7, 8, 9, 12, 13, 17, 18, 19}
MIN_SURGE = 1.0
MAX_SURGE = 2.0
PEAK_BONUS = 0.1


def calculate_surge(predicted_demand: int, current_drivers: int, hour: int) -> float:
    if current_drivers == 0:
        return MAX_SURGE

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

    if hour in PEAK_HOURS:
        surge += PEAK_BONUS

    return max(MIN_SURGE, min(MAX_SURGE, round(surge, 2)))


def test_surge_no_drivers():
    assert calculate_surge(5, 0, 10) == 2.0


def test_surge_balanced():
    assert calculate_surge(3, 5, 10) == 1.0


def test_surge_high_demand():
    assert calculate_surge(10, 3, 10) >= 1.7


def test_surge_peak_hour_bonus():
    off_peak = calculate_surge(5, 4, 10)
    peak = calculate_surge(5, 4, 8)
    assert peak >= off_peak


def test_surge_capped_at_2x():
    assert calculate_surge(100, 1, 8) <= 2.0


def test_surge_minimum_1x():
    assert calculate_surge(1, 100, 3) >= 1.0


def test_surge_ratio_thresholds():
    assert calculate_surge(4, 5, 10) == 1.2
    assert calculate_surge(8, 5, 10) == 1.7
    assert calculate_surge(11, 5, 10) == 2.0
