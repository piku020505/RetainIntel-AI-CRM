import json
import sys
import os

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

from ai_service import (
    build_customer_context,
    build_prompt,
    generate_retention_script,
    AIServiceUnavailable,
)
import ai_service


SAMPLE_PROFILE = {
    "name": "Priya Nair",
    "risk_tier": "High",
    "churn_probability": 78.0,
    "total_spend": 1500.0,
    "csm_name": "Asha Rao",
    "recommended_action": "CSM VIP Intervention",
    "retention_offer": "Complimentary 3-Month Plan Upgrade",
}
SAMPLE_SUBSCRIPTION = {"plan_name": "Pro", "monthly_price": 49.0, "tenure_months": 12}


def test_build_customer_context_counts_open_complaints_only():
    complaints = [
        {"category": "Billing", "status": "Open"},
        {"category": "Service Outage", "status": "Resolved"},
    ]
    ctx = build_customer_context(SAMPLE_PROFILE, SAMPLE_SUBSCRIPTION, [], complaints, [], [])
    assert ctx["open_complaint_count"] == 1
    assert ctx["open_complaint_categories"] == ["Billing"]


def test_build_customer_context_counts_unresolved_tickets_only():
    tickets = [
        {"status": "Open"},
        {"status": "Resolved"},
        {"status": "In Progress"},
    ]
    ctx = build_customer_context(SAMPLE_PROFILE, SAMPLE_SUBSCRIPTION, tickets, [], [], [])
    assert ctx["unresolved_ticket_count"] == 2


def test_build_customer_context_handles_missing_subscription():
    ctx = build_customer_context(SAMPLE_PROFILE, None, [], [], [], [])
    assert ctx["plan_name"] == "Unknown Plan"


def test_build_prompt_includes_key_facts_and_no_hallucination_instruction():
    ctx = build_customer_context(SAMPLE_PROFILE, SAMPLE_SUBSCRIPTION, [], [], [], [])
    prompt = build_prompt(ctx)
    assert "Priya Nair" in prompt
    assert "High" in prompt
    assert "do not invent facts" in prompt.lower()


def test_generate_retention_script_raises_when_no_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(AIServiceUnavailable):
        generate_retention_script(SAMPLE_PROFILE, SAMPLE_SUBSCRIPTION, [], [], [], [])


def test_generate_retention_script_parses_model_json(monkeypatch):
    """Mocks the network call so this test runs offline / in CI without a
    real API key, while still exercising the real parsing + validation path."""
    fake_response = json.dumps({
        "call_script": "Open with empathy, reference their VIP upgrade offer.",
        "email_draft": "Subject: We'd love to keep you...",
    })
    monkeypatch.setattr(ai_service, "call_claude", lambda prompt, model="claude-sonnet-4-6": fake_response)

    result = generate_retention_script(SAMPLE_PROFILE, SAMPLE_SUBSCRIPTION, [], [], [], [])
    assert "call_script" in result
    assert "email_draft" in result


def test_generate_retention_script_raises_on_malformed_json(monkeypatch):
    monkeypatch.setattr(ai_service, "call_claude", lambda prompt, model="claude-sonnet-4-6": "not valid json")
    with pytest.raises(ValueError):
        generate_retention_script(SAMPLE_PROFILE, SAMPLE_SUBSCRIPTION, [], [], [], [])
