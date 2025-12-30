import os
import sys
import json
import pytest
from fastapi.testclient import TestClient

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from app.main import app


client = TestClient(app)


def test_detect_rule_based():
    payload = {
        "transactions": [
            {"id": "t1", "user_id": "u1", "date": "2025-12-01", "description": "Netflix subscription", "amount": 12.99},
            {"id": "t2", "user_id": "u1", "date": "2025-12-02", "description": "Coffee", "amount": 4.5},
        ]
    }
    r = client.post("/detect_recurring", json=payload)
    assert r.status_code == 200
    assert isinstance(r.json()["predictions"], list)
