"""
NiSource Customer Intelligence Suite – Concept 7: HomePulse Continuous Safety Hub
Module: src/home_pulse.py

Implements continuous gas flow anomaly detection over hourly AMI telemetry (runaway appliances/leaks),
guided emergency safety triage (evacuation protocol vs. appliance checklist),
neighborhood pipeline infrastructure transparency radar, and AI meter dial OCR self-reading.
100% non-invasive, preserves existing Concept 3, 4, 5, and 6 code.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from src.config import COLORS
from src.data_generator import generate_customer_ami_telemetry
from src.suite_shared import (
    inject_continuous_flow_anomaly,
    NEIGHBORHOOD_PIPELINE_PROJECTS,
    METER_OCR_DEMO_PRESETS
)

# =============================================================================
# 1. Continuous Gas Flow Telemetry Visualization
# =============================================================================

def create_continuous_flow_chart(
    customer: Dict[str, Any],
    has_anomaly: bool = True
) -> go.Figure:
    """
    Renders comparative hourly gas consumption chart:
    Normal Diurnal Cyclical usage vs. Continuous Uninterrupted Gas Burn (22 hours).
    """
    # Generate 90-day base telemetry
    telemetry = generate_customer_ami_telemetry(customer, scenario_id="polar_vortex")
    df_hourly = telemetry["hourly_df"].iloc[-72:].copy().reset_index(drop=True) # Last 72 hours
    
    vol_col = "gas_usage_ccf" if "gas_usage_ccf" in df_hourly.columns else "gas_volume"
    
    if has_anomaly:
        df_hourly = inject_continuous_flow_anomaly(df_hourly, duration_hours=22, continuous_rate_ccf=0.38)
    else:
        df_hourly["is_continuous_anomaly"] = False

    fig = go.Figure()

    # Normal cyclical usage
    normal_mask = ~df_hourly["is_continuous_anomaly"]
    if normal_mask.any():
        fig.add_trace(go.Bar(
            x=df_hourly.loc[normal_mask, "timestamp"],
            y=df_hourly.loc[normal_mask, vol_col],
            name="Normal Cyclic Gas Usage (Furnace)",
            marker=dict(color="#005A9C"),
            opacity=0.8,
            hovertemplate="<b>%{x}</b><br>Normal Flow: <b>%{y:.2f} CCF</b><extra></extra>"
        ))

    # Continuous flatline anomaly usage
    anomaly_mask = df_hourly["is_continuous_anomaly"]
    if anomaly_mask.any():
        fig.add_trace(go.Bar(
            x=df_hourly.loc[anomaly_mask, "timestamp"],
            y=df_hourly.loc[anomaly_mask, vol_col],
            name="⚠️ Continuous Flow Anomaly (22 Hours)",
            marker=dict(color="#DC2626"),
            opacity=0.9,
            hovertemplate="<b>%{x}</b><br>⚠️ Continuous Non-Stop Burn: <b>%{y:.2f} CCF</b><extra></extra>"
        ))

        # Horizontal warning benchmark line
        avg_leak = df_hourly.loc[anomaly_mask, vol_col].mean()
        fig.add_hline(
            y=avg_leak,
            line_dash="dash",
            line_color="#B91C1C",
            annotation_text=f"Continuous Burn Baseline (~{avg_leak:.2f} CCF/hr)",
            annotation_position="top left",
            annotation_font=dict(color="#B91C1C", size=11)
        )

    fig.update_layout(
        height=300,
        margin=dict(l=40, r=30, t=30, b=40),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11)
        ),
        xaxis=dict(title=None, showgrid=False, tickformat="%b %d %I %p"),
        yaxis=dict(title="Gas Volume (CCF / Hour)", showgrid=True, gridcolor="#E2E8F0"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    return fig


# =============================================================================
# 2. Main Streamlit Component Renderer
# =============================================================================

def render_home_pulse_tab(customer: Dict[str, Any], is_nipsco: bool) -> None:
    """
    Renders the complete Concept 7: NiSource HomePulse Continuous Safety Hub view.
    """
    comp_name = "NIPSCO" if is_nipsco else "Columbia Gas of Ohio"
    gas_hotline = "1-800-634-3524" if is_nipsco else "1-800-344-4077"
    
    # State values
    leak_active = st.session_state.get("c7_continuous_leak_active", True)
    odor_answer = st.session_state.get("c7_odor_triage_answer", None)
    emergency_dispatched = st.session_state.get("c7_emergency_dispatched", False)
    selected_ocr_preset_id = st.session_state.get("c7_ocr_selected_preset", METER_OCR_DEMO_PRESETS[0]["id"])
    meter_read_submitted = st.session_state.get("c7_meter_read_submitted", False)

    # -------------------------------------------------------------
    # 1. Top High-Urgency Anomaly Banner
    # -------------------------------------------------------------
    if leak_active:
        st.markdown(f"""
        <div style="background-color:#FEE2E2; border:2px solid #EF4444; border-radius:10px; padding:16px 20px; margin-bottom:20px;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
                <div>
                    <h3 style="margin:0; color:#991B1B; font-size:18px;">
                        ⚠️ Warning: Continuous Gas Flow Detected (22 Consecutive Hours)
                    </h3>
                    <p style="margin:6px 0 0 0; color:#7F1D1D; font-size:14px;">
                        Smart Meter AMI detected non-stop gas burn of <b>~0.38 CCF/hour</b> without normal cyclical furnace shutoff. 
                        Indicates potential water heater malfunction, unlit appliance, or interior line micro-leak.
                    </p>
                </div>
                <div style="background:#FFFFFF; border:1px solid #DC2626; border-radius:8px; padding:8px 14px; text-align:right;">
                    <span style="font-size:11px; color:#6B7280; font-weight:600;">SEVERITY:</span><br>
                    <span style="font-size:14px; color:#DC2626; font-weight:800;">SAFETY ANOMALY</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background-color:#ECFDF5; border:1.5px solid #10B981; border-radius:10px; padding:14px 20px; margin-bottom:20px;">
            <h3 style="margin:0; color:#065F46; font-size:16px;">
                ✓ Continuous Flow Status: Normal Diurnal Appliance Cycling
            </h3>
            <p style="margin:4px 0 0 0; color:#047857; font-size:13px;">
                Hourly smart meter gas telemetry confirms standard furnace cycling with expected zero-flow cooldown periods.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. Section 1: Continuous Gas Flow Graph & Guided Triage
    # -------------------------------------------------------------
    col_chart, col_triage = st.columns([7, 5])
    
    with col_chart:
        st.markdown("#### 📈 **72-Hour Smart Meter Gas Flow Analysis**")
        st.caption("AMI hourly intervals showing transition from healthy on/off cycling to abnormal continuous burn.")
        
        fig_flow = create_continuous_flow_chart(customer, has_anomaly=leak_active)
        st.plotly_chart(fig_flow, use_container_width=True, config={"displayModeBar": False})
        
        # Toggle anomaly button for demo presentations
        t_col1, t_col2 = st.columns([1, 1])
        with t_col1:
            if leak_active:
                if st.button("↺ Reset Demo: Simulate Normal Flow", key="btn_reset_leak"):
                    st.session_state["c7_continuous_leak_active"] = False
                    st.session_state["c7_odor_triage_answer"] = None
                    st.session_state["c7_emergency_dispatched"] = False
                    st.rerun()
            else:
                if st.button("⚠️ Trigger 22-Hour Continuous Leak Anomaly", key="btn_trigger_leak"):
                    st.session_state["c7_continuous_leak_active"] = True
                    st.rerun()

    with col_triage:
        st.markdown("#### 🚨 **Guided Safety & Emergency Diagnostic Protocol**")
        st.caption("Immediate interactive safety screening to determine whether evacuation or appliance inspection is required.")
        
        st.markdown("""
        <div style="background:#FFFFFF; border:1.5px solid #CBD5E1; border-radius:10px; padding:14px 16px; margin-bottom:12px;">
            <div style="font-weight:700; font-size:14px; color:#0F172A; margin-bottom:6px;">
                DO YOU SMELL NATURAL GAS (ROTTEN EGG / SULFUR ODOR)?
            </div>
            <div style="font-size:12px; color:#475569; margin-bottom:10px;">
                Mercaptan odorant is added to natural gas to alert residents to leaks.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        o_col1, o_col2 = st.columns(2)
        with o_col1:
            if st.button("⚠️ YES – I Smell Gas", key="btn_odor_yes", type="primary" if odor_answer == "yes" else "secondary", use_container_width=True):
                st.session_state["c7_odor_triage_answer"] = "yes"
                st.rerun()
        with o_col2:
            if st.button("✓ NO – No Odor Detected", key="btn_odor_no", type="primary" if odor_answer == "no" else "secondary", use_container_width=True):
                st.session_state["c7_odor_triage_answer"] = "no"
                st.rerun()
                
        # Diagnostic Outcome
        if odor_answer == "yes":
            st.markdown(f"""
            <div style="background:#7F1D1D; color:#FFFFFF; border-radius:8px; padding:14px; margin-top:10px;">
                <div style="font-weight:800; font-size:15px; margin-bottom:6px;">
                    🚨 EVACUATE IMMEDIATELY DO NOT OPERATE LIGHT SWITCHES!
                </div>
                <div style="font-size:12px; line-height:1.4;">
                    1. Leave premises immediately on foot. Do not use phones, matches, or switches inside.<br>
                    2. From a safe distance outside, call <b>911</b> and official {comp_name} 24/7 Hotline: <b>{gas_hotline}</b>.
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.write("")
            if not emergency_dispatched:
                if st.button(f"🚨 One-Click Priority Emergency Crew Dispatch ({comp_name})", key="btn_emerg_dispatch", use_container_width=True):
                    st.session_state["c7_emergency_dispatched"] = True
                    st.toast("Emergency Gas Safety Crew Dispatched with Priority 1 sirens!", icon="🚨")
                    st.rerun()
            else:
                st.error("🚨 EMERGENCY DISPATCH ACTIVE: Crew #CREW-GAS-911 en route to your service address. Estimated arrival: 11 mins.")
                
        elif odor_answer == "no":
            st.markdown("""
            <div style="background:#EFF6FF; border:1px solid #93C5FD; border-radius:8px; padding:12px; margin-top:10px; font-size:12px; color:#1E40AF;">
                <b>Appliance Malfunction Troubleshooting:</b><br>
                1. Check water heater temperature/pressure relief valve (may be discharging into drain).<br>
                2. Check space heaters in garage/basement left on continuous heating.<br>
                3. Inspect gas fireplace pilot assembly.
            </div>
            """, unsafe_allow_html=True)
            
            st.write("")
            if st.button("Schedule Priority Non-Emergency Appliance Inspection", key="btn_sched_inspect", use_container_width=True):
                st.success("✓ Inspection Request Booked: Work Order #INSPECT-2026-7814 for tomorrow morning.")

    st.markdown("---")

    # -------------------------------------------------------------
    # 3. Section 2: Neighborhood Pipeline Projects Radar & Meter OCR
    # -------------------------------------------------------------
    col_proj, col_ocr = st.columns([6, 6])
    
    with col_proj:
        st.markdown("#### 🗺️ **Neighborhood Pipeline Modernization Radar**")
        st.caption("Active and planned utility infrastructure upgrades within a 1.5-mile radius to eliminate customer anxiety.")
        
        for proj in NEIGHBORHOOD_PIPELINE_PROJECTS:
            badge_color = "#D97706" if proj["status"] == "ACTIVE WORK IN PROGRESS" else ("#0284C7" if "UPCOMING" in proj["status"] else "#059669")
            
            st.markdown(f"""
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:12px 16px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                    <div>
                        <div style="font-weight:700; font-size:13px; color:#0F172A;">{proj['project_name']}</div>
                        <div style="font-size:11px; color:#64748B;">{proj['distance_miles']} miles away • Contractor: {proj['contractor']}</div>
                    </div>
                    <span style="background:#F1F5F9; color:{badge_color}; font-size:10px; font-weight:800; padding:2px 8px; border-radius:4px; border:1px solid {badge_color};">
                        {proj['status']}
                    </span>
                </div>
                <div style="font-size:12px; color:#334155; margin-top:6px;">
                    {proj['scope']}
                </div>
                <div style="font-size:11px; font-weight:600; color:#059669; margin-top:4px;">
                    ✓ {proj['customer_impact']}
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_ocr:
        st.markdown("#### 📸 **AI Computer Vision Meter Dial Self-Read**")
        st.caption("Snap a photo of your meter index dials. Computer vision transcribes and validates readings to instantly release estimated bill holds.")
        
        selected_preset = next((p for p in METER_OCR_DEMO_PRESETS if p["id"] == selected_ocr_preset_id), METER_OCR_DEMO_PRESETS[0])
        
        preset_choice = st.selectbox(
            "Select Meter Sample Photo:",
            options=[p["id"] for p in METER_OCR_DEMO_PRESETS],
            format_func=lambda x: next(p["label"] for p in METER_OCR_DEMO_PRESETS if p["id"] == x),
            key="c7_ocr_preset_select"
        )
        if preset_choice != selected_ocr_preset_id:
            st.session_state["c7_ocr_selected_preset"] = preset_choice
            st.rerun()
            
        selected_preset = next(p for p in METER_OCR_DEMO_PRESETS if p["id"] == preset_choice)
        
        # Display simulated OCR visualization box
        st.markdown(f"""
        <div style="background:#F8FAFC; border:2px dashed #94A3B8; border-radius:10px; padding:16px; text-align:center; margin-bottom:12px;">
            <div style="font-size:12px; color:#64748B; margin-bottom:6px;">METER INDEX DIAL OCR BOUNDING BOXES:</div>
            <div style="display:flex; justify-content:center; gap:8px; margin:8px 0;">
                <span style="background:#0F172A; color:#38BDF8; font-family:monospace; font-size:24px; font-weight:800; padding:6px 14px; border-radius:6px; border:2px solid #0284C7;">
                    {selected_preset['reading_value']} {selected_preset['unit']}
                </span>
            </div>
            <div style="font-size:12px; color:#059669; font-weight:700;">
                ✓ AI Dial Index Detection Confidence: {selected_preset['ocr_confidence']}%
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="font-size:12px; color:#334155; margin-bottom:10px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:6px; padding:10px;">
            <b>Prior Billing Read:</b> {selected_preset['prior_cycle_read']} {selected_preset['unit']}<br>
            <b>Cycle Consumption:</b> {selected_preset['calculated_usage']}<br>
            <b>Validation Verdict:</b> <span style="color:#059669; font-weight:700;">{selected_preset['explanation']}</span>
        </div>
        """, unsafe_allow_html=True)
        
        if not meter_read_submitted:
            if st.button("Submit Verified Meter Reading to CIS", key="btn_submit_meter", use_container_width=True):
                st.session_state["c7_meter_read_submitted"] = True
                st.toast("Reading confirmed! Estimated billing hold released.", icon="✅")
                st.rerun()
        else:
            st.success("✓ Meter Reading Transcribed & Verified! Confirmation #MTR-CONF-2026-4821.")
            if st.button("↺ Test Another Meter Read", key="btn_reset_meter"):
                st.session_state["c7_meter_read_submitted"] = False
                st.rerun()

    st.markdown("---")
    st.caption("NiSource HomePulse™ Safety & Infrastructure Hub • Real-time AMI Telemetry & Asset Transparency.")
