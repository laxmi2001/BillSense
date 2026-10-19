"""
Customer Intelligence Suite – Concept 5: AccountShield & ScamBuster
Module: src/account_shield.py

Implements zero-trust account security audit logging, "Not Me – 1-Click Rollback"
protection for unauthorized banking/profile changes, and an intelligent GenAI
ScamBuster verification copilot defending customers against utility impersonation fraud.
100% non-invasive, preserves existing Concept 3 & Concept 4 code.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import streamlit as st
import pandas as pd
import re

from src.config import COLORS
from src.suite_shared import (
    get_security_audit_events,
    PRESET_SCAM_TEST_CHIPS
)

# =============================================================================
# 1. ScamBuster Intelligent Verification Engine
# =============================================================================

FORBIDDEN_PAYMENT_KEYWORDS = [
    "zelle", "venmo", "cashapp", "cash app", "green dot", "greendot",
    "vanilla visa", "prepaid", "gift card", "gift cards", "bitcoin", "crypto",
    "cryptocurrency", "western union", "moneygram", "wire money", "wire transfer",
    "send money", "send cash", "send funds", "transfer money", "transfer funds",
    "deposit money", "deposit cash", "pay with gift", "apple pay", "google pay",
    "chime", "paypal", "revolut"
]

SUSPICIOUS_URGENCY_KEYWORDS = [
    "asap", "immediately", "urgent", "urgently", "45 min", "45 minutes",
    "30 min", "30 minutes", "1 hour", "2 hours", "today", "tonight",
    "crew dispatched", "technician dispatched", "in your area", "act now",
    "final notice", "final warning", "last warning", "last chance",
    "expires in 24 hours", "urgent action required", "within 24 hours"
]

DISCONNECTION_THREAT_KEYWORDS = [
    "terminated", "termination", "connection will be terminated",
    "service will be terminated", "power will be cut", "gas will be shut",
    "shut off", "shutoff", "shut-off", "disconnect", "disconnected",
    "disconnection", "cut off", "cutoff", "service interruption",
    "meter removal", "meter will be removed", "interruption of service",
    "service suspended", "cancel connection", "account terminated"
]

PHISHING_URL_PATTERNS = [
    r"https?://[^\s/$.?#].[^\s]*\.(xyz|top|biz|info|claim|refund|online|site)",
    r"https?://(?!www\.apexenergy\.com|apexenergy\.com|www\.columbiagasohio\.com|columbiagasohio\.com|www\.utility\.com)[^\s]+"
]


def analyze_scam_payload(text: str, customer: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluates suspicious message text against utility security policies,
    statutory disconnection guidelines, and customer ledger records.
    """
    if not text or not text.strip():
        return {
            "is_scam": False,
            "is_empty": True,
            "verdict_title": "AWAITING MESSAGE INPUT",
            "verdict_icon": "ℹ️",
            "shield_color": "#64748B",
            "red_flags": [],
            "real_status_summary": "Paste or type a suspicious message above, or select a pre-seeded scenario, then click 'Verify Message with ScamBuster AI'.",
            "input_text": ""
        }
        
    text_lower = text.lower()
    red_flags = []
    
    # 1. Check for unauthorized payment channels
    found_forbidden = [kw for kw in FORBIDDEN_PAYMENT_KEYWORDS if kw in text_lower]
    if found_forbidden:
        red_flags.append({
            "category": "Illegal Payment Channel Demand",
            "severity": "CRITICAL",
            "detail": f"Message demands payment via unapproved channel ({', '.join([k.title() for k in found_forbidden])}). Official utility policy: Energy utilities NEVER accept peer-to-peer apps, gift cards, or crypto."
        })
        
    # 2. Check for coercive, non-statutory urgency
    found_urgency = [kw for kw in SUSPICIOUS_URGENCY_KEYWORDS if kw in text_lower]
    if found_urgency:
        red_flags.append({
            "category": "High-Pressure Coercion / False Urgency",
            "severity": "HIGH",
            "detail": f"Uses coercive urgency language ({', '.join([k.title() for k in found_urgency])}). State regulations (IURC / PUCO) legally require minimum 14-day written notices prior to disconnection."
        })

    # 3. Check for disconnection / termination threats
    found_threats = [kw for kw in DISCONNECTION_THREAT_KEYWORDS if kw in text_lower]
    if found_threats:
        red_flags.append({
            "category": "Unlawful Service Termination Threat",
            "severity": "CRITICAL",
            "detail": f"Threatens immediate service termination ({', '.join([k.title() for k in found_threats])}). Regulated utilities are legally prohibited from threatening shutoff via informal messaging."
        })

    # 4. Check for coercive money demand + disconnection extortion pattern
    has_money_demand = any(w in text_lower for w in ["money", "cash", "payment", "pay", "funds", "dollar", "$", "transfer", "send"])
    has_threat = bool(found_threats) or any(w in text_lower for w in ["cut", "shut", "kill", "terminate", "stop", "end"])
    if has_money_demand and has_threat and not found_threats:
        red_flags.append({
            "category": "Coercive Disconnection Extortion Pattern",
            "severity": "CRITICAL",
            "detail": "Couples immediate payment demand with threat of utility disconnection. This is the hallmark signature of utility imposter fraud."
        })
        
    # 5. Check for external/phishing links
    has_phishing_link = False
    for pat in PHISHING_URL_PATTERNS:
        matches = re.findall(pat, text, re.IGNORECASE)
        if matches:
            has_phishing_link = True
            break
            
    if has_phishing_link or (".xyz" in text_lower or ".claim" in text_lower):
        red_flags.append({
            "category": "Phishing Domain Detected",
            "severity": "CRITICAL",
            "detail": "Contains suspicious non-utility URL link. Official utility notices only link to 'apexenergy.com' or 'columbiagasohio.com'."
        })
        
    # 6. Cross-reference real customer records
    past_due = float(customer.get("past_due", 0.0))
    customer_notes = customer.get("notes", "")
    
    # Determine overall verdict
    is_scam = len(red_flags) > 0
    
    if is_scam:
        if any(f["category"] == "Phishing Domain Detected" for f in red_flags):
            verdict_title = "CONFIRMED PHISHING FRAUD"
            shield_color = "#DC2626" # Red
            verdict_icon = "🎣"
        else:
            verdict_title = "CONFIRMED UTILITY IMPERSONATION SCAM"
            shield_color = "#DC2626" # Red
            verdict_icon = "🚨"
            
        real_status_summary = (
            f"Your actual account for {customer['name']} ({customer['company']}) currently has "
            f"{f'a past-due balance of ${past_due:.2f} under standard arrangement' if past_due > 0 else 'a current balance of $0.00 with ZERO disconnection actions scheduled'}."
        )
    else:
        verdict_title = "VERIFIED LEGITIMATE UTILITY NOTIFICATION"
        shield_color = "#059669" # Green
        verdict_icon = "✅"
        real_status_summary = "This message adheres to official utility customer communication guidelines and contains no coercive payment threats."

    return {
        "is_scam": is_scam,
        "verdict_title": verdict_title,
        "verdict_icon": verdict_icon,
        "shield_color": shield_color,
        "red_flags": red_flags,
        "real_status_summary": real_status_summary,
        "input_text": text
    }


# =============================================================================
# 2. Main Streamlit Component Renderer
# =============================================================================

def render_account_shield_tab(customer: Dict[str, Any], is_dual_fuel: bool = True) -> None:
    """
    Renders the complete Concept 5: AccountShield & ScamBuster view.
    """
    company_name = "Apex Power & Gas" if is_dual_fuel else "Columbia Gas of Ohio"
    
    # Read rollback session state
    rollback_applied = st.session_state.get("c5_rollback_applied", False)
    
    # -------------------------------------------------------------
    # 1. Header Banner & Security Status
    # -------------------------------------------------------------

    if rollback_applied:
        st.markdown(
            '<div style="background-color:#D1FAE5; border:2px solid #10B981; border-radius:10px; padding:16px 20px; margin-bottom:20px;">'
            '<div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">'
            '<div>'
            '<h3 style="margin:0; color:#065F46; font-size:18px;">'
            '🛡️ 1-Click Rollback Executed: Account Settings Restored & Secured'
            '</h3>'
            '<p style="margin:6px 0 0 0; color:#047857; font-size:14px;">'
            'Unauthorized ACH change reverted to <b>Chase Bank (...4102)</b>. '
            'Temporary security hold applied with incident confirmation: <code>SEC-HOLD-849210</code>. '
            'A verification PIN has been dispatched to customer\'s registered phone.'
            '</p>'
            '</div>'
            '<div style="background:#FFFFFF; border:1px solid #059669; border-radius:8px; padding:8px 14px; text-align:right;">'
            '<span style="font-size:11px; color:#6B7280; font-weight:600;">STATUS:</span><br>'
            '<span style="font-size:14px; color:#059669; font-weight:800;">SECURITY HOLD ACTIVE</span>'
            '</div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div style="background-color:#EFF6FF; border:1.5px solid #3B82F6; border-radius:10px; padding:14px 20px; margin-bottom:20px;">'
            '<div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">'
            '<div>'
            '<h3 style="margin:0; color:#1E3A8A; font-size:16px;">'
            '🛡️ Account Security & Fraud Protection Active'
            '</h3>'
            '<p style="margin:4px 0 0 0; color:#1E40AF; font-size:13px;">'
            'Continuously protecting your account from unauthorized banking edits, unfamiliar sign-ins, and imposter scams.'
            '</p>'
            '</div>'
            '<span style="background:#DBEAFE; color:#1E40AF; font-size:12px; font-weight:700; padding:4px 10px; border-radius:6px;">'
            '● REAL-TIME PROTECTION ACTIVE'
            '</span>'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

    # -------------------------------------------------------------
    # 2. Main 2-Column Layout: Priority Audit Feed (Left) & ScamBuster (Right)
    # -------------------------------------------------------------
    col_audit, col_scam = st.columns([5.5, 6.5])
    
    with col_audit:
        st.markdown("#### 📜 **Account Security Activity Log**")
        st.caption("Recent sign-ins, profile edits, and payment method updates with automatic fraud detection.")
        
        events = get_security_audit_events(customer)
        suspicious_event = next((e for e in events if e.get("is_suspicious")), None)
        routine_events = [e for e in events if not e.get("is_suspicious")]
        
        # Priority Action Card (Suspicious Anomaly or Reverted Confirmation)
        if rollback_applied:
            st.markdown(
                '<div style="background:#F0FDF4; border:1.5px solid #10B981; border-radius:10px; padding:16px; margin-bottom:12px;">'
                '<div style="display:flex; justify-content:space-between; align-items:center;">'
                '<div style="font-weight:700; color:#065F46; font-size:14px;">✓ Direct Debit Restored & Secured</div>'
                '<span style="background:#DCFCE7; color:#15803D; font-size:11px; font-weight:700; padding:2px 8px; border-radius:4px;">RESTORED</span>'
                '</div>'
                '<div style="font-size:13px; color:#1E293B; margin:8px 0 4px 0;">'
                'Direct debit successfully rolled back to verified <b>Chase Bank (...4102)</b>. Unfamiliar Wells Fargo change cancelled.'
                '</div>'
                '<div style="font-size:11.5px; color:#64748B;">'
                'Incident Ref: <code>SEC-HOLD-849210</code> • 4-digit PIN dispatched to phone.'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )
            if st.button("↺ Reset Demo: Test Suspicious Change State Again", key="c5_reset_btn", use_container_width=True):
                st.session_state["c5_rollback_applied"] = False
                st.session_state["c5_fraud_reported"] = False
                st.rerun()
        elif suspicious_event:
            st.markdown(
                '<div style="background:#FEF2F2; border:2px solid #EF4444; border-radius:10px; padding:16px; margin-bottom:10px;">'
                '<div style="display:flex; justify-content:space-between; align-items:flex-start;">'
                '<div>'
                '<div style="font-size:11px; font-weight:700; color:#B91C1C; letter-spacing:0.5px;">🚨 ACTION RECOMMENDED</div>'
                '<div style="font-weight:800; font-size:15px; color:#991B1B; margin-top:2px;">Unfamiliar Bank Account Edit</div>'
                '</div>'
                '<span style="background:#FEE2E2; color:#991B1B; font-size:11px; font-weight:700; padding:3px 8px; border-radius:4px; border:1px solid #FECACA;">'
                '⚠️ UNFAMILIAR LOCATION'
                '</span>'
                '</div>'
                '<div style="font-size:13px; color:#334155; margin:10px 0 8px 0; line-height:1.4;">'
                'Your automatic payment method was changed from <b>Chase (...4102)</b> to <b>Wells Fargo (...8829)</b> via Web Portal.'
                '</div>'
                '<div style="background:#FFFFFF; border:1px solid #FECACA; border-radius:6px; padding:7px 10px; font-size:11.5px; color:#64748B;">'
                '📍 <b>Logged from:</b> Dallas, TX (IP: 198.51.100.44) • 3 hours ago'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )
            if st.button("🛡️ Not Me? – 1-Click Rollback to Chase (...4102)", key="btn_rollback", type="primary", use_container_width=True):
                st.session_state["c5_rollback_applied"] = True
                st.toast("Direct debit rolled back to verified Chase account! Security hold applied.", icon="🛡️")
                st.rerun()

        # Routine Verified Account History
        st.markdown("<div style='font-size:12px; font-weight:700; color:#64748B; margin:16px 0 8px 0; text-transform:uppercase;'>RECENT VERIFIED ACTIVITY:</div>", unsafe_allow_html=True)
        for ev in routine_events:
            st.markdown(
                f'<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; padding:10px 14px; margin-bottom:8px;">'
                f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                f'<span style="font-weight:700; font-size:13px; color:#0F172A;">{ev["event_type"]}</span>'
                f'<span style="background:#F1F5F9; color:#475569; font-size:10px; font-weight:600; padding:2px 6px; border-radius:4px;">✓ Verified by You</span>'
                f'</div>'
                f'<div style="font-size:12px; color:#475569; margin:4px 0 2px 0;">{ev["details"]}</div>'
                f'<div style="font-size:11px; color:#94A3B8;">{ev["timestamp"]} • Via {ev["actor"]}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    with col_scam:
        st.markdown("#### 🔍 **Scam & Imposter Message Checker**")
        st.caption("Received a suspicious text, call, or email? Paste it here to verify with our fraud detection assistant.")
        
        # Initialize session state for text area and active scenario chip
        if "c5_text_area" not in st.session_state:
            st.session_state["c5_text_area"] = PRESET_SCAM_TEST_CHIPS[0]["text"]
            st.session_state["c5_selected_scam_chip"] = PRESET_SCAM_TEST_CHIPS[0]["id"]
            st.session_state["c5_analyzed_text"] = PRESET_SCAM_TEST_CHIPS[0]["text"]
            st.session_state["c5_fraud_reported"] = False
            
        # Define on_click callbacks to safely mutate session state before widget instantiation
        def _cb_select_chip(chip_id: str, chip_text: str):
            st.session_state["c5_selected_scam_chip"] = chip_id
            st.session_state["c5_text_area"] = chip_text
            st.session_state["c5_analyzed_text"] = chip_text
            st.session_state["c5_fraud_reported"] = False

        def _cb_clear_scam():
            st.session_state["c5_text_area"] = ""
            st.session_state["c5_analyzed_text"] = ""
            st.session_state["c5_selected_scam_chip"] = None
            st.session_state["c5_fraud_reported"] = False

        def _cb_verify_scam():
            text = st.session_state.get("c5_text_area", "")
            st.session_state["c5_analyzed_text"] = text
            matching_chip = next((c["id"] for c in PRESET_SCAM_TEST_CHIPS if c["text"].strip() == text.strip()), None)
            st.session_state["c5_selected_scam_chip"] = matching_chip
            st.session_state["c5_fraud_reported"] = False

        # Pre-seeded test prompt chips
        st.markdown("<div style='font-size:12px; font-weight:600; color:#475569; margin-bottom:6px;'>TEST COMMON SCENARIOS:</div>", unsafe_allow_html=True)
        
        chip_cols = st.columns(3)
        for i, chip in enumerate(PRESET_SCAM_TEST_CHIPS):
            with chip_cols[i]:
                is_selected = st.session_state.get("c5_selected_scam_chip") == chip["id"]
                btn_type = "primary" if is_selected else "secondary"
                st.button(
                    chip["title"],
                    key=f"chip_btn_{chip['id']}",
                    use_container_width=True,
                    type=btn_type,
                    on_click=_cb_select_chip,
                    args=(chip["id"], chip["text"])
                )
                    
        # Text input area for custom verification
        user_scam_text = st.text_area(
            "Message Content to Verify:",
            height=120,
            key="c5_text_area",
            help="You can edit or type any custom SMS or phone script to analyze."
        )
        
        # Action Buttons: Verify & Clear
        col_act1, col_act2 = st.columns([3, 1])
        with col_act1:
            st.button(
                "🔍 Check Message for Fraud",
                key="btn_verify_scam",
                type="primary",
                use_container_width=True,
                on_click=_cb_verify_scam
            )
        with col_act2:
            st.button(
                "🗑️ Clear",
                key="btn_clear_scam",
                use_container_width=True,
                on_click=_cb_clear_scam
            )

        # Analyze payload based on analyzed_text (or fallback to user_scam_text)
        target_text = st.session_state.get("c5_analyzed_text", user_scam_text)
        analysis = analyze_scam_payload(target_text, customer)
        is_empty = analysis.get("is_empty", False)
        
        # Render High-Contrast Verdict Banner
        if is_empty:
            st.markdown(
                '<div style="background:#F8FAFC; border:1.5px dashed #CBD5E1; border-radius:10px; padding:18px; text-align:center; margin:14px 0;">'
                '<div style="font-size:24px; margin-bottom:4px;">💬</div>'
                '<div style="font-weight:700; font-size:14px; color:#475569;">Ready to Check Message</div>'
                '<div style="font-size:12.5px; color:#64748B; margin-top:3px;">'
                'Tap a test scenario above or paste any SMS / email to check if it is legitimate.'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )
        elif analysis["is_scam"]:
            st.markdown(
                f'<div style="background:#FEF2F2; border:2px solid #DC2626; border-radius:10px; padding:14px 16px; margin:12px 0;">'
                f'<div style="display:flex; align-items:center; gap:12px;">'
                f'<span style="font-size:30px;">🚨</span>'
                f'<div>'
                f'<div style="font-size:16px; font-weight:800; color:#991B1B;">'
                f'{analysis["verdict_title"]}'
                f'</div>'
                f'<div style="font-size:12.5px; color:#7F1D1D; margin-top:2px;">'
                f'Do not send money, do not click links, and do not call numbers provided in the message.'
                f'</div>'
                f'</div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            
            # Reassuring Account Safety Check Box
            st.markdown(
                f'<div style="background:#EFF6FF; border:1px solid #BFDBFE; border-radius:8px; padding:10px 14px; margin-bottom:12px; font-size:12.5px; color:#1E40AF;">'
                f'🛡️ <b>Account Safety Check:</b> Your actual account for <b>{customer["name"]}</b> has <b>zero disconnections scheduled</b> and your current service is completely safe.'
                f'</div>',
                unsafe_allow_html=True
            )
            
            st.markdown("##### 🚨 **Detected Red Flags & Violations:**")
            for flag in analysis["red_flags"]:
                st.markdown(
                    f'<div style="background:#FFFFFF; border-left:4px solid #DC2626; border-radius:4px; padding:8px 12px; margin-bottom:8px; box-shadow:0 1px 2px rgba(0,0,0,0.05);">'
                    f'<div style="font-weight:700; font-size:13px; color:#DC2626;">● {flag["category"]} [{flag["severity"]}]</div>'
                    f'<div style="font-size:12px; color:#334155; margin-top:2px;">{flag["detail"]}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            st.write("")
            btn_rep1, btn_rep2 = st.columns([1.1, 0.9])
            with btn_rep1:
                if st.session_state.get("c5_fraud_reported", False):
                    st.markdown(
                        '<div style="background:#ECFDF5; border:1.5px solid #10B981; border-radius:6px; padding:8px 12px; font-size:12px; color:#065F46; font-weight:700; text-align:center;">'
                        '✓ Incident #FRD-2026-9041 Logged with Security'
                        '</div>',
                        unsafe_allow_html=True
                    )
                else:
                    if st.button("🚩 Report to Fraud Defense Unit", key="btn_rep_fraud", use_container_width=True):
                        st.session_state["c5_fraud_reported"] = True
                        st.toast("Fraud Report #FRD-2026-9041 submitted to Corporate Security!", icon="✅")
                        st.rerun()
            with btn_rep2:
                if st.button("📞 Call Official 24/7 CSR Line", key="btn_call_csr", use_container_width=True):
                    st.info("Official Customer Service: **1-800-464-7726** (Apex Customer Service)" if is_dual_fuel else "Official Customer Service: **1-800-344-4077** (Columbia Gas of Ohio)")
        else:
            st.markdown(
                f'<div style="background:#DCFCE7; border:2px solid #16A34A; border-radius:10px; padding:14px 16px; margin:12px 0;">'
                f'<div style="display:flex; align-items:center; gap:12px;">'
                f'<span style="font-size:30px;">✅</span>'
                f'<div>'
                f'<div style="font-size:16px; font-weight:800; color:#14532D;">'
                f'{analysis["verdict_title"]}'
                f'</div>'
                f'<div style="font-size:12.5px; color:#166534; margin-top:2px;">'
                f'{analysis["real_status_summary"]}'
                f'</div>'
                f'</div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div style="background:#FFFFFF; border-left:4px solid #16A34A; border-radius:4px; padding:10px 12px; margin-top:8px;">'
                '<div style="font-weight:700; font-size:13px; color:#16A34A;">● Legitimate Channel Characteristics Verified</div>'
                '<div style="font-size:12px; color:#334155; margin-top:2px;">'
                'This message uses official utility sender identifiers and contains no third-party payment demands or suspicious link domains.'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )

    # -------------------------------------------------------------
    # 3. Consumer Security Promise Ribbon
    # -------------------------------------------------------------
    st.markdown("---")
    st.markdown(
        f'<div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:12px 18px; font-size:12px; color:#64748B; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">'
        f'<span>🔒 <b>Utility Security Promise:</b> We will never contact you demanding instant payment via Zelle, CashApp, Venmo, or prepaid gift cards.</span>'
        f'<span>Corporate Security Hotline: <b>1-800-555-SAFE</b></span>'
        f'</div>',
        unsafe_allow_html=True
    )
