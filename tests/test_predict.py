from fastapi.testclient import TestClient
from app.main import app

def test_predict_endpoint():
    payload = {
        "seller_id": "seller_123",
        "total_items": 2,
        "unique_products": 2,
        "total_weight_g": 1500.0,
        "unique_categories": 2,
        "purchase_hour": 14,
        "purchase_month": 6,
        "purchase_weekday": 2,
        "is_weekend": 0,
        "hour_sin": 0.5,
        "hour_cos": 0.86,
        "weekday_sin": 0.78,
        "weekday_cos": 0.62 
    }
    with TestClient(app) as client:
        response = client.post("/predict",json=payload)
    
    assert response.status_code == 200

    result = response.json()

    assert "mae_estimate_days" in result
    assert "raw_p90_days" in result
    assert "calibrated_p90_days" in result
    assert "promised_delivery_days" in result

    assert isinstance(result["mae_estimate_days"], (int, float))
    assert isinstance(result["raw_p90_days"], (int, float))
    assert isinstance(result["calibrated_p90_days"], (int, float))
    assert isinstance(result["promised_delivery_days"], int)

    assert result["mae_estimate_days"] >= 0
    assert result["raw_p90_days"] >= 0
    assert result["calibrated_p90_days"] >= 0
    assert result["promised_delivery_days"] > 0

def test_predict_rejects_invalid_input():
    payload = {
        "seller_id": "seller_123",
        "total_items": 0,
        "unique_products": 2,
        "total_weight_g": 1500.0,
        "unique_categories": 2,
        "purchase_hour": 14,
        "purchase_month": 6,
        "purchase_weekday": 2,
        "is_weekend": 0,
        "hour_sin": 0.5,
        "hour_cos": 0.86,
        "weekday_sin": 0.78,
        "weekday_cos": 0.62
    }

    with TestClient(app) as client:
        response = client.post("/predict", json=payload)

    assert response.status_code == 422