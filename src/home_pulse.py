"""
Customer Intelligence Suite – Concept 7: HomePulse Continuous Safety Hub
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
from plotly.subplots import make_subplots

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
    Renders side-by-side comparative 24-hour gas flow chart (Idea 2 & 3 integration):
    Yesterday (Healthy on/off diurnal cycles dipping to zero rest) vs.
    Today (22-hour continuous non-stop burn without rest).
    """
    hours_24 = [f"{h:02d}:00" for h in range(24)]
    
    # Yesterday: Realistic healthy on/off heating cycles dipping to zero rest
    yest_flow = []
    for h in range(24):
        if h in [0, 1, 4, 5, 8, 9, 12, 13, 16, 17, 21, 22]:
            yest_flow.append(round(0.36 + 0.12 * np.sin(h / 3.0), 2))
        else:
            yest_flow.append(0.0) # Rest periods at zero flow
            
    # Today: Either 22-hour continuous flatline burn or normal cycling
    today_flow = []
    if has_anomaly:
        for h in range(24):
            if h < 2:
                today_flow.append(0.0 if h == 1 else 0.32)
            else:
                today_flow.append(round(0.38 + np.random.normal(0, 0.012), 2))
    else:
        for h in range(24):
            if h in [0, 1, 4, 5, 8, 9, 12, 13, 16, 17, 21, 22]:
                today_flow.append(round(0.34 + 0.11 * np.sin(h / 3.0), 2))
            else:
                today_flow.append(0.0)

    # Subplot titles
    yest_title = "<b>Yesterday (Healthy Baseline)</b><br><span style='font-size:11px; color:#059669;'>✓ 12.0 Hours Resting at Zero Flow</span>"
    if has_anomaly:
        today_title = "<b>Today (Safety Alert Active)</b><br><span style='font-size:11px; color:#DC2626;'>🚨 0 Minutes Rest • 22h Non-Stop Burn</span>"
    else:
        today_title = "<b>Today (Normal Cycling)</b><br><span style='font-size:11px; color:#059669;'>✓ Standard On/Off Cooldown Cycles</span>"

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(yest_title, today_title),
        horizontal_spacing=0.10
    )

    # Left: Yesterday
    fig.add_trace(
        go.Bar(
            x=hours_24,
            y=yest_flow,
            name="Normal On/Off",
            marker_color=["#0284C7" if v > 0 else "#10B981" for v in yest_flow],
            hovertemplate="Yesterday %{x}<br>Flow: <b>%{y:.2f} CCF/h</b><extra></extra>",
            showlegend=False
        ),
        row=1, col=1
    )

    # Right: Today
    if has_anomaly:
        today_colors = ["#0284C7" if i == 0 and v > 0 else ("#10B981" if v == 0 else "#DC2626") for i, v in enumerate(today_flow)]
    else:
        today_colors = ["#0284C7" if v > 0 else "#10B981" for v in today_flow]

    fig.add_trace(
        go.Bar(
            x=hours_24,
            y=today_flow,
            name="Today Flow",
            marker_color=today_colors,
            hovertemplate="Today %{x}<br>Flow: <b>%{y:.2f} CCF/h</b><extra></extra>",
            showlegend=False
        ),
        row=1, col=2
    )

    if has_anomaly:
        fig.add_hline(
            y=0.38,
            line_dash="dash",
            line_color="#B91C1C",
            annotation_text="Continuous Burn Baseline (~0.38 CCF/h)",
            annotation_position="top left",
            annotation_font=dict(color="#B91C1C", size=9.5),
            row=1, col=2
        )

    fig.update_layout(
        height=240,
        margin=dict(l=35, r=20, t=55, b=25),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    fig.update_xaxes(tickmode="array", tickvals=["00:00", "06:00", "12:00", "18:00", "23:00"], showgrid=False)
    fig.update_yaxes(title_text="Gas Flow (CCF/h)", gridcolor="#E2E8F0", showgrid=True, range=[0, 0.65])
    return fig


# =============================================================================
# 2. Main Streamlit Component Renderer
# =============================================================================

def render_home_pulse_tab(customer: Dict[str, Any], is_dual_fuel: bool = True) -> None:
    """
    Renders the complete Concept 7: HomePulse Continuous Safety Hub view.
    """
    comp_name = "Apex Power & Gas" if is_dual_fuel else "Apex Gas"
    gas_hotline = "1-800-634-3524" if is_dual_fuel else "1-800-344-4077"
    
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
        st.markdown("#### 📈 **24-Hour Comparative Flow & Rest Analysis**")
        st.caption("Side-by-side smart meter gas telemetry comparing normal cyclical rest intervals against continuous burn.")
        
        # 1. Plain-English Safety KPI Summary Pills (Idea 3)
        if leak_active:
            st.markdown("""
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(130px, 1fr)); gap:10px; margin-bottom:12px;">
                <div style="background:#FEF2F2; border:1.5px solid #FCA5A5; border-radius:8px; padding:10px 12px; text-align:center;">
                    <div style="font-size:11px; font-weight:700; color:#991B1B; text-transform:uppercase;">Appliance Rest Time</div>
                    <div style="font-size:18px; font-weight:800; color:#DC2626; margin:2px 0;">0 Minutes</div>
                    <div style="font-size:10.5px; color:#7F1D1D;">Normal: 12–16 hrs/day</div>
                </div>
                <div style="background:#FFFBEB; border:1.5px solid #FCD34D; border-radius:8px; padding:10px 12px; text-align:center;">
                    <div style="font-size:11px; font-weight:700; color:#92400E; text-transform:uppercase;">Continuous Burn Rate</div>
                    <div style="font-size:18px; font-weight:800; color:#B45309; margin:2px 0;">Low Flame (~0.38)</div>
                    <div style="font-size:10.5px; color:#78350F;">~1 burner left active</div>
                </div>
                <div style="background:#FEF2F2; border:1.5px solid #FCA5A5; border-radius:8px; padding:10px 12px; text-align:center;">
                    <div style="font-size:11px; font-weight:700; color:#991B1B; text-transform:uppercase;">Estimated Fuel Waste</div>
                    <div style="font-size:18px; font-weight:800; color:#DC2626; margin:2px 0;">+$18.40 / Day</div>
                    <div style="font-size:10.5px; color:#7F1D1D;">Accumulating bill shock</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(130px, 1fr)); gap:10px; margin-bottom:12px;">
                <div style="background:#F0FDF4; border:1.5px solid #86EFAC; border-radius:8px; padding:10px 12px; text-align:center;">
                    <div style="font-size:11px; font-weight:700; color:#166534; text-transform:uppercase;">Appliance Rest Time</div>
                    <div style="font-size:18px; font-weight:800; color:#15803D; margin:2px 0;">14.5 Hours</div>
                    <div style="font-size:10.5px; color:#14532D;">✓ Optimal Zero-Flow Rest</div>
                </div>
                <div style="background:#F0FDF4; border:1.5px solid #86EFAC; border-radius:8px; padding:10px 12px; text-align:center;">
                    <div style="font-size:11px; font-weight:700; color:#166534; text-transform:uppercase;">Cycling Pattern</div>
                    <div style="font-size:18px; font-weight:800; color:#15803D; margin:2px 0;">Normal Cycles</div>
                    <div style="font-size:10.5px; color:#14532D;">✓ On/Off Cooldowns Active</div>
                </div>
                <div style="background:#F0FDF4; border:1.5px solid #86EFAC; border-radius:8px; padding:10px 12px; text-align:center;">
                    <div style="font-size:11px; font-weight:700; color:#166534; text-transform:uppercase;">Fuel Waste</div>
                    <div style="font-size:18px; font-weight:800; color:#15803D; margin:2px 0;">$0.00 Waste</div>
                    <div style="font-size:10.5px; color:#14532D;">✓ Efficient Heat Retention</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. 24-Hour Visual Activity Ribbon (Idea 3)
        if leak_active:
            ribbon_blocks = []
            ribbon_blocks.append('<div style="background:#0284C7; border-radius:3px; height:20px;" title="Hour 00:00: Normal Heating"></div>')
            ribbon_blocks.append('<div style="background:#10B981; border-radius:3px; height:20px;" title="Hour 01:00: Cooldown Resting (0 Flow)"></div>')
            for h in range(2, 24):
                ribbon_blocks.append(f'<div style="background:#DC2626; border-radius:3px; height:20px;" title="Hour {h:02d}:00: ⚠️ Continuous Burn (~0.38 CCF/h)"></div>')
            blocks_html = "".join(ribbon_blocks)
            
            st.markdown(f"""
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; padding:10px 12px; margin-top:8px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                    <span style="font-size:11px; font-weight:700; color:#334155;">TODAY 24-HOUR ACTIVITY RIBBON:</span>
                    <span style="font-size:10.5px; font-weight:800; color:#DC2626;">🚨 22 CONSECUTIVE WARNING BLOCKS</span>
                </div>
                <div style="display:grid; grid-template-columns:repeat(24, 1fr); gap:3px;">
                    {blocks_html}
                </div>
                <div style="display:flex; justify-content:space-between; font-size:9.5px; color:#94A3B8; margin-top:4px;">
                    <span>Yesterday 2 PM</span>
                    <span>Yesterday 8 PM</span>
                    <span>Today 2 AM</span>
                    <span>Today 8 AM</span>
                    <span style="font-weight:700; color:#DC2626;">Now</span>
                </div>
                <div style="display:flex; justify-content:center; gap:14px; font-size:10.5px; margin-top:6px; padding-top:6px; border-top:1px solid #F1F5F9; color:#475569;">
                    <span style="display:flex; align-items:center; gap:4px;"><span style="width:8px; height:8px; background:#10B981; border-radius:2px; display:inline-block;"></span> Resting at 0 (Safe)</span>
                    <span style="display:flex; align-items:center; gap:4px;"><span style="width:8px; height:8px; background:#0284C7; border-radius:2px; display:inline-block;"></span> Heating Cycle (Normal)</span>
                    <span style="display:flex; align-items:center; gap:4px;"><span style="width:8px; height:8px; background:#DC2626; border-radius:2px; display:inline-block;"></span> ⚠️ Runaway Non-Stop Flow</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            ribbon_blocks = []
            for h in range(24):
                if h in [0, 1, 4, 5, 8, 9, 12, 13, 16, 17, 21, 22]:
                    ribbon_blocks.append(f'<div style="background:#0284C7; border-radius:3px; height:20px;" title="Hour {h:02d}:00: Normal Heating"></div>')
                else:
                    ribbon_blocks.append(f'<div style="background:#10B981; border-radius:3px; height:20px;" title="Hour {h:02d}:00: Cooldown Resting (0 Flow)"></div>')
            blocks_html = "".join(ribbon_blocks)
            
            st.markdown(f"""
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; padding:10px 12px; margin-top:8px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                    <span style="font-size:11px; font-weight:700; color:#334155;">TODAY 24-HOUR ACTIVITY RIBBON:</span>
                    <span style="font-size:10.5px; font-weight:800; color:#15803D;">✓ ALL 24 HOURS IN HEALTHY RHYTHM</span>
                </div>
                <div style="display:grid; grid-template-columns:repeat(24, 1fr); gap:3px;">
                    {blocks_html}
                </div>
                <div style="display:flex; justify-content:space-between; font-size:9.5px; color:#94A3B8; margin-top:4px;">
                    <span>12:00 AM</span>
                    <span>06:00 AM</span>
                    <span>12:00 PM</span>
                    <span>06:00 PM</span>
                    <span style="font-weight:700; color:#15803D;">Now</span>
                </div>
                <div style="display:flex; justify-content:center; gap:14px; font-size:10.5px; margin-top:6px; padding-top:6px; border-top:1px solid #F1F5F9; color:#475569;">
                    <span style="display:flex; align-items:center; gap:4px;"><span style="width:8px; height:8px; background:#10B981; border-radius:2px; display:inline-block;"></span> Resting at 0 (Safe)</span>
                    <span style="display:flex; align-items:center; gap:4px;"><span style="width:8px; height:8px; background:#0284C7; border-radius:2px; display:inline-block;"></span> Heating Cycle (Normal)</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # 3. Educational Context Cards
        st.markdown("""
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:10px; margin-bottom:12px;">
            <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:8px 12px; font-size:11px; color:#334155;">
                <b style="color:#059669;">✓ Why Healthy Gas Dips to Zero:</b><br>
                When indoor rooms reach thermostat temperature, the gas valve shuts completely (0 flow) until cooling down.
            </div>
            <div style="background:#FEF2F2; border:1px solid #FECACA; border-radius:8px; padding:8px 12px; font-size:11px; color:#7F1D1D;">
                <b style="color:#DC2626;">⚠️ Why Flatline Is an Alert:</b><br>
                22 hours without rest indicates continuous fuel escape (stuck water heater valve, space heater, or line micro-leak).
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 4. Optional Deep Dive Expander: Side-by-Side Hourly Comparison Graph (Idea 2)
        fig_flow = create_continuous_flow_chart(customer, has_anomaly=leak_active)
        with st.expander("📊 View Hourly Gas Flow Graph (Yesterday vs. Today Comparison)", expanded=False):
            st.caption("Visualizes 24-hour smart meter intervals comparing normal cyclical rest intervals against continuous non-stop burn.")
            st.plotly_chart(fig_flow, use_container_width=True, config={"displayModeBar": False})
        
        # 5. Toggle anomaly button for demo presentations
        if leak_active:
            if st.button("↺ Reset Demo: Simulate Normal Flow", key="btn_reset_leak", use_container_width=True):
                st.session_state["c7_continuous_leak_active"] = False
                st.session_state["c7_odor_triage_answer"] = None
                st.session_state["c7_emergency_dispatched"] = False
                st.rerun()
        else:
            if st.button("⚠️ Trigger 22-Hour Continuous Leak Anomaly", key="btn_trigger_leak", type="primary", use_container_width=True):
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
        
        if st.button("⚠️ YES – I Smell Gas (Rotten Egg / Sulfur)", key="btn_odor_yes", type="primary" if odor_answer == "yes" else "secondary", use_container_width=True):
            st.session_state["c7_odor_triage_answer"] = "yes"
            st.rerun()
        if st.button("✓ NO – No Odor Detected (Appliance Diagnostic)", key="btn_odor_no", type="secondary", use_container_width=True):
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
    st.caption("HomePulse™ Safety & Infrastructure Hub • Real-time AMI Telemetry & Asset Transparency.")
