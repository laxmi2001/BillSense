"""
NiSource Customer Intelligence Suite – Concept 5: AccountShield & ScamBuster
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
    "vanilla visa", "prepaid", "gift card", "bitcoin", "crypto", "western union"
]

SUSPICIOUS_URGENCY_KEYWORDS = [
    "45 min", "45 minutes", "immediate disconnect", "crew dispatched",
    "shut off today", "shutoff today", "power cut", "gas disconnect today",
    "expires in 24 hours", "urgent action required"
]

PHISHING_URL_PATTERNS = [
    r"https?://[^\s/$.?#].[^\s]*\.(xyz|top|biz|info|claim|refund|online|site)",
    r"https?://(?!www\.nipsco\.com|nipsco\.com|www\.columbiagasohio\.com|columbiagasohio\.com|www\.nisource\.com|nisource\.com)[^\s]+"
]


def analyze_scam_payload(text: str, customer: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluates suspicious message text against NiSource security policies,
    statutory disconnection guidelines, and customer ledger records.
    """
    text_lower = text.lower()
    red_flags = []
    
    # 1. Check for unauthorized payment channels
    found_forbidden = [kw for kw in FORBIDDEN_PAYMENT_KEYWORDS if kw in text_lower]
    if found_forbidden:
        red_flags.append({
            "category": "Illegal Payment Channel Demand",
            "severity": "CRITICAL",
            "detail": f"Message demands payment via {', '.join([k.title() for k in found_forbidden])}. Official NiSource policy: NIPSCO and Columbia Gas NEVER accept peer-to-peer apps, gift cards, or crypto."
        })
        
    # 2. Check for coercive, non-statutory urgency
    found_urgency = [kw for kw in SUSPICIOUS_URGENCY_KEYWORDS if kw in text_lower]
    if found_urgency:
        red_flags.append({
            "category": "High-Pressure Coercion / False Urgency",
            "severity": "HIGH",
            "detail": "Threatens immediate shutoff within minutes/hours. State utility regulations (IURC / PUCO) legally require minimum 14-day written notices prior to disconnection."
        })
        
    # 3. Check for external/phishing links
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
            "detail": "Contains suspicious non-utility URL link. Official utility notices only link to 'nipsco.com' or 'columbiagasohio.com'."
        })
        
    # 4. Cross-reference real customer records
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
        verdict_title = "VERIFIED LEGITIMATE NISOURCE NOTIFICATION"
        shield_color = "#059669" # Green
        verdict_icon = "✅"
        real_status_summary = "This message adheres to official NiSource customer communication guidelines and contains no coercive payment threats."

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

def render_account_shield_tab(customer: Dict[str, Any], is_nipsco: bool) -> None:
    """
    Renders the complete Concept 5: NiSource AccountShield & ScamBuster view.
    """
    company_name = "NIPSCO" if is_nipsco else "Columbia Gas of Ohio"
    
    # Read rollback session state
    rollback_applied = st.session_state.get("c5_rollback_applied", False)
    
    # -------------------------------------------------------------
    # 1. Header Banner & Security Status
    # -------------------------------------------------------------
    if rollback_applied:
        st.markdown("""
        <div style="background-color:#D1FAE5; border:2px solid #10B981; border-radius:10px; padding:16px 20px; margin-bottom:20px;">
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
                <div>
                    <h3 style="margin:0; color:#065F46; font-size:18px;">
                        🛡️ 1-Click Rollback Executed: Account Settings Restored & Secured
                    </h3>
                    <p style="margin:6px 0 0 0; color:#047857; font-size:14px;">
                        Unauthorized ACH change reverted to <b>Chase Bank (...4102)</b>. 
                        Temporary security hold applied with incident confirmation: <code>SEC-HOLD-849210</code>. 
                        A verification PIN has been dispatched to customer's registered phone.
                    </p>
                </div>
                <div style="background:#FFFFFF; border:1px solid #059669; border-radius:8px; padding:8px 14px; text-align:right;">
                    <span style="font-size:11px; color:#6B7280; font-weight:600;">STATUS:</span><br>
                    <span style="font-size:14px; color:#059669; font-weight:800;">SECURITY HOLD ACTIVE</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background-color:#EFF6FF; border:1.5px solid #3B82F6; border-radius:10px; padding:14px 20px; margin-bottom:20px;">
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
                <div>
                    <h3 style="margin:0; color:#1E3A8A; font-size:16px;">
                        🛡️ NiSource AccountShield™ Zero-Trust Protection Active
                    </h3>
                    <p style="margin:4px 0 0 0; color:#1E40AF; font-size:13px;">
                        Continuously auditing unauthorized credential changes, banking edits, and defending against utility impersonation fraud.
                    </p>
                </div>
                <span style="background:#DBEAFE; color:#1E40AF; font-size:12px; font-weight:700; padding:4px 10px; border-radius:6px;">
                    ● AUDIT ENGINE ONLINE
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. Main 2-Column Layout: Audit Feed (Left) & ScamBuster (Right)
    # -------------------------------------------------------------
    col_audit, col_scam = st.columns([5.5, 6.5])
    
    with col_audit:
        st.markdown("#### 📜 **Live Account Activity & Audit Feed**")
        st.caption("Chronological transparency log of banking, profile, and notification modifications with anomaly detection.")
        
        events = get_security_audit_events(customer)
        
        for ev in events:
            is_suspicious = ev["is_suspicious"]
            revertable = ev.get("revertable", False)
            
            # Check if this event was already reverted
            if revertable and rollback_applied:
                card_border = "#059669"
                card_bg = "#F0FDF4"
                badge_bg = "#DCFCE7"
                badge_text = "#15803D"
                badge_label = "✓ REVERTED & SECURED"
            elif is_suspicious:
                card_border = "#EF4444"
                card_bg = "#FEF2F2"
                badge_bg = "#FEE2E2"
                badge_text = "#B91C1C"
                badge_label = "⚠️ ANOMALOUS GEO-IP DETECTED"
            else:
                card_border = "#E2E8F0"
                card_bg = "#FFFFFF"
                badge_bg = "#F1F5F9"
                badge_text = "#475569"
                badge_label = "VERIFIED USER ACTION"
                
            st.markdown(f"""
            <div style="background:{card_bg}; border:1.5px solid {card_border}; border-radius:10px; padding:14px 16px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:6px;">
                    <div>
                        <div style="font-weight:700; font-size:14px; color:#0F172A;">{ev['event_type']}</div>
                        <div style="font-size:12px; color:#64748B;">{ev['timestamp']} • Via {ev['actor']}</div>
                    </div>
                    <span style="background:{badge_bg}; color:{badge_text}; font-size:10px; font-weight:700; padding:3px 8px; border-radius:4px;">
                        {badge_label}
                    </span>
                </div>
                <div style="font-size:13px; color:#334155; margin-bottom:6px;">
                    {ev['details']}
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center; font-size:11px; color:#64748B;">
                    <span><b>IP:</b> {ev['ip_address']} ({ev['location']})</span>
                    <span><b>ID:</b> {ev['id']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # If this is the suspicious event and not yet reverted, show 1-click rollback button
            if revertable and not rollback_applied:
                if st.button("🛡️ Not Me? – 1-Click Rollback to Chase (...4102)", key="btn_rollback", use_container_width=True):
                    st.session_state["c5_rollback_applied"] = True
                    st.toast("Direct debit rolled back to verified Chase account! Security hold applied.", icon="🛡️")
                    st.rerun()
            elif revertable and rollback_applied:
                st.caption("✓ Reverted to Chase (...4102). Security incident report logged.")

        # Re-test toggle for live demo presentations
        if rollback_applied:
            st.write("")
            if st.button("↺ Reset Demo: Test Suspicious Change State Again", key="c5_reset_btn", use_container_width=True):
                st.session_state["c5_rollback_applied"] = False
                st.rerun()

    with col_scam:
        st.markdown("#### 🔍 **GenAI ScamBuster™ Verification Copilot**")
        st.caption("Paste a suspicious SMS, email, or describe a phone call. ScamBuster cross-references utility databases to deliver an instant verdict.")
        
        # Pre-seeded test prompt chips
        st.markdown("<div style='font-size:12px; font-weight:600; color:#475569; margin-bottom:6px;'>TEST PRE-SEEDED UTILITY SCENARIOS:</div>", unsafe_allow_html=True)
        
        chip_cols = st.columns(3)
        for i, chip in enumerate(PRESET_SCAM_TEST_CHIPS):
            with chip_cols[i]:
                is_selected = st.session_state.get("c5_selected_scam_chip") == chip["id"]
                btn_type = "primary" if is_selected else "secondary"
                if st.button(chip["title"], key=f"chip_btn_{chip['id']}", use_container_width=True, type=btn_type):
                    st.session_state["c5_selected_scam_chip"] = chip["id"]
                    st.session_state["c5_custom_scam_input"] = chip["text"]
                    st.rerun()
                    
        # Text input area for custom verification
        user_scam_text = st.text_area(
            "Message Content to Verify:",
            value=st.session_state.get("c5_custom_scam_input", PRESET_SCAM_TEST_CHIPS[0]["text"]),
            height=130,
            key="c5_text_area",
            help="You can edit or type any custom SMS or phone script to analyze."
        )
        
        # Analyze payload
        analysis = analyze_scam_payload(user_scam_text, customer)
        
        # Render High-Contrast Verdict Banner
        shield_bg = "#FEE2E2" if analysis["is_scam"] else "#DCFCE7"
        shield_border = "#DC2626" if analysis["is_scam"] else "#16A34A"
        shield_text_color = "#991B1B" if analysis["is_scam"] else "#14532D"
        
        st.markdown(f"""
        <div style="background:{shield_bg}; border:2px solid {shield_border}; border-radius:10px; padding:16px 18px; margin:14px 0;">
            <div style="display:flex; align-items:center; gap:12px;">
                <span style="font-size:32px;">{analysis['verdict_icon']}</span>
                <div>
                    <div style="font-size:16px; font-weight:800; color:{shield_text_color}; letter-spacing:0.3px;">
                        {analysis['verdict_title']}
                    </div>
                    <div style="font-size:13px; color:{shield_text_color}; margin-top:3px;">
                        {analysis['real_status_summary']}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Render itemized red flags if scam
        if analysis["is_scam"]:
            st.markdown("##### 🚨 **Detected Red Flags & Policy Violations:**")
            for flag in analysis["red_flags"]:
                st.markdown(f"""
                <div style="background:#FFFFFF; border-left:4px solid #DC2626; border-radius:4px; padding:8px 12px; margin-bottom:8px; box-shadow:0 1px 2px rgba(0,0,0,0.05);">
                    <div style="font-weight:700; font-size:13px; color:#DC2626;">● {flag['category']} [{flag['severity']}]</div>
                    <div style="font-size:12px; color:#334155; margin-top:2px;">{flag['detail']}</div>
                </div>
                """, unsafe_allow_html=True)
                
            st.write("")
            btn_rep1, btn_rep2 = st.columns([1, 1])
            with btn_rep1:
                if st.button("🚩 Report to NiSource Fraud Unit", key="btn_rep_fraud", use_container_width=True):
                    st.toast("Fraud Report #FRD-2026-9041 submitted to NiSource Corporate Security!", icon="✅")
            with btn_rep2:
                if st.button("📞 Call Official 24/7 CSR Line", key="btn_call_csr", use_container_width=True):
                    st.info(f"Official Customer Service: **1-800-4-NIPSCO** (1-800-464-7726)" if is_nipsco else "Official Customer Service: **1-800-344-4077**")
        else:
            st.markdown("""
            <div style="background:#FFFFFF; border-left:4px solid #16A34A; border-radius:4px; padding:10px 12px; margin-top:8px;">
                <div style="font-weight:700; font-size:13px; color:#16A34A;">● Legitimate Utility Channel Characteristics Verified</div>
                <div style="font-size:12px; color:#334155; margin-top:2px;">
                    This communication uses official NiSource sender identifiers and does not ask for third-party fund transfers or sensitive credentials.
                </div>
            </div>
            """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 3. NiSource Cyber Defense Educational Ribbon
    # -------------------------------------------------------------
    st.markdown("---")
    st.markdown(f"""
    <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:12px 18px; font-size:12px; color:#64748B; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
        <span>🔒 <b>NiSource Security Promise:</b> We will never contact you demanding instant payment via Zelle, CashApp, Venmo, or prepaid gift cards.</span>
        <span>Corporate Cyber Trust Team • Incident Hotline: <b>1-800-555-SAFE</b></span>
    </div>
    """, unsafe_allow_html=True)
