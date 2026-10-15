"""
NiSource BillSense – Proactive Bill Shock & Energy Assistance Copilot
NiSource & TCS AI Ideathon Functional Prototype
Operating Companies: NIPSCO (Northern Indiana) & Columbia Gas (Ohio)
"""

import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime

# Import BillSense Core Modules
from src.config import COLORS, OPERATING_TERRITORIES, get_fpl_annual
from src.weather_service import SCENARIOS, fetch_live_weather
from src.data_generator import (
    get_customer_roster,
    create_custom_customer,
    generate_customer_ami_telemetry
)
from src.forecaster import calculate_mid_cycle_forecast
from src.assistance_engine import (
    evaluate_assistance_eligibility,
    simulate_enrollment
)
from src.copilot import query_copilot, SUGGESTED_PROMPTS
from src.ui_components import (
    create_consumption_temperature_chart,
    create_bill_decomposition_waterfall,
    create_peer_comparison_chart,
    create_annual_budget_comparison_chart
)

# -------------------------------------------------------------
# Streamlit Page Setup & Styling
# -------------------------------------------------------------
st.set_page_config(
    page_title="NiSource BillSense | Proactive Energy Copilot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Utility Grade UI
st.markdown("""
<style>
    .main {
        background-color: #F8FAFC;
    }
    .stMetric {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 12px 16px;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .alert-banner-severe {
        background: linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%);
        border-left: 6px solid #DC2626;
        padding: 16px 20px;
        border-radius: 8px;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(220, 38, 38, 0.08);
    }
    .alert-banner-moderate {
        background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%);
        border-left: 6px solid #F59E0B;
        padding: 16px 20px;
        border-radius: 8px;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(245, 158, 11, 0.08);
    }
    .alert-banner-normal {
        background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
        border-left: 6px solid #10B981;
        padding: 16px 20px;
        border-radius: 8px;
        margin-bottom: 20px;
    }
    .program-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
        transition: all 0.2s ease-in-out;
    }
    .program-card:hover {
        border-color: #005A9C;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.08);
    }
    .badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# Initialize Session State
# -------------------------------------------------------------
if "active_enrollment" not in st.session_state:
    st.session_state.active_enrollment = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "custom_customers" not in st.session_state:
    st.session_state.custom_customers = []

# Read Keys.txt for convenience if present
default_key = ""
keys_file_path = os.path.join(os.path.dirname(__file__), "Keys.txt")
if os.path.exists(keys_file_path):
    try:
        with open(keys_file_path, "r") as f:
            lines = [line.strip() for line in f if line.strip()]
            if lines:
                default_key = lines[0]
    except Exception:
        pass

# -------------------------------------------------------------
# Sidebar Configuration & Controls
# -------------------------------------------------------------
with st.sidebar:
    st.image(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cc/NiSource_logo.svg/320px-NiSource_logo.svg.png",
        width=160
    )
    st.markdown("### **BillSense Copilot**")
    st.caption("AI-Powered Proactive Billing & Assistance Engine")
    st.markdown("---")
    
    # 1. Customer Selection
    st.markdown("#### 👤 **Customer Account**")
    roster = get_customer_roster() + st.session_state.custom_customers
    
    cust_options = {
        f"{c['name']} ({c['company']} - {c['city']})": c for c in roster
    }
    
    selected_cust_label = st.selectbox(
        "Select Customer Account:",
        options=list(cust_options.keys()),
        index=0
    )
    customer = cust_options[selected_cust_label]
    
    # Custom Customer Synthesis Expander
    with st.expander("➕ Synthesize Custom Customer"):
        st.caption("Create any scenario dynamically for judges:")
        new_name = st.text_input("Name:", value="Jordan Hayes")
        new_comp = st.selectbox("Operating Company:", ["NIPSCO", "COLUMBIA_GAS"])
        new_city = "Gary, IN" if new_comp == "NIPSCO" else "Columbus, OH"
        new_fuel = "Dual Fuel (Gas & Electric)" if new_comp == "NIPSCO" else "Natural Gas Distribution"
        new_sqft = st.slider("Home Sq Ft:", 1000, 3800, 1950, step=50)
        new_insul = st.selectbox("Insulation Quality:", [
            "Poor / Vintage 1968 (Drafty)",
            "Average / Built 1994",
            "Energy Star / Built 2018"
        ])
        new_heating = "80% Standard Gas Furnace"
        new_hh = st.slider("Household Size:", 1, 6, 3)
        new_income = st.number_input("Annual Income ($):", min_value=12000, max_value=150000, value=28000, step=1000)
        new_past_due = st.number_input("Past-Due Arrears ($):", min_value=0.0, max_value=800.0, value=65.0, step=10.0)
        
        if st.button("Generate & Load Customer", use_container_width=True):
            cust_obj = create_custom_customer(
                name=new_name,
                company=new_comp,
                city=new_city,
                fuel_type=new_fuel,
                home_sqft=new_sqft,
                insulation=new_insul,
                heating_type=new_heating,
                household_size=new_hh,
                annual_income=float(new_income),
                past_due=float(new_past_due)
            )
            st.session_state.custom_customers.append(cust_obj)
            st.success(f"Generated {new_name}! Reloading...")
            st.rerun()

    st.markdown("---")
    
    # 2. Weather & Simulation Scenarios
    st.markdown("#### 🌦️ **Weather Scenario**")
    scenario_keys = list(SCENARIOS.keys())
    scenario_labels = [SCENARIOS[k]["name"] for k in scenario_keys]
    
    selected_scenario_idx = st.selectbox(
        "Simulation Weather Event:",
        range(len(scenario_keys)),
        format_func=lambda i: scenario_labels[i],
        index=0
    )
    scenario_id = scenario_keys[selected_scenario_idx]
    current_scenario = SCENARIOS[scenario_id]
    
    st.info(f"**Scenario Context:** {current_scenario['description']}")
    
    st.markdown("---")
    
    # 3. Copilot AI Engine Settings
    st.markdown("#### 🤖 **Copilot Intelligence Model**")
    copilot_backend = st.selectbox(
        "Reasoning Engine:",
        [
            "Built-in Smart Copilot (0ms latency, 100% Reliable)",
            "Local Ollama (llama-3.2-3b on port 11434)",
            "OpenAI / Custom API Proxy"
        ]
    )
    
    api_key_input = None
    if "OpenAI" in copilot_backend:
        api_key_input = st.text_input(
            "API Key (loaded from Keys.txt if found):",
            value=default_key,
            type="password"
        )
        custom_base_url = st.text_input("Custom Base URL (optional):", value="")

# -------------------------------------------------------------
# Data Ingestion & Forecasting Pipeline
# -------------------------------------------------------------
with st.spinner("Processing 3-month smart meter (AMI) telemetry & weather correlation..."):
    telemetry = generate_customer_ami_telemetry(customer, scenario_id=scenario_id)
    forecast = calculate_mid_cycle_forecast(telemetry)
    eligible_programs = evaluate_assistance_eligibility(customer, forecast)

# Weather Status: Align with active simulation scenario or live feed
comp_meta = OPERATING_TERRITORIES[customer["company"]]
live_w = fetch_live_weather(comp_meta["lat"], comp_meta["lon"])

# Extract Day 16 (mid-cycle day) temperature from the active telemetry series
day16_record = telemetry["daily_df"].iloc[75]
sim_avg_temp = day16_record["avg_temp"]
sim_high_temp = day16_record.get("high_temp", round(sim_avg_temp + 6.0, 1))
sim_low_temp = day16_record.get("low_temp", round(sim_avg_temp - 6.0, 1))

if scenario_id == "live_realtime":
    weather_metric_label = f"Live Weather ({customer['city'].split(',')[0]})"
    weather_metric_value = f"{live_w['current_temp']} °F"
    weather_metric_delta = f"Live Feed • Wind: {live_w['wind_speed']} mph"
    weather_delta_color = "normal"
    scenario_badge_text = f"🌦️ Real-Time Sensors Active ({live_w['source']})"
    root_cause_icon = "🌦️"
    root_cause_text = f"Real-time meteorological conditions in {customer['city']} ({live_w['current_temp']}°F, Wind {live_w['wind_speed']} mph)"
elif scenario_id == "summer_heatwave":
    weather_metric_label = "Simulated Temp (Heatwave)"
    weather_metric_value = f"{sim_avg_temp:.1f} °F"
    weather_metric_delta = f"High: {sim_high_temp:.1f}°F • Heat Advisory Active"
    weather_delta_color = "inverse"
    scenario_badge_text = "☀️ Scenario Active: Summer Heatwave Surge (Extreme AC Load)"
    root_cause_icon = "☀️"
    root_cause_text = f"Sustained 95°F+ summer heatwave (peak high of {sim_high_temp:.1f}°F) in {customer['city']} driving air conditioning runtimes up"
elif scenario_id == "mild_baseline":
    weather_metric_label = "Simulated Temp (Mild Season)"
    weather_metric_value = f"{sim_avg_temp:.1f} °F"
    weather_metric_delta = f"Low: {sim_low_temp:.1f}°F • High: {sim_high_temp:.1f}°F (Stable)"
    weather_delta_color = "off"
    scenario_badge_text = "🍂 Scenario Active: Mild Seasonal Normal (Stable Baseline)"
    root_cause_icon = "🍂"
    root_cause_text = f"Temperate seasonal weather with minimal heating/cooling degree days in {customer['city']}"
else:  # polar_vortex
    weather_metric_label = "Simulated Temp (Arctic Freeze)"
    weather_metric_value = f"{sim_avg_temp:.1f} °F"
    weather_metric_delta = f"Low: {sim_low_temp:.1f}°F • High: {sim_high_temp:.1f}°F (Wind Chill: -5°F)"
    weather_delta_color = "inverse"
    scenario_badge_text = "❄️ Scenario Active: Arctic Polar Vortex Freeze (Sub-Zero Cold Snap)"
    root_cause_icon = "❄️"
    root_cause_text = f"Sustained sub-zero arctic freeze (overnight low of {sim_low_temp:.1f}°F) in {customer['city']} driving heating runtimes up"

# -------------------------------------------------------------
# Main Application Header
# -------------------------------------------------------------
header_col1, header_col2 = st.columns([3, 1])

with header_col1:
    company_name = comp_meta["company_name"]
    st.title(f"⚡ NiSource BillSense")
    
    if customer.get("has_dual_meters"):
        meter_badges_html = (
            f"<span style='background:#E0F2FE; color:#0369A1; padding:3px 8px; border-radius:4px; font-size:13px; font-weight:600; margin-right:8px;'>"
            f"🔥 Gas Meter: {customer.get('gas_meter_id')} ({customer.get('gas_sa_id')})</span>"
            f"<span style='background:#FEF3C7; color:#92400E; padding:3px 8px; border-radius:4px; font-size:13px; font-weight:600;'>"
            f"⚡ Electric Meter: {customer.get('elec_meter_id')} ({customer.get('elec_sa_id')})</span>"
        )
    else:
        meter_badges_html = (
            f"<span style='background:#E0F2FE; color:#0369A1; padding:3px 8px; border-radius:4px; font-size:13px; font-weight:600;'>"
            f"🔥 Gas Meter: {customer.get('gas_meter_id')} ({customer.get('gas_sa_id')})</span>"
        )
        
    st.markdown(
        f"**Operating Company:** `{company_name}` &nbsp;|&nbsp; "
        f"**Service Location:** `{customer['city']}` &nbsp;|&nbsp; "
        f"**Account ID:** `{customer['id']}`<br>"
        f"**Registered Meters:** {meter_badges_html}",
        unsafe_allow_html=True
    )
    st.caption(f"**Weather Context:** `{scenario_badge_text}`")

with header_col2:
    st.metric(
        label=weather_metric_label,
        value=weather_metric_value,
        delta=weather_metric_delta,
        delta_color=weather_delta_color
    )

# -------------------------------------------------------------
# Navigation Tabs
# -------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Customer Overview & Shock Alert",
    "📈 Visual Bill Decomposition",
    "💬 Conversational Bill Copilot",
    "🤝 Assistance & Budget Enrollment",
    "🏢 Executive Operations Hub"
])

# =============================================================
# TAB 1: Customer Overview & Proactive Alert Banner
# =============================================================
with tab1:
    st.markdown("### 🔔 Mid-Cycle Proactive Bill Shock Monitoring")
    st.caption("AMI smart meters analyze telemetry halfway through the billing cycle (Day 16 of 30) before statement closes.")
    
    # Prominent Shock Alert Banner
    if forecast["is_alert"]:
        banner_class = "alert-banner-severe" if forecast["severity"] == "Severe Shock" else "alert-banner-moderate"
        
        # Dual-meter specific explanation in banner
        if customer.get("has_dual_meters"):
            if forecast["primary_shock_meter"] == "gas":
                dual_meter_note = (
                    f"Notice: <b>{forecast['gas_shock_pct']}% of variance is concentrated on your Natural Gas Heating Meter "
                    f"(`{customer.get('gas_meter_id')}`)</b>, while your Electric Smart Meter (`{customer.get('elec_meter_id')}`) "
                    f"remained stable (+{forecast['elec_shock_pct']}%)."
                )
            else:
                dual_meter_note = (
                    f"Notice: <b>{forecast['elec_shock_pct']}% of variance is concentrated on your Electric Meter "
                    f"(`{customer.get('elec_meter_id')}`)</b> due to cooling load, while your Gas Meter remained stable."
                )
        else:
            dual_meter_note = f"Single Meter Account: Natural Gas Smart Meter (`{customer.get('gas_meter_id')}`)."
            
        st.markdown(f"""
        <div class="{banner_class}">
            <h3 style="margin-top:0; color:#991B1B;">⚠️ {forecast['severity'].upper()}: High Bill Warning Detected Mid-Cycle</h3>
            <p style="font-size:16px; margin-bottom:8px;">
                Customer <b>{customer['name']}</b> is projected to receive a bill of <b>${forecast['projected_bill']:.2f}</b> 
                (Normal: <b>${forecast['baseline_bill']:.2f}</b>) — an unexpected increase of 
                <b style="color:#DC2626;">+${forecast['shock_dollars']:.2f} (+{forecast['shock_pct']}%)</b>.
            </p>
            <p style="margin-bottom:6px; font-size:14px; color:#4B5563;">
                {root_cause_icon} <b>Primary Root Cause:</b> {root_cause_text} 
                accounts for <b>{forecast['weather_attribution_pct']}%</b> (${forecast['weather_dollar_share']:.2f}) of this surge.
            </p>
            <p style="margin-bottom:0; font-size:13px; color:#6B7280;">
                ℹ️ {dual_meter_note}
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="alert-banner-normal">
            <h3 style="margin-top:0; color:#065F46;">✅ Stable Energy Consumption</h3>
            <p style="margin-bottom:0;">
                Customer <b>{customer['name']}</b> is tracking within normal seasonal variation. 
                Projected bill is <b>${forecast['projected_bill']:.2f}</b> (Baseline: ${forecast['baseline_bill']:.2f}, {forecast['shock_pct']:+0.1f}%).
            </p>
        </div>
        """, unsafe_allow_html=True)
        
    # KPI Metric Cards (Independent Meter Cards for Dual-Fuel NIPSCO)
    if customer.get("has_dual_meters"):
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric(
                label=f"🔥 Gas Contract ({customer.get('gas_meter_id')})",
                value=f"${forecast['gas_projected_bill']:.2f}",
                delta=f"{forecast['gas_shock_pct']:+0.1f}% (${forecast['gas_shock_dollars']:+0.2f})",
                delta_color="inverse" if forecast["gas_shock_pct"] > 10 else "normal",
                help="Gas heating charges based on thermal degree-day demand."
            )
        with m2:
            st.metric(
                label=f"⚡ Electric Contract ({customer.get('elec_meter_id')})",
                value=f"${forecast['elec_projected_bill']:.2f}",
                delta=f"{forecast['elec_shock_pct']:+0.1f}% (${forecast['elec_shock_dollars']:+0.2f})",
                delta_color="inverse" if forecast["elec_shock_pct"] > 10 else "normal",
                help="Electric power and transmission charges."
            )
        with m3:
            st.metric(
                label="📑 Consolidated Monthly Bill",
                value=f"${forecast['projected_bill']:.2f}",
                delta=f"{forecast['shock_pct']:+0.1f}% Total",
                delta_color="inverse" if forecast["shock_pct"] > 10 else "normal",
                help="Combined monthly bill across both gas and electric contracts."
            )
        with m4:
            st.metric(
                label="Cycle Status",
                value=f"Day {forecast['cycle_day_current']} of {forecast['cycle_total_days']}",
                delta=f"{forecast['days_remaining']} Days to Mitigate",
                delta_color="off"
            )
    else:
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric(
                label="Baseline Gas Bill",
                value=f"${forecast['gas_baseline_bill']:.2f}",
                help="Average cost of the past two consecutive billing cycles."
            )
        with m2:
            st.metric(
                label=f"Projected Gas Bill ({customer.get('gas_meter_id')})",
                value=f"${forecast['gas_projected_bill']:.2f}",
                delta=f"{forecast['gas_shock_pct']:+0.1f}% (${forecast['gas_shock_dollars']:+0.2f})",
                delta_color="inverse" if forecast["gas_shock_pct"] > 10 else "normal"
            )
        with m3:
            st.metric(
                label="Weather-Driven Increase",
                value=f"${forecast['weather_dollar_share']:.2f}",
                delta=f"{forecast['weather_attribution_pct']}% of Spike",
                delta_color="off"
            )
        with m4:
            st.metric(
                label="Cycle Status",
                value=f"Day {forecast['cycle_day_current']} of {forecast['cycle_total_days']}",
                delta=f"{forecast['days_remaining']} Days to Mitigate",
                delta_color="off"
            )

    st.markdown("---")
    
    # Multichannel Proactive Alert Simulator
    st.markdown("#### 📲 **Simulated Multichannel Customer Communications**")
    st.write("NiSource BillSense triggers compassionate, plain-English notifications 14 days before statement issuance:")
    
    msg_tab1, msg_tab2, msg_tab3 = st.tabs(["💬 SMS Text Message", "✉️ Proactive Email Alert", "📱 Mobile Push Notification"])
    
    with msg_tab1:
        st.info(f"**SMS Sent to (219) 555-0142:**\n\n`{forecast['notifications']['sms']}`")
    with msg_tab2:
        st.markdown(f"**Subject:** `{forecast['notifications']['email_subject']}`")
        st.text_area("Email Content Preview:", value=forecast['notifications']['email_body'], height=220)
    with msg_tab3:
        st.success(f"**Mobile Lockscreen Banner:**\n\n`{forecast['notifications']['push']}`")

    # Customer Profile Metadata
    with st.expander("📋 View Customer & Account Details"):
        pcol1, pcol2, pcol3 = st.columns(3)
        with pcol1:
            st.write(f"**Customer Name:** {customer['name']}")
            st.write(f"**Service Address:** {customer['city']} {customer['zip']}")
            st.write(f"**Utility:** {customer['company']}")
            if customer.get("has_dual_meters"):
                st.write(f"**Gas Contract:** `{customer.get('gas_sa_id')}`")
                st.write(f"**Electric Contract:** `{customer.get('elec_sa_id')}`")
            else:
                st.write(f"**Gas Contract:** `{customer.get('gas_sa_id')}`")
        with pcol2:
            st.write(f"**Home Size:** {customer['home_sqft']:,} sq ft")
            st.write(f"**Insulation Rating:** {customer['insulation']}")
            st.write(f"**Heating Type:** {customer['heating_type']}")
        with pcol3:
            st.write(f"**Household Size:** {customer['household_size']} occupants")
            st.write(f"**Annual Income:** ${customer['annual_income']:,} ({customer['fpl_pct']}% FPL)")
            st.write(f"**Arrears / Past Due:** ${customer['past_due']:.2f}")

# =============================================================
# TAB 2: Visual Bill Decomposition
# =============================================================
with tab2:
    st.markdown("### 📊 Interactive Visual Bill Decomposition")
    
    # Meter View Switcher for Dual-Fuel NIPSCO
    if customer.get("has_dual_meters"):
        st.caption("NIPSCO dual-fuel customers have separate physical meters for Natural Gas and Electricity. Select a meter stream to inspect:")
        meter_stream_selection = st.radio(
            "Select Telemetry Stream:",
            options=[
                f"🔥 Natural Gas Meter ({customer.get('gas_meter_id')} - Therms)",
                f"⚡ Electric Smart Meter ({customer.get('elec_meter_id')} - kWh)",
                "📑 Consolidated Energy Cost ($)"
            ],
            index=0,
            horizontal=True
        )
        if "Gas" in meter_stream_selection:
            mode_code = "gas"
        elif "Electric" in meter_stream_selection:
            mode_code = "electric"
        else:
            mode_code = "combined"
    else:
        st.caption(f"Columbia Gas is a gas-only distribution utility. Telemetry represents Natural Gas Meter `{customer.get('gas_meter_id')}` in CCF.")
        mode_code = "gas"
        
    # Dual-Axis Plotly Chart
    fig_dual = create_consumption_temperature_chart(telemetry, forecast, view_mode=mode_code)
    st.plotly_chart(fig_dual, use_container_width=True)
    
    vcol1, vcol2 = st.columns([1, 1])
    with vcol1:
        fig_waterfall = create_bill_decomposition_waterfall(forecast, view_mode=mode_code)
        st.plotly_chart(fig_waterfall, use_container_width=True)
    with vcol2:
        fig_peers = create_peer_comparison_chart(customer, forecast, view_mode=mode_code)
        st.plotly_chart(fig_peers, use_container_width=True)

    # Hourly Telemetry Viewer
    with st.expander("🔍 Deep Dive: Inspect Raw Hourly Smart Meter (AMI) Telemetry (2,160 records)"):
        st.dataframe(
            telemetry["hourly_df"].tail(48),
            use_container_width=True
        )

# =============================================================
# TAB 3: Conversational GenAI Copilot
# =============================================================
with tab3:
    st.markdown("### 💬 Conversational GenAI Bill Explainer & Copilot")
    st.write("Ask natural questions about your billing forecast, meter integrity, or energy conservation.")
    
    # Clickable Suggestion Chips
    st.markdown("**Click a common customer inquiry to ask instantly:**")
    chip_cols = st.columns(len(SUGGESTED_PROMPTS))
    for i, p_text in enumerate(SUGGESTED_PROMPTS):
        with chip_cols[i]:
            if st.button(p_text, key=f"chip_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": p_text})
                
                # Generate AI response
                backend_code = "ollama" if "Ollama" in copilot_backend else ("openai" if "OpenAI" in copilot_backend else "smart_builtin")
                reply = query_copilot(
                    p_text,
                    customer,
                    forecast,
                    eligible_programs,
                    backend=backend_code,
                    api_key=api_key_input
                )
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
                st.rerun()

    st.markdown("---")
    
    # Display Chat History
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").markdown(msg["content"])
            
    # Natural Chat Input Box
    user_query = st.chat_input("Type your question here (e.g. 'Why is my bill higher than my neighbor's?')...")
    if user_query:
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        backend_code = "ollama" if "Ollama" in copilot_backend else ("openai" if "OpenAI" in copilot_backend else "smart_builtin")
        reply = query_copilot(
            user_query,
            customer,
            forecast,
            eligible_programs,
            backend=backend_code,
            api_key=api_key_input
        )
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

# =============================================================
# TAB 4: Assistance & Budget Enrollment
# =============================================================
with tab4:
    st.markdown("### 🤝 1-Click Official Energy Assistance & Budgeting")
    st.write("Official statutory programs for NIPSCO (Indiana) and Columbia Gas (Ohio) evaluated in real-time.")
    
    # Active Enrollment Banner if already enrolled
    if st.session_state.active_enrollment:
        enr = st.session_state.active_enrollment
        st.success(f"""
        ### 🎉 Enrollment Verified & Active!
        - **Program:** {enr['program_name']}
        - **Confirmation #:** `{enr['confirmation_number']}`
        - **New Amount Due:** **${enr['new_due_amount']:.2f}** (Immediate Relief: **${enr['immediate_savings']:.2f}**)
        - **Status:** `{enr['protection_status']}`
        - **Next Bill Date:** {enr['next_billing_date']}
        """)
        if st.button("Reset / Explore Other Plans"):
            st.session_state.active_enrollment = None
            st.rerun()
            
    st.markdown("#### **Pre-Screened Official Programs for this Household:**")
    
    for prog in eligible_programs:
        with st.container():
            col_info, col_action = st.columns([3, 1])
            with col_info:
                st.markdown(f"#### {prog['name']} <span class='badge' style='background-color:{prog['badge_color']}; color:white;'>{prog['badge']}</span>", unsafe_allow_html=True)
                st.markdown(f"**Headline:** `{prog['headline']}`")
                st.write(prog["description"])
                if "target_service" in prog:
                    st.markdown(f"📌 **Target Service:** `{prog['target_service']}`")
                st.caption(f"**Statutory Rule:** {prog['statutory_rule']}")
            with col_action:
                st.markdown(f"**Relief / Savings:**")
                st.markdown(f"<h3 style='color:#10B981; margin:0;'>${prog['relief_amount']:.2f}</h3>", unsafe_allow_html=True)
                if prog["monthly_commitment"] > 0:
                    st.caption(f"Commitment: ${prog['monthly_commitment']:.2f}/mo")
                    
                if prog["is_eligible"]:
                    if st.button(prog["action_label"], key=f"btn_{prog['id']}", use_container_width=True):
                        st.session_state.active_enrollment = simulate_enrollment(customer, forecast, prog["id"])
                        st.balloons()
                        st.rerun()
                else:
                    st.button("Income Guidelines Exceeded", disabled=True, key=f"btn_dis_{prog['id']}", use_container_width=True)
            st.markdown("---")

    # Annual Budget Comparison Chart
    st.markdown("#### 📅 12-Month Cashflow Smoothing: Levelized Budget Plan")
    fig_annual = create_annual_budget_comparison_chart(forecast)
    st.plotly_chart(fig_annual, use_container_width=True)

# =============================================================
# TAB 5: Executive Operations Hub
# =============================================================
with tab5:
    st.markdown("### 🏢 NiSource Executive Operations & CSR Dispatch Hub")
    st.caption("Territory-wide macro analytics demonstrating call center deflection, proactive intervention reach, and ROI.")
    
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric(
            label="Total Active AMI Meters Monitored",
            value="1,420,000",
            delta="NIPSCO + Columbia Gas"
        )
    with kpi2:
        st.metric(
            label="Mid-Cycle Shock Alerts Triggered",
            value="38,450",
            delta="+28% during Freeze",
            delta_color="inverse"
        )
    with kpi3:
        st.metric(
            label="Estimated Inbound Call Deflection",
            value="32.4%",
            delta="12,450 Calls Deflected",
            delta_color="normal"
        )
    with kpi4:
        st.metric(
            label="Season Net Operational Savings",
            value="$435,750",
            delta="$35 / CSR call avoided",
            delta_color="normal"
        )

    st.markdown("---")
    
    op_col1, op_col2 = st.columns([1, 1])
    with op_col1:
        st.markdown("#### 🗺️ **Territory Variance Distribution**")
        df_territory = pd.DataFrame([
            {"Territory": "NIPSCO - Northern Indiana", "Meters Monitored": 850000, "High Shock Flagged": 22400, "Deflection %": "34.1%", "EAP Grants Processed": "$2.8M"},
            {"Territory": "Columbia Gas - Central Ohio", "Meters Monitored": 570000, "High Shock Flagged": 16050, "Deflection %": "30.5%", "PIPP Plus Enrollments": "4,120"}
        ])
        st.dataframe(df_territory, hide_index=True, use_container_width=True)
        
    with op_col2:
        st.markdown("#### 💡 **Business Impact & ROI Summary**")
        st.markdown("""
        - **J.D. Power Customer Satisfaction:** Eliminates high-bill surprise and post-billing complaint cycle.
        - **Operating Efficiency:** Deflects 25–35% of peak-season customer service inquiries via proactive multichannel outreach.
        - **Arrearage Mitigation:** Pre-screens and connects vulnerable customers to LIHEAP/PIPP Plus before disconnect work orders are generated.
        """)

# -------------------------------------------------------------
# Footer
# -------------------------------------------------------------
st.markdown("---")
st.caption(
    "NiSource BillSense Prototype • Built for NiSource & TCS AI Ideathon • "
    "Designed for Columbia Gas & NIPSCO Operating Territories"
)
