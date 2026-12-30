import sqlite3

import pytest
from fastapi.testclient import TestClient

from .Expanse_tracker import db

from .Expanse_tracker import analytics, api, core

@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "test.db")

def test_money_is_exact():
    assert core.to_paise("0.10") + core.to_paise("0.20") == core.to_paise("0.30")

@pytest.mark.parametrize("bad", ["abc","0","-5","1.005","NaN","Infinity"])
def test_bad_amounts(bad):
    with pytest.raises(ValueError):
        core.to_paise(bad)

def test_categorize():
    assert core.categorize("uber to office") == "transport"
    assert core.categorize("business cars") == "other"

def test_summary(path):
    core.record(path, "300", "lunch", spent_on="2026-12-01")
    core.record(path, "100", "metro", spent_on="2026-12-02")
    core.record(path, "999", "rent", spent_on="2026-11-30")
    report = analytics.summary(path, "2026-12")
    assert report["total"] == 400
    assert report["categories"][0] == {"category": "Food", "total": 300, "percent": 75.0}

def test_existing_database_is_migrated_without_losing_expenses(tmp_path):
    path = str(tmp_path / "existing.db")
    with sqlite3.connect(path) as conn:
        conn.execute(
            "CREATE TABLE expenses (id INTEGER PRIMARY KEY, spent_on TEXT NOT NULL, "
            "amount INTEGER NOT NULL, category TEXT NOT NULL, description TEXT NOT NULL)"
        )
        conn.execute(
            "INSERT INTO expenses VALUES (1, '2026-12-05', 4950, 'Food', 'coffee')"
        )

    with db.connect(path) as conn:
        rows = db.list_expenses(conn, include_deleted=True)
        assert len(rows) == 1
        assert rows[0]["description"] == "coffee"
        assert rows[0]["deleted_at"] is None
        assert db.delete_expense(conn, 1)
        assert db.list_expenses(conn) == []
        archived = db.list_expenses(conn, include_deleted=True)
        assert archived[0]["deleted_at"] is not None

def test_api(path, monkeypatch):
    monkeypatch.setattr(api, "DB_PATH", path)
    client = TestClient(api.app)
    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert "Spending overview" in dashboard.text
    body = {"amount": "49.50", "description": "coffee", "spent_on": "2026-12-05"}
    created = client.post("/expenses", json=body)
    assert created.status_code == 201
    assert created.json()["category"] == "Food"
    chart = client.get("/charts/categories/2026-12")
    assert chart.content.startswith(b"\x89PNG")
    assert client.get("/reports/2026-13").status_code == 422
    assert client.delete(f"/expenses/{created.json()['id']}").status_code == 204
    assert client.get("/expenses").json() == []
    history = client.get("/expenses/history").json()
    assert len(history) == 1
    assert history[0]["description"] == "coffee"
    assert history[0]["deleted_at"] is not None
    assert client.get("/charts/trend").status_code == 404
