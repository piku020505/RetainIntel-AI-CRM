"""
ai_service.py — Gen AI Retention Assistant

Turns a customer's churn-risk profile into a ready-to-use, personalized
CSM call script + win-back email draft using an LLM (Anthropic Claude).

Design notes (why it's built this way):
- The context-building and prompt-building steps are pure functions with
  no network or DB calls, so they're fully unit-testable without needing
  a live API key (see tests/test_ai_service.py).
- The API call itself is isolated in `call_claude()` so it can be mocked
  in tests and swapped for a different provider later without touching
  the rest of the app.
- If ANTHROPIC_API_KEY isn't set, the service degrades gracefully (raises
  a clear, catchable error) instead of crashing the whole API — the rest
  of the dashboard keeps working even without an LLM key configured.
"""

import json
import os
from typing import Optional

from anthropic import Anthropic


class AIServiceUnavailable(Exception):
    """Raised when the Gen AI feature can't run (e.g. no API key configured)."""
    pass


def build_customer_context(profile: dict, subscription: Optional[dict],
                            tickets: list, complaints: list,
                            interactions: list, feedback: list) -> dict:
    """
    Reduces the full customer profile payload (as returned by
    GET /api/customers/{id}) down to the handful of facts an LLM actually
    needs to write a grounded, non-hallucinated retention message.

    Pure function — no I/O — so it's trivially unit-testable.
    """
    open_complaints = [c for c in complaints if c.get("status") == "Open"]
    unresolved_tickets = [
        t for t in tickets
        if t.get("status") not in ("Resolved", "Closed")
    ]
    latest_feedback = feedback[0] if feedback else None

    return {
        "name": profile.get("name", "the customer"),
        "risk_tier": profile.get("risk_tier", "Low"),
        "churn_probability_pct": profile.get("churn_probability", 0.0),
        "plan_name": (subscription or {}).get("plan_name", "Unknown Plan"),
        "monthly_price": (subscription or {}).get("monthly_price", 0.0),
        "tenure_months": (subscription or {}).get("tenure_months", 0),
        "total_spend": profile.get("total_spend", 0.0),
        "csm_name": profile.get("csm_name") or "the assigned CSM",
        "open_complaint_count": len(open_complaints),
        "open_complaint_categories": list({c.get("category") for c in open_complaints}),
        "unresolved_ticket_count": len(unresolved_tickets),
        "recommended_action": profile.get("recommended_action", ""),
        "retention_offer": profile.get("retention_offer", ""),
        "nps_score": latest_feedback.get("nps_score") if latest_feedback else None,
        "csat_score": latest_feedback.get("csat_score") if latest_feedback else None,
        "recent_interaction_count": len(interactions),
    }


def build_prompt(context: dict) -> str:
    """Builds the LLM prompt from a customer context dict. Pure function."""
    return f"""You are a customer-retention copywriting assistant for a SaaS company's Customer Success team.

Using ONLY the facts below (do not invent facts not listed here), produce a JSON object with exactly two keys:
- "call_script": a short, natural-sounding talking-points script (4-6 bullet-style sentences) a CSM can use on a retention call.
- "email_draft": a short, warm, non-pushy win-back email (subject + 3-4 sentence body) to send if the customer doesn't answer the call.

Tone: empathetic, specific, never generic corporate filler. Reference the customer's actual situation, not boilerplate.

Customer facts:
- Name: {context['name']}
- Risk tier: {context['risk_tier']} ({context['churn_probability_pct']}% predicted churn probability)
- Plan: {context['plan_name']} (₹{context['monthly_price']}/month, {context['tenure_months']} months tenure)
- Lifetime spend: ₹{context['total_spend']}
- Assigned CSM: {context['csm_name']}
- Open complaints: {context['open_complaint_count']} (categories: {', '.join(context['open_complaint_categories']) or 'none'})
- Unresolved support tickets: {context['unresolved_ticket_count']}
- Latest NPS score: {context['nps_score']}
- Latest CSAT score: {context['csat_score']}
- Model-recommended action: {context['recommended_action']}
- Retention offer on file: {context['retention_offer']}

Respond with ONLY the raw JSON object, no markdown fences, no preamble."""


def call_claude(prompt: str, model: str = "claude-sonnet-4-6") -> str:
    """Isolated network call — mocked out in tests."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise AIServiceUnavailable(
            "ANTHROPIC_API_KEY is not set. Add it to backend/.env to enable "
            "the Gen AI Retention Assistant feature."
        )
    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model=model,
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def generate_retention_script(profile: dict, subscription: Optional[dict],
                               tickets: list, complaints: list,
                               interactions: list, feedback: list) -> dict:
    """
    End-to-end entry point used by the /api/ai/retention-script/{id} route.
    Returns {"call_script": str, "email_draft": str}.
    Raises AIServiceUnavailable if no API key is configured.
    Raises ValueError if the model didn't return parseable JSON.
    """
    context = build_customer_context(profile, subscription, tickets, complaints, interactions, feedback)
    prompt = build_prompt(context)
    raw_text = call_claude(prompt)

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Model did not return valid JSON: {exc}") from exc

    if "call_script" not in result or "email_draft" not in result:
        raise ValueError("Model response missing expected keys")

    return result
