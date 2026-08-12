import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

from retention_engine import apply_ai_rules


def _row(prob, spend):
    return {"churn_probability": prob, "total_spend": spend}


def test_high_risk_high_value_gets_vip_intervention():
    result = apply_ai_rules(_row(0.85, 1500.0))
    risk_tier, action, offer, benefit = result
    assert risk_tier == "High"
    assert action == "CSM VIP Intervention"


def test_high_risk_low_value_gets_automated_offer():
    result = apply_ai_rules(_row(0.90, 200.0))
    risk_tier, action, offer, benefit = result
    assert risk_tier == "High"
    assert action == "Automated Win-Back Offer"


def test_medium_risk_high_value_gets_proactive_checkin():
    result = apply_ai_rules(_row(0.50, 1200.0))
    risk_tier, action, offer, benefit = result
    assert risk_tier == "Medium"
    assert action == "Proactive CSM Check-in"


def test_medium_risk_low_value_gets_feature_enablement():
    result = apply_ai_rules(_row(0.40, 300.0))
    risk_tier, action, offer, benefit = result
    assert risk_tier == "Medium"
    assert action == "Feature Enablement Campaign"


def test_low_risk_gets_standard_nurture():
    result = apply_ai_rules(_row(0.10, 5000.0))
    risk_tier, action, offer, benefit = result
    assert risk_tier == "Low"
    assert action == "Standard Nurture"
    assert benefit == "None"


def test_tier_boundaries_are_inclusive_of_thresholds():
    # Exactly at the 0.70 boundary should count as High, not Medium
    assert apply_ai_rules(_row(0.70, 0.0))[0] == "High"
    # Exactly at the 0.35 boundary should count as Medium, not Low
    assert apply_ai_rules(_row(0.35, 0.0))[0] == "Medium"
