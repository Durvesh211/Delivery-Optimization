from fastapi.testclient import TestClient
from app.main import app


def create_order():
    return {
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


def test_batch_prediction_endpoint():
    payload = {
        "orders": [create_order(), create_order()]
    }

    with TestClient(app) as client:
        response = client.post("/predict/batch", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["count"] == 2
    assert len(result["predictions"]) == 2


def test_batch_rejects_empty_orders():
    payload = {"orders": []}

    with TestClient(app) as client:
        response = client.post("/predict/batch", json=payload)

    assert response.status_code == 422