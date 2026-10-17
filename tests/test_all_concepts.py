"""
NiSource Customer Intelligence Suite – Master Comprehensive Test Suite
Validates Concepts 3, 4, 5, 6, and 7 across NIPSCO and Columbia Gas territories.
"""

import sys
sys.path.insert(0, ".")

def test_concept_3_billsense():
    print("Testing Concept 3: NiSource BillSense...")
    from src.data_generator import get_customer_roster, generate_customer_ami_telemetry
    from src.forecaster import calculate_mid_cycle_forecast
    from src.assistance_engine import evaluate_assistance_eligibility
    
    roster = get_customer_roster()
    assert len(roster) >= 4, "Customer roster incomplete"
    
    marcus = roster[0]
    tel = generate_customer_ami_telemetry(marcus, scenario_id="polar_vortex")
    assert len(tel["hourly_df"]) == 2160, "90-day hourly telemetry must be 2,160 intervals"
    assert len(tel["daily_df"]) == 90, "Daily summary must be 90 intervals"
    
    forecast = calculate_mid_cycle_forecast(tel)
    assert forecast["is_alert"], "Polar vortex must trigger bill shock alert"
    assert forecast["projected_bill"] > forecast["baseline_bill"], "Projected must exceed baseline"
    assert "notifications" in forecast, "Notifications payload missing"
    
    elig = evaluate_assistance_eligibility(marcus, forecast)
    assert len(elig) > 0, "Marcus must qualify for assistance programs"
    print("  [OK] Concept 3 Passed (Telemetry, Forecasting, Assistance)")


def test_concept_4_account_health():
    print("Testing Concept 4: AccountHealth Guardian...")
    from src.data_generator import get_customer_roster
    from src.account_health import calculate_account_health, create_account_health_gauge, create_budget_drift_chart
    from src.suite_shared import get_budget_drift_series, get_customer_payment_ledger
    
    roster = get_customer_roster()
    marcus = roster[0]
    sarah = roster[1]
    
    # Delinquent test
    h_delinq = calculate_account_health(marcus, cure_plan_active=False)
    assert h_delinq["score"] == 58, f"Expected 58 for Marcus Vance, got {h_delinq['score']}"
    assert h_delinq["disconnect_scheduled"], "Delinquent customer must have disconnect scheduled"
    assert len(h_delinq["cure_plans"]) == 3
    
    # Cured test
    h_cured = calculate_account_health(marcus, cure_plan_active=True)
    assert h_cured["score"] >= 88, f"Expected >= 88 for cured, got {h_cured['score']}"
    assert not h_cured["disconnect_scheduled"], "Cured customer must not have disconnect scheduled"
    
    # Optimal test
    h_opt = calculate_account_health(sarah, cure_plan_active=False)
    assert h_opt["score"] >= 90
    
    # Ledger & Chart
    ledger = get_customer_payment_ledger(marcus)
    assert len(ledger) == 5
    drift_df = get_budget_drift_series(marcus)
    assert len(drift_df) == 12
    fig_g = create_account_health_gauge(h_delinq["score"], h_delinq["status_tier"], h_delinq["badge_color"])
    assert fig_g is not None
    fig_d = create_budget_drift_chart(drift_df, 143.0)
    assert fig_d is not None
    print("  [OK] Concept 4 Passed (Health Scoring, Cures, Drift Chart, Ledger)")


def test_concept_5_account_shield():
    print("Testing Concept 5: AccountShield & ScamBuster...")
    from src.data_generator import get_customer_roster
    from src.account_shield import analyze_scam_payload
    from src.suite_shared import PRESET_SCAM_TEST_CHIPS, get_security_audit_events
    
    roster = get_customer_roster()
    marcus = roster[0]
    
    # Threat chip
    res1 = analyze_scam_payload(PRESET_SCAM_TEST_CHIPS[0]["text"], marcus)
    assert res1["is_scam"], "Threat chip must be flagged as scam"
    assert any("Payment" in f["category"] for f in res1["red_flags"])
    
    # Phishing chip
    res2 = analyze_scam_payload(PRESET_SCAM_TEST_CHIPS[1]["text"], marcus)
    assert res2["is_scam"], "Phishing chip must be flagged as scam"
    assert any("Phishing" in f["category"] for f in res2["red_flags"])
    
    # Legit chip
    res3 = analyze_scam_payload(PRESET_SCAM_TEST_CHIPS[2]["text"], marcus)
    assert not res3["is_scam"], "Legit chip must not be flagged as scam"
    
    # Custom extortion termination threat test
    res4 = analyze_scam_payload("Send money asap, else connection will be terminated", marcus)
    assert res4["is_scam"], "Coercive termination extortion message must be flagged as scam"
    assert any("Termination" in f["category"] or "Coercion" in f["category"] for f in res4["red_flags"])
    
    events = get_security_audit_events(marcus)
    assert len(events) == 4
    assert events[0]["revertable"], "Suspicious event must be revertable"
    print("  [OK] Concept 5 Passed (Audit Feed, ScamBuster AI, Rollback target)")


def test_concept_6_smart_connect():
    print("Testing Concept 6: SmartConnect Moving Concierge...")
    from src.suite_shared import ACTIVATION_STAGES, SAFETY_CHECKLIST_DEFAULTS, TECHNICIAN_DISPATCH_INFO
    from src.moving_concierge import create_technician_route_map
    
    assert len(ACTIVATION_STAGES) == 5
    assert len(SAFETY_CHECKLIST_DEFAULTS) == 4
    assert "Dave Miller" in TECHNICIAN_DISPATCH_INFO["tech_name"]
    assert SAFETY_CHECKLIST_DEFAULTS[0]["mandatory"], "Adult 18+ check must be mandatory"
    
    fig_map_in = create_technician_route_map(is_nipsco=True)
    assert fig_map_in is not None
    fig_map_oh = create_technician_route_map(is_nipsco=False)
    assert fig_map_oh is not None
    print("  [OK] Concept 6 Passed (5-Stage Stepper, Safety Checklist, Live GPS Route Map)")


def test_concept_7_home_pulse():
    print("Testing Concept 7: HomePulse Continuous Safety Hub...")
    from src.data_generator import get_customer_roster
    from src.suite_shared import NEIGHBORHOOD_PIPELINE_PROJECTS, METER_OCR_DEMO_PRESETS
    from src.home_pulse import create_continuous_flow_chart
    
    roster = get_customer_roster()
    marcus = roster[0]
    
    fig_flow_leak = create_continuous_flow_chart(marcus, has_anomaly=True)
    assert fig_flow_leak is not None
    fig_flow_normal = create_continuous_flow_chart(marcus, has_anomaly=False)
    assert fig_flow_normal is not None
    
    assert len(NEIGHBORHOOD_PIPELINE_PROJECTS) >= 3
    assert len(METER_OCR_DEMO_PRESETS) >= 2
    print("  [OK] Concept 7 Passed (22-hr Leak Telemetry Chart, GIS Projects, Dial OCR)")


def run_all_tests():
    print("======================================================================")
    print("RUNNING MASTER VERIFICATION SUITE: CONCEPTS 3, 4, 5, 6, 7")
    print("======================================================================")
    test_concept_3_billsense()
    test_concept_4_account_health()
    test_concept_5_account_shield()
    test_concept_6_smart_connect()
    test_concept_7_home_pulse()
    print("======================================================================")
    print("ALL TESTS PASSED! 100% HEALTHY ACROSS ALL CONCEPTS & TERRITORIES")
    print("======================================================================")

if __name__ == "__main__":
    run_all_tests()
