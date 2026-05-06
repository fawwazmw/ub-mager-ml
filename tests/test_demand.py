from app.models.demand_predictor import DemandPredictor


def test_fallback_prediction_returns_correct_count():
    predictor = DemandPredictor()
    predictions = predictor._fallback_prediction(hours_ahead=6)
    assert len(predictions) == 6


def test_fallback_prediction_has_required_fields():
    predictor = DemandPredictor()
    predictions = predictor._fallback_prediction(hours_ahead=3)

    for p in predictions:
        assert "time" in p
        assert "hour" in p
        assert "predicted_rides" in p
        assert "lower_bound" in p
        assert "upper_bound" in p


def test_fallback_prediction_non_negative():
    predictor = DemandPredictor()
    predictions = predictor._fallback_prediction(hours_ahead=24)

    for p in predictions:
        assert p["predicted_rides"] >= 0
        assert p["lower_bound"] >= 0
        assert p["upper_bound"] >= p["predicted_rides"]


def test_fallback_peak_hours_higher():
    predictor = DemandPredictor()
    predictions = predictor._fallback_prediction(hours_ahead=24)

    peak_predictions = [p for p in predictions if p["hour"] in {7, 8, 9, 12, 13, 17, 18, 19}]
    off_peak_predictions = [p for p in predictions if p["hour"] in {0, 1, 2, 3, 4}]

    if peak_predictions and off_peak_predictions:
        avg_peak = sum(p["predicted_rides"] for p in peak_predictions) / len(peak_predictions)
        avg_off = sum(p["predicted_rides"] for p in off_peak_predictions) / len(off_peak_predictions)
        assert avg_peak > avg_off


def test_needs_retrain_initially():
    predictor = DemandPredictor()
    assert predictor.needs_retrain() is True
