"""
NiSource Customer Intelligence Suite – Shared State & Foundation Layer
Module: src/suite_shared.py

Provides common data structures, mock event streams, moving concierge state,
and continuous flow leak injection for Concepts 4, 5, 6, and 7.
Maintains 100% non-invasive backwards compatibility with existing Concept 3 modules.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

# =============================================================================
# 1. Multi-Concept Platform Metadata & Definitions
# =============================================================================

CONCEPTS_METADATA = {
    "concept_3": {
        "id": "concept_3",
        "title": "Concept 3: NiSource BillSense™",
        "tagline": "Proactive Bill Shock Forecaster & Energy Assistance Copilot",
        "icon": "⚡",
        "pillar": "Customer Experience & Affordability",
        "color": "#004B87"
    },
    "concept_4": {
        "id": "concept_4",
        "title": "Concept 4: AccountHealth Guardian™",
        "tagline": "Delinquency Mitigation & Self-Service Payment Cures",
        "icon": "💳",
        "pillar": "Account Health & Financial Collections",
        "color": "#10B981"
    },
    "concept_5": {
        "id": "concept_5",
        "title": "Concept 5: AccountShield & ScamBuster™",
        "tagline": "Zero-Trust Account Integrity & Real-Time Fraud Defense",
        "icon": "🛡️",
        "pillar": "Cyber Security & Brand Protection",
        "color": "#DC2626"
    },
    "concept_6": {
        "id": "concept_6",
        "title": "Concept 6: SmartConnect Moving Concierge™",
        "tagline": "Frictionless Service Moves & Live Relight Safety Tracking",
        "icon": "🚚",
        "pillar": "Customer Onboarding & Field Logistics",
        "color": "#F59E0B"
    },
    "concept_7": {
        "id": "concept_7",
        "title": "Concept 7: HomePulse Safety Hub™",
        "tagline": "Continuous Flow Leak Detection & Meter Dial OCR",
        "icon": "🔍",
        "pillar": "Asset Safety & Public Transparency",
        "color": "#8B5CF6"
    }
}

# =============================================================================
# 2. Concept 4: AccountHealth & Financial Guardian Mock Ledger & Aging
# =============================================================================

def get_customer_payment_ledger(customer: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Generates a realistic 6-month billing and payment history ledger.
    Tailors delinquency to customer's past_due balance (e.g. Marcus Vance has $148.20 overdue).
    """
    now = datetime.now()
    past_due = float(customer.get("past_due", 0.0))
    is_delinquent = past_due > 0
    
    ledger = []
    
    # Month 1 (Current / Most recent cycle - overdue if customer has past_due)
    month_1_date = (now - timedelta(days=7)).strftime("%b %d, %Y")
    month_1_due = (now - timedelta(days=2)).strftime("%b %d, %Y")
    ledger.append({
        "statement_date": month_1_date,
        "due_date": month_1_due,
        "cycle_desc": "Oct 2026 Billing Cycle",
        "amount_billed": 148.20 if is_delinquent else 112.40,
        "amount_paid": 0.0 if is_delinquent else 112.40,
        "balance_remaining": past_due if is_delinquent else 0.0,
        "status": "UNPAID - OVERDUE" if is_delinquent else "PAID IN FULL",
        "status_color": "danger" if is_delinquent else "success",
        "payment_method": "AutoPay Failed (NSF)" if is_delinquent else "AutoPay (ACH ...4102)"
    })
    
    # Month 2 (Prior month)
    month_2_date = (now - timedelta(days=37)).strftime("%b %d, %Y")
    month_2_due = (now - timedelta(days=32)).strftime("%b %d, %Y")
    ledger.append({
        "statement_date": month_2_date,
        "due_date": month_2_due,
        "cycle_desc": "Sep 2026 Billing Cycle",
        "amount_billed": 98.50,
        "amount_paid": 98.50,
        "balance_remaining": 0.0,
        "status": "PAID IN FULL",
        "status_color": "success",
        "payment_method": "One-Time Debit Card"
    })
    
    # Month 3
    month_3_date = (now - timedelta(days=67)).strftime("%b %d, %Y")
    month_3_due = (now - timedelta(days=62)).strftime("%b %d, %Y")
    ledger.append({
        "statement_date": month_3_date,
        "due_date": month_3_due,
        "cycle_desc": "Aug 2026 Billing Cycle",
        "amount_billed": 104.20,
        "amount_paid": 104.20,
        "balance_remaining": 0.0,
        "status": "PAID IN FULL",
        "status_color": "success",
        "payment_method": "AutoPay (ACH ...4102)"
    })
    
    # Month 4
    month_4_date = (now - timedelta(days=97)).strftime("%b %d, %Y")
    month_4_due = (now - timedelta(days=92)).strftime("%b %d, %Y")
    ledger.append({
        "statement_date": month_4_date,
        "due_date": month_4_due,
        "cycle_desc": "Jul 2026 Billing Cycle",
        "amount_billed": 88.00,
        "amount_paid": 88.00,
        "balance_remaining": 0.0,
        "status": "PAID IN FULL",
        "status_color": "success",
        "payment_method": "AutoPay (ACH ...4102)"
    })
    
    # Month 5
    month_5_date = (now - timedelta(days=127)).strftime("%b %d, %Y")
    month_5_due = (now - timedelta(days=122)).strftime("%b %d, %Y")
    ledger.append({
        "statement_date": month_5_date,
        "due_date": month_5_due,
        "cycle_desc": "Jun 2026 Billing Cycle",
        "amount_billed": 76.50,
        "amount_paid": 76.50,
        "balance_remaining": 0.0,
        "status": "PAID IN FULL",
        "status_color": "success",
        "payment_method": "AutoPay (ACH ...4102)"
    })
    
    return ledger


def get_budget_drift_series(customer: Dict[str, Any]) -> pd.DataFrame:
    """
    Generates a 12-month budget billing tracking series showing actual consumption
    vs. levelized monthly installments, highlighting cumulative drift.
    """
    months = ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
    
    # Levelized monthly installment
    budget_installment = 135.0
    
    # Typical actual heating season bell curve (winter peak vs summer valley)
    # Total sums to 1,716.0 ($143.00/mo average), creating an actual $8.00/mo drift against $135.00/mo
    actual_costs = [125.0, 195.0, 265.0, 240.0, 185.0, 115.0, 80.0, 70.0, 75.0, 95.0, 115.0, 156.0]
    
    # Calculate cumulative drift
    cumulative_drift = []
    running_diff = 0.0
    for actual in actual_costs:
        # positive diff means actual was higher than budget (deficit owed by customer)
        running_diff += (actual - budget_installment)
        cumulative_drift.append(round(running_diff, 2))
        
    return pd.DataFrame({
        "Month": months,
        "Budget_Installment": [budget_installment] * 12,
        "Actual_Consumption_Cost": actual_costs,
        "Cumulative_Settlement_Drift": cumulative_drift
    })


# =============================================================================
# 3. Concept 5: AccountShield & ScamBuster Data
# =============================================================================

def get_security_audit_events(customer: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Generates chronological audit feed of security and profile events.
    Includes an anomalous Geo-IP bank edit event for demonstration.
    """
    now = datetime.now()
    
    return [
        {
            "id": "SEC-EVT-904",
            "timestamp": (now - timedelta(hours=3, minutes=15)).strftime("%b %d, %Y at %I:%M %p"),
            "event_type": "Direct Debit ACH Updated",
            "actor": "Web Self-Service Portal",
            "ip_address": "198.51.100.44",
            "location": "Dallas, TX (Unfamiliar Location)",
            "is_suspicious": True,
            "severity": "HIGH",
            "details": "Checking account updated from Chase (...4102) to Wells Fargo (...8829).",
            "revertable": True,
            "revert_target": "Chase Bank (...4102)"
        },
        {
            "id": "SEC-EVT-882",
            "timestamp": (now - timedelta(days=2, hours=5)).strftime("%b %d, %Y at %I:%M %p"),
            "event_type": "Notification Preference Changed",
            "actor": "Mobile App (iOS)",
            "ip_address": "73.158.42.11",
            "location": customer.get("city", "Gary, IN"),
            "is_suspicious": False,
            "severity": "INFO",
            "details": "Paperless billing delivery verified for primary email.",
            "revertable": False,
            "revert_target": None
        },
        {
            "id": "SEC-EVT-719",
            "timestamp": (now - timedelta(days=14)).strftime("%b %d, %Y at %I:%M %p"),
            "event_type": "Authorized Contact Added",
            "actor": "CSR Telephone Assisted",
            "ip_address": "Internal NiSource CSR Console",
            "location": "Merrillville Operations Center",
            "is_suspicious": False,
            "severity": "INFO",
            "details": "Authorized contact 'Spouse / Secondary' added for bill inquiries.",
            "revertable": False,
            "revert_target": None
        },
        {
            "id": "SEC-EVT-602",
            "timestamp": (now - timedelta(days=45)).strftime("%b %d, %Y at %I:%M %p"),
            "event_type": "Portal Password Changed",
            "actor": "Web Self-Service Portal",
            "ip_address": "73.158.42.11",
            "location": customer.get("city", "Gary, IN"),
            "is_suspicious": False,
            "severity": "INFO",
            "details": "Password changed successfully via Two-Factor SMS Verification.",
            "revertable": False,
            "revert_target": None
        }
    ]


PRESET_SCAM_TEST_CHIPS = [
    {
        "id": "scam_shutoff_zelle",
        "title": "🚨 Urgent 45-Min Shutoff Demand (Zelle / Prepaid)",
        "snippet": "Columbia Gas Urgent: Disconnect crew dispatched. Service will be shut off in 45 min due to $189 past due. Call 800-555-0199 or Zelle $189 now to avoid $250 fee.",
        "text": "COLUMBIA GAS NOTICE: Immediate disconnection scheduled for today due to unpaid balance of $189.20. Disconnect technician is in your area. To cancel disconnection, you must send payment immediately via Zelle or Vanilla Visa prepaid card to payment@columbiagas-prevention.com or call 1-800-555-0199 within 45 minutes.",
        "is_scam": True,
        "verdict": "CONFIRMED UTILITY IMPERSONATION SCAM",
        "explanation": (
            "1. NiSource operating companies (NIPSCO & Columbia Gas) NEVER demand payment via Zelle, CashApp, Venmo, or prepaid gift cards.\n"
            "2. Utilities are required by law to send written disconnection notices at least 14 days in advance; field shutoffs are never ordered on 45 minutes notice.\n"
            "3. Your actual account balance is $0.00 or already covered by standard payment arrangements."
        )
    },
    {
        "id": "scam_overpayment_phish",
        "title": "🎣 Fake Overpayment Refund Link Phishing",
        "snippet": "NiSource Alert: You have an unclaimed overpayment refund of $94.20. Click http://nisource-refund-claim.xyz to deposit into bank account.",
        "text": "NiSource Billing Update: Account Audit indicates an overpayment credit of $94.20 on your latest statement. Direct deposit claim expires in 24 hours. Click secure portal: http://nisource-refund-claim.xyz to verify your routing and account number.",
        "is_scam": True,
        "verdict": "CONFIRMED PHISHING FRAUD",
        "explanation": (
            "1. NiSource never issues refunds via third-party web domains like '.xyz'. All genuine utility links use official domains: 'nipsco.com' or 'columbiagasohio.com'.\n"
            "2. Overpayment balances are automatically credited to your next monthly bill statement—NiSource will never ask you to re-enter your banking credentials on an external site."
        )
    },
    {
        "id": "legit_statement_notice",
        "title": "✅ Legitimate Official Utility Reminder",
        "snippet": "NIPSCO Notice: Your monthly statement is ready to view. Scheduled AutoPay will process on Oct 24 for $112.40.",
        "text": "NIPSCO Notification: Your monthly billing statement for Account # 94210-9 is now available online. Your scheduled AutoPay payment of $112.40 will process on October 24, 2026. View statement securely at nipsco.com or on the NIPSCO Mobile App.",
        "is_scam": False,
        "verdict": "VERIFIED LEGITIMATE NISOURCE NOTIFICATION",
        "explanation": (
            "1. Points to official 'nipsco.com' portal without demanding third-party apps.\n"
            "2. Accurately references standard AutoPay scheduled processing with advance notice.\n"
            "3. Contains no coercive or threatening language."
        )
    }
]


# =============================================================================
# 4. Concept 6: SmartConnect & Moving Concierge Data
# =============================================================================

ACTIVATION_STAGES = [
    {
        "stage_num": 1,
        "key": "APPLICATION_SUBMITTED",
        "title": "Application Submitted",
        "desc": "Start service request processed for 742 Evergreen Terrace.",
        "status": "COMPLETED",
        "timestamp": "Oct 12, 2026 - 09:30 AM"
    },
    {
        "stage_num": 2,
        "key": "IDENTITY_VERIFIED",
        "title": "Identity & Address Verified",
        "desc": "Soft credit & meter eligibility confirmed (no security deposit required).",
        "status": "COMPLETED",
        "timestamp": "Oct 12, 2026 - 09:32 AM"
    },
    {
        "stage_num": 3,
        "key": "INSPECTION_SCHEDULED",
        "title": "In-Home Safety Inspection Scheduled",
        "desc": "Mandatory gas turn-on and appliance relight appointment.",
        "status": "ACTIVE",
        "timestamp": "Scheduled: Friday, Oct 23 (10:00 AM – 12:00 PM)"
    },
    {
        "stage_num": 4,
        "key": "TECH_EN_ROUTE",
        "title": "Day-of-Service Technician Live ETA",
        "desc": "Service van en route with real-time GPS tracking.",
        "status": "PENDING",
        "timestamp": "Estimated Arrival: 10:25 AM"
    },
    {
        "stage_num": 5,
        "key": "GAS_CERTIFIED",
        "title": "Gas Turned On & Safety Certified",
        "desc": "Appliance pressure test passed & safety sign-off completed.",
        "status": "PENDING",
        "timestamp": "Pending On-Site Inspection"
    }
]

SAFETY_CHECKLIST_DEFAULTS = [
    {
        "id": "chk_adult",
        "label": "Adult age 18+ present inside the home during full appointment window (Required by Utility Safety Code)",
        "checked": True,
        "mandatory": True
    },
    {
        "id": "chk_pets",
        "label": "Domestic pets safely secured in a separate closed room or kennel",
        "checked": True,
        "mandatory": True
    },
    {
        "id": "chk_basement_access",
        "label": "Clear, unobstructed 3-foot walking path to basement gas meter, furnace, and water heater",
        "checked": False,
        "mandatory": True,
        "requires_photo": True
    },
    {
        "id": "chk_water_power",
        "label": "Municipal water and electric service are already active at the new residence",
        "checked": True,
        "mandatory": True
    }
]

TECHNICIAN_DISPATCH_INFO = {
    "tech_name": "Dave Miller",
    "title": "Columbia Gas Certified Gas Specialist (14 yrs experience)",
    "vehicle_id": "Service Van #CG-4180",
    "stops_away": 2,
    "eta_minutes": 20,
    "current_status": "En Route from Maple Heights service call",
    "contact_phone": "(614) 555-0182",
    "reschedule_options": [
        "Today: 2:30 PM – 4:30 PM (Neighbor Route Swap)",
        "Tomorrow: 9:00 AM – 11:00 AM (Priority Morning)",
        "Monday: 1:00 PM – 3:00 PM (Standard)"
    ]
}


# =============================================================================
# 5. Concept 7: HomePulse Continuous Safety Anomaly Data & Generator
# =============================================================================

def inject_continuous_flow_anomaly(
    df_telemetry: pd.DataFrame,
    duration_hours: int = 22,
    continuous_rate_ccf: float = 0.38
) -> pd.DataFrame:
    """
    Clones telemetry and injects an abnormal continuous non-zero gas flow
    for the most recent `duration_hours` (e.g. 22 consecutive hours of 0.38 CCF/hr).
    Simulates a stuck water heater temperature/pressure relief valve or space heater.
    """
    df = df_telemetry.copy()
    vol_col = "gas_volume" if "gas_volume" in df.columns else ("gas_usage_ccf" if "gas_usage_ccf" in df.columns else None)
    if vol_col is None:
        df["is_continuous_anomaly"] = False
        return df
        
    total_len = len(df)
    start_idx = max(0, total_len - duration_hours)
    
    # Inject flatline consumption with minimal realistic micro-jitter
    noise = np.random.normal(0, 0.015, duration_hours)
    injected_vals = np.clip(continuous_rate_ccf + noise, 0.30, 0.50)
    
    df.iloc[start_idx:total_len, df.columns.get_loc(vol_col)] = injected_vals
    
    # Add flag indicator
    df["is_continuous_anomaly"] = False
    df.iloc[start_idx:total_len, df.columns.get_loc("is_continuous_anomaly")] = True
    
    return df


NEIGHBORHOOD_PIPELINE_PROJECTS = [
    {
        "id": "PROJ-CG-882",
        "project_name": "Maple Avenue 8-inch Gas Main Modernization",
        "contractor": "NiSource Utility Infrastructure Services",
        "distance_miles": 0.3,
        "status": "ACTIVE WORK IN PROGRESS",
        "dates": "Oct 10 – Nov 14, 2026",
        "scope": "Replacing vintage bare-steel main with modern corrosion-proof polyethylene pipe.",
        "customer_impact": "No gas service interruption. Minor street shoulder parking restrictions.",
        "badge_color": "warning"
    },
    {
        "id": "PROJ-CG-891",
        "project_name": "Oak Street Modern AMR Regulator Station Upgrade",
        "contractor": "Miller Pipeline Contractors",
        "distance_miles": 0.8,
        "status": "SCHEDULED UPCOMING",
        "dates": "Starts Nov 02, 2026",
        "scope": "Automated remote pressure monitoring & over-pressure shutoff safety valve installation.",
        "customer_impact": "Zero customer outage. Work contained inside fenced utility easement.",
        "badge_color": "info"
    },
    {
        "id": "PROJ-CG-744",
        "project_name": "5th Street Gas Service Line Replacements",
        "contractor": "NiSource In-House Operations",
        "distance_miles": 1.4,
        "status": "COMPLETED & SAFETY VERIFIED",
        "dates": "Completed Oct 08, 2026",
        "scope": "Modernized 24 residential service lines with automatic excess flow safety valves.",
        "customer_impact": "Fully restored. Pavement and turf restoration complete.",
        "badge_color": "success"
    }
]

METER_OCR_DEMO_PRESETS = [
    {
        "id": "meter_sample_1",
        "label": "Gas Meter Dial A: Standard 4-Dial Mechanical Register",
        "reading_value": "0 4 8 2 1",
        "unit": "CCF",
        "ocr_confidence": 98.4,
        "validation_status": "VALIDATED",
        "prior_cycle_read": "0 4 6 9 8",
        "calculated_usage": "123 CCF (Normal Seasonal Range)",
        "explanation": "Computer vision verified 4 dial indexes. Aligns perfectly with historical cycle baseline."
    },
    {
        "id": "meter_sample_2",
        "label": "Gas Meter Dial B: High-Usage Winter Register",
        "reading_value": "0 5 1 4 4",
        "unit": "CCF",
        "ocr_confidence": 97.8,
        "validation_status": "VALIDATED",
        "prior_cycle_read": "0 4 8 2 1",
        "calculated_usage": "323 CCF (Aligns with Arctic Polar Vortex)",
        "explanation": "Computer vision verified dial positions. Validates spike from sub-freezing days."
    }
]


# =============================================================================
# 6. Global Suite Session State Bridge Helper
# =============================================================================

def init_suite_session_state(st_session_state) -> None:
    """
    Initializes shared session state variables for the Multi-Concept Suite
    if they do not already exist, ensuring clean isolation and zero interference.
    """
    # Active Concept Tab in the Suite
    if "suite_active_concept" not in st_session_state:
        st_session_state["suite_active_concept"] = "concept_3"
        
    # Concept 4: AccountHealth State
    if "c4_active_plan" not in st_session_state:
        st_session_state["c4_active_plan"] = None
    if "c4_health_score_boost" not in st_session_state:
        st_session_state["c4_health_score_boost"] = 0
    if "c4_budget_slider_val" not in st_session_state:
        st_session_state["c4_budget_slider_val"] = 143.0
        
    # Concept 5: AccountShield State
    if "c5_rollback_applied" not in st_session_state:
        st_session_state["c5_rollback_applied"] = False
    if "c5_selected_scam_chip" not in st_session_state:
        st_session_state["c5_selected_scam_chip"] = PRESET_SCAM_TEST_CHIPS[0]["id"]
    if "c5_custom_scam_input" not in st_session_state:
        st_session_state["c5_custom_scam_input"] = PRESET_SCAM_TEST_CHIPS[0]["text"]
        
    # Concept 6: SmartConnect State
    if "c6_current_stage" not in st_session_state:
        st_session_state["c6_current_stage"] = 3
    if "c6_checklist" not in st_session_state:
        st_session_state["c6_checklist"] = {item["id"]: item["checked"] for item in SAFETY_CHECKLIST_DEFAULTS}
    if "c6_photo_verified" not in st_session_state:
        st_session_state["c6_photo_verified"] = False
    if "c6_reschedule_slot" not in st_session_state:
        st_session_state["c6_reschedule_slot"] = TECHNICIAN_DISPATCH_INFO["reschedule_options"][0]
        
    # Concept 7: HomePulse State
    if "c7_continuous_leak_active" not in st_session_state:
        st_session_state["c7_continuous_leak_active"] = True
    if "c7_odor_triage_answer" not in st_session_state:
        st_session_state["c7_odor_triage_answer"] = None
    if "c7_emergency_dispatched" not in st_session_state:
        st_session_state["c7_emergency_dispatched"] = False
    if "c7_ocr_selected_preset" not in st_session_state:
        st_session_state["c7_ocr_selected_preset"] = METER_OCR_DEMO_PRESETS[0]["id"]
    if "c7_meter_read_submitted" not in st_session_state:
        st_session_state["c7_meter_read_submitted"] = False
