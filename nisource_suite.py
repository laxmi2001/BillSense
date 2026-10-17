"""
NiSource 360 Customer Intelligence & Safety Platform (Executive Suite)
NiSource & TCS AI Ideathon Functional Prototype
Operating Companies: NIPSCO (Northern Indiana) & Columbia Gas (Ohio)

Unified platform executive runner presenting Concepts 3, 4, 5, 6, and 7.
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from src.config import COLORS, OPERATING_TERRITORIES
from src.data_generator import get_customer_roster
from src.suite_shared import init_suite_session_state, CONCEPTS_METADATA
from src.account_health import render_account_health_tab
from src.account_shield import render_account_shield_tab
from src.moving_concierge import render_moving_concierge_tab
from src.home_pulse import render_home_pulse_tab

st.set_page_config(
    page_title="NiSource 360 Customer Intelligence Suite | TCS AI Ideathon",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize shared session state
init_suite_session_state(st.session_state)

# Strict Light Theme & WCAG Styling
st.markdown("""
<style>
    :root, [data-theme="dark"], [data-theme="light"], .stApp {
        --text-color: #1F2937 !important;
        --background-color: #F4F6F9 !important;
        --secondary-background-color: #FFFFFF !important;
    }
    html, body, .stApp, [data-testid="stAppViewContainer"], section.main {
        background-color: #F4F6F9 !important;
        color: #1F2937 !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
    }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px !important;
    }
    #MainMenu, header[data-testid="stHeader"], [data-testid="stToolbar"] {
        visibility: hidden !important;
        display: none !important;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# 1. Official Emergency Ribbon
# -------------------------------------------------------------
st.markdown("""
<div style="background-color:#002D54; color:#FFFFFF; padding:8px 22px; font-size:13px; font-weight:600; display:flex; justify-content:space-between; align-items:center; border-radius:6px; margin-bottom:12px;">
    <span>⚡ <b>NiSource Customer Intelligence & Safety Suite</b> • Serving NIPSCO (Indiana) & Columbia Gas (Ohio)</span>
    <span>🚨 <b>24/7 Gas Emergency:</b> 1-800-634-3524 (IN) | 1-800-344-4077 (OH) &nbsp;|&nbsp; <b>Call 811</b> Before You Dig</span>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# 2. Main Executive Header & Customer Switcher
# -------------------------------------------------------------
roster = get_customer_roster()
customer_labels = [f"{c['name']} ({c['company']} - {c['city']}) {'⚠️ Overdue' if c['past_due'] > 0 else '✓ Current'}" for c in roster]

nav_c1, nav_c2 = st.columns([7, 5])
with nav_c1:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:12px;">
        <svg width="36" height="36" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="20" cy="20" r="18" fill="#004B87"/>
            <path d="M20 7 C21.5 13 27 18 27 24 C27 27.9 23.9 31 20 31 C16.1 31 13 27.9 13 24 C13 18 18.5 13 20 7 Z" fill="#FFFFFF"/>
            <path d="M20 15 C21 19 24 21.5 24 24.5 C24 26.7 22.2 28.5 20 28.5 C17.8 28.5 16 26.7 16 24.5 C16 21.5 19 19 20 15 Z" fill="#00A3E0"/>
        </svg>
        <div>
            <h2 style="margin:0; color:#002D54; font-size:22px; line-height:1.1;">NiSource 360 Customer Intelligence Platform</h2>
            <div style="font-size:13px; color:#64748B;">TCS AI Ideathon Unified Prototype • Concepts 3, 4, 5, 6 & 7 Integrated</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with nav_c2:
    selected_idx = st.selectbox(
        "Active Customer Persona (Synchronized Cross-Platform):",
        range(len(roster)),
        format_func=lambda i: customer_labels[i],
        index=0,
        help="Switch customer to see all 5 concepts dynamically adapt in real-time."
    )

customer = roster[selected_idx]
is_nipsco = customer["company"] == "NIPSCO"

# Customer Metadata Chip Bar
st.markdown(f"""
<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; padding:10px 16px; margin:10px 0 16px 0; display:flex; flex-wrap:wrap; gap:22px; font-size:13px;">
    <div><b>Customer:</b> <span style="color:#004B87;">{customer['name']}</span></div>
    <div><b>Operating Territory:</b> <span>{'Northern Indiana (NIPSCO)' if is_nipsco else 'Central Ohio (Columbia Gas)'}</span></div>
    <div><b>Service Address:</b> <span>{customer['city']} {customer['zip']}</span></div>
    <div><b>Past-Due Balance:</b> <span style="color:{'#DC2626' if customer['past_due'] > 0 else '#059669'}; font-weight:700;">${customer['past_due']:.2f}</span></div>
    <div><b>Household Income:</b> <span>${customer['annual_income']:,}/yr (Size: {customer['household_size']})</span></div>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# 3. Master Suite Concept Navigation Tabs
# -------------------------------------------------------------
s_tab1, s_tab2, s_tab3, s_tab4, s_tab5, s_tab6 = st.tabs([
    "⚡ Concept 3: BillSense™ (Proactive Shock)",
    "💳 Concept 4: AccountHealth Guardian™",
    "🛡️ Concept 5: AccountShield & ScamBuster™",
    "🚚 Concept 6: SmartConnect Moving Concierge™",
    "🔍 Concept 7: HomePulse Safety Hub™",
    "🏢 Executive Platform 360 & ROI Matrix"
])

# =============================================================
# SUITE TAB 1: Concept 3 BillSense
# =============================================================
with s_tab1:
    st.markdown("### ⚡ **Concept 3: NiSource BillSense™ – Proactive Bill Shock & Energy Assistance**")
    st.info("💡 **Concept 3 is running live in the main application portal.** You can view its full 5 interactive tabs (AMI dual-axis telemetry, decomposition waterfall, conversational copilot, statutory assistance screener) right inside `app.py`.")
    st.markdown(f"""
    <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:18px; margin-top:10px;">
        <h4 style="margin:0 0 8px 0; color:#004B87;">BillSense™ Core Highlights for {customer['name']}:</h4>
        <ul>
            <li><b>Mid-Cycle Bill Shock Forecaster:</b> Detects polar vortex weather surge on Day 16 before cycle closes.</li>
            <li><b>Independent Commodity Variance:</b> Gas vs. Electric independent attribution.</li>
            <li><b>Statutory Assistance Screening:</b> Evaluated for Indiana EAP, NIPSCO Hardship, Ohio PIPP Plus, and WarmChoice.</li>
            <li><b>Multi-Channel Notification Previews:</b> Instant SMS, Email, and Push notification dispatches.</li>
        </ul>
        <p style="margin-top:12px; font-size:13px; color:#64748B;">
            <i>Run <code>streamlit run app.py</code> to test all 5 detailed sub-tabs of BillSense.</i>
        </p>
    </div>
    """, unsafe_allow_html=True)

# =============================================================
# SUITE TAB 2: Concept 4 AccountHealth Guardian
# =============================================================
with s_tab2:
    render_account_health_tab(customer, is_nipsco)

# =============================================================
# SUITE TAB 3: Concept 5 AccountShield & ScamBuster
# =============================================================
with s_tab3:
    render_account_shield_tab(customer, is_nipsco)

# =============================================================
# SUITE TAB 4: Concept 6 SmartConnect Moving Concierge
# =============================================================
with s_tab4:
    render_moving_concierge_tab(customer, is_nipsco)

# =============================================================
# SUITE TAB 5: Concept 7 HomePulse Continuous Safety Hub
# =============================================================
with s_tab5:
    render_home_pulse_tab(customer, is_nipsco)

# =============================================================
# SUITE TAB 6: Executive Platform 360 & ROI Matrix
# =============================================================
with s_tab6:
    st.markdown("### 🏢 **NiSource Customer Intelligence Suite – Master Evaluation & ROI Matrix**")
    st.caption("Consolidated impact metrics across all 5 integrated customer & safety concepts.")
    
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("Total Meters Monitored", "1,420,000", "NIPSCO & Columbia Gas")
    with k2:
        st.metric("Inbound Call Deflection", "32.4%", "12,450 Calls Deflected")
    with k3:
        st.metric("Shutoff Orders Averted", "2,840", "Via Autonomous Self-Cure")
    with k4:
        st.metric("Wasted Truck Rolls Saved", "1,120", "$168,000 Saved ($150/run)")

    st.markdown("---")
    
    st.markdown("#### 📊 **Master Comparative Value Matrix (Concepts 3 – 7)**")
    df_matrix = pd.DataFrame([
        {
            "Concept": "Concept 3: BillSense",
            "Business Pillar": "Affordability & Customer Experience",
            "Core Tech Stack": "AMI Time-Series ML, Plotly, GenAI Copilot",
            "Primary Business Impact": "Deflects 25–35% peak winter high-bill inquiry calls; 1-click LIHEAP/PIPP enrollments."
        },
        {
            "Concept": "Concept 4: AccountHealth Guardian",
            "Business Pillar": "Collections & Delinquency Mitigation",
            "Core Tech Stack": "Health Engine (0-100), Rules Evaluator, Budget Drift ML",
            "Primary Business Impact": "Reduces residential disconnect shutoffs by 20–30%; prevents budget true-up deficits."
        },
        {
            "Concept": "Concept 5: AccountShield & ScamBuster",
            "Business Pillar": "Cyber Security & Digital Trust",
            "Core Tech Stack": "Audit Event Log, Geo-IP, GenAI Scam Verifier",
            "Primary Business Impact": "Eliminates ACH reversal losses; protects vulnerable elderly customers from Zelle fraud."
        },
        {
            "Concept": "Concept 6: SmartConnect Concierge",
            "Business Pillar": "Field Logistics & Moving Safety",
            "Core Tech Stack": "5-Stage Stepper, Live GPS Route Tracker, Slot Swap",
            "Primary Business Impact": "Cuts failed move-in gas turn-on truck rolls by 40% ($150 dry runs saved)."
        },
        {
            "Concept": "Concept 7: HomePulse Safety Hub",
            "Business Pillar": "Public Safety & Asset Transparency",
            "Core Tech Stack": "Continuous AMI Flow Anomaly, Meter Dial OCR, GIS Radar",
            "Primary Business Impact": "Detects runaway gas leaks within 22 hrs; eliminates estimated billing disputes."
        }
    ])
    st.dataframe(df_matrix, hide_index=True, use_container_width=True)

# -------------------------------------------------------------
# Footer
# -------------------------------------------------------------
st.markdown("---")
st.caption("NiSource Customer Intelligence & Safety Platform • Built for NiSource & TCS AI Ideathon • Operating Companies: NIPSCO & Columbia Gas.")
