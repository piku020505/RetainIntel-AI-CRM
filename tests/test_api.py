import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

from fastapi.testclient import TestClient
import main as backend_main


def get_client():
    return TestClient(backend_main.app)


def test_root_health_check(test_db):
    client = get_client()
    res = client.get("/")
    assert res.status_code == 200
    assert "running" in res.json()["message"].lower()


def test_kpis_endpoint(test_db):
    client = get_client()
    res = client.get("/api/kpis")
    assert res.status_code == 200
    body = res.json()
    assert body["total_customers"] == 3
    # 1 of 3 seeded customers is Churned
    assert body["churn_rate_pct"] == round(1 / 3 * 100, 2)
    # MRR = sum of monthly_price for Active subscriptions (Pro 49 + Basic 19)
    assert body["monthly_recurring_revenue"] == 68.0


def test_customers_list_endpoint(test_db):
    client = get_client()
    res = client.get("/api/customers")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 3
    assert len(body["data"]) == 3
    # Ordered by churn_probability DESC -> highest risk customer first
    assert body["data"][0]["customer_id"] == 1


def test_customers_list_filter_by_risk_tier(test_db):
    client = get_client()
    res = client.get("/api/customers", params={"risk_tier": "High"})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 1
    assert body["data"][0]["risk_tier"] == "High"


def test_customer_profile_found(test_db):
    client = get_client()
    res = client.get("/api/customers/1")
    assert res.status_code == 200
    body = res.json()
    assert body["profile"]["name"] == "Priya Nair"
    assert body["profile"]["total_spend"] == 500.0
    assert body["subscription"]["plan_name"] == "Pro"


def test_customer_profile_not_found(test_db):
    client = get_client()
    res = client.get("/api/customers/9999")
    assert res.status_code == 404


def test_retention_desk_endpoint(test_db):
    client = get_client()
    res = client.get("/api/retention/desk")
    assert res.status_code == 200
    body = res.json()
    assert len(body["high_risk_queue"]) == 1
    assert body["high_risk_queue"][0]["customer_id"] == 1


def test_segments_chart_endpoint(test_db):
    client = get_client()
    res = client.get("/api/analytics/segments")
    assert res.status_code == 200
    segments = {row["segment"]: row["count"] for row in res.json()}
    assert segments.get("High") == 1
    assert segments.get("Low") == 1


def test_ai_retention_script_without_api_key(test_db, monkeypatch):
    """With no ANTHROPIC_API_KEY configured, the endpoint should fail
    gracefully with a 503, not crash the server (see AIServiceUnavailable)."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    client = get_client()
    res = client.post("/api/ai/retention-script/1")
    assert res.status_code == 503
    assert "ANTHROPIC_API_KEY" in res.json()["detail"]


def test_ai_retention_script_customer_not_found(test_db):
    client = get_client()
    res = client.post("/api/ai/retention-script/9999")
    assert res.status_code == 404
