"""
NiSource Customer Intelligence Suite – Concept 6: SmartConnect & Moving Concierge
Module: src/moving_concierge.py

Implements seamless service move transitions, 5-stage activation tracking,
interactive in-home gas relight safety checklist with photo verification,
and live technician ETA tracking with dynamic route swap rescheduling.
100% non-invasive, preserves existing Concept 3, 4, and 5 code.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.config import COLORS
from src.suite_shared import (
    ACTIVATION_STAGES,
    SAFETY_CHECKLIST_DEFAULTS,
    TECHNICIAN_DISPATCH_INFO
)

# =============================================================================
# 1. Visual Route & Territory Map Helper
# =============================================================================

def create_technician_route_map(is_nipsco: bool) -> go.Figure:
    """
    Renders an interactive route map showing service technician en-route
    to the customer's move-in residence with prior completed stops.
    """
    if is_nipsco:
        # Gary / Merrillville, IN coordinates
        lats = [41.5300, 41.5550, 41.5934]
        lons = [-87.3300, -87.3500, -87.3464]
        stop_names = [
            "Stop 1: Broadmoor Ave (Completed)",
            "Stop 2: 53rd Ave (In Progress - 2 Stops Away)",
            "Destination: 742 Evergreen Terrace (Your Residence - ETA 20 min)"
        ]
        center_lat, center_lon = 41.56, -87.34
        city_name = "Gary / Merrillville, IN"
    else:
        # Columbus, OH coordinates
        lats = [39.9400, 39.9650, 39.9820]
        lons = [-83.0200, -83.0050, -82.9900]
        stop_names = [
            "Stop 1: German Village (Completed)",
            "Stop 2: Short North (In Progress - 2 Stops Away)",
            "Destination: 742 Evergreen Terrace (Your Residence - ETA 20 min)"
        ]
        center_lat, center_lon = 39.96, -83.00
        city_name = "Columbus, OH"

    fig = go.Figure()

    # Route line connecting stops
    fig.add_trace(go.Scatter(
        x=lons,
        y=lats,
        mode="lines",
        line=dict(color="#005A9C", width=3, dash="dot"),
        name="Technician Service Route",
        hoverinfo="none"
    ))

    # Prior stops marker
    fig.add_trace(go.Scatter(
        x=lons[:2],
        y=lats[:2],
        mode="markers+text",
        marker=dict(size=14, color=["#10B981", "#F59E0B"]),
        text=["✓ Stop 1", "📍 Tech Current Location"],
        textposition="top right",
        name="En-Route Stops",
        hovertext=stop_names[:2],
        hoverinfo="text"
    ))

    # Customer residence destination marker
    fig.add_trace(go.Scatter(
        x=[lons[2]],
        y=[lats[2]],
        mode="markers+text",
        marker=dict(size=18, color="#DC2626", symbol="star"),
        text=["🏠 Your Residence"],
        textposition="bottom right",
        name="Your Residence",
        hovertext=[stop_names[2]],
        hoverinfo="text"
    ))

    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        paper_bgcolor="#F8FAFC",
        plot_bgcolor="#F8FAFC",
        showlegend=False,
        annotations=[
            dict(
                x=0.02,
                y=0.95,
                xref="paper",
                yref="paper",
                text=f"<b>GPS Live Telemetry • {city_name}</b>",
                showarrow=False,
                font=dict(size=12, color="#0F172A")
            )
        ]
    )
    return fig


# =============================================================================
# 2. Main Streamlit Component Renderer
# =============================================================================

def render_moving_concierge_tab(customer: Dict[str, Any], is_nipsco: bool) -> None:
    """
    Renders the complete Concept 6: NiSource SmartConnect & Moving Concierge view.
    """
    company_name = "NIPSCO" if is_nipsco else "Columbia Gas of Ohio"
    
    # State values
    checklist_state = st.session_state.get("c6_checklist", {item["id"]: item["checked"] for item in SAFETY_CHECKLIST_DEFAULTS})
    photo_verified = st.session_state.get("c6_photo_verified", False)
    current_stage = st.session_state.get("c6_current_stage", 3)
    rescheduled = st.session_state.get("c6_rescheduled", False)
    
    # -------------------------------------------------------------
    # 1. Service Move Header Callout
    # -------------------------------------------------------------
    st.markdown("""
    <div style="background-color:#FFFBEB; border:1.5px solid #F59E0B; border-radius:10px; padding:16px 20px; margin-bottom:20px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <h3 style="margin:0; color:#92400E; font-size:18px;">
                    🚚 SmartConnect™ Move-In Status: 742 Evergreen Terrace
                </h3>
                <p style="margin:4px 0 0 0; color:#B45309; font-size:13px;">
                    Natural gas service activation requires mandatory in-home appliance inspection and relighting safety certification.
                </p>
            </div>
            <span style="background:#FEF3C7; color:#92400E; font-size:12px; font-weight:700; padding:4px 12px; border-radius:6px; border:1px solid #FCD34D;">
                ORDER #NI-MOVE-2026-742
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. 5-Stage Visual Activation Stepper
    # -------------------------------------------------------------
    st.markdown("#### 📍 **Service Activation Milestone Progress**")
    
    stage_cols = st.columns(5)
    for i, stg in enumerate(ACTIVATION_STAGES):
        s_num = stg["stage_num"]
        
        if s_num < current_stage:
            badge_icon = "✓"
            badge_bg = "#10B981" # Green
            badge_text = "COMPLETED"
            card_border = "#10B981"
            card_bg = "#ECFDF5"
        elif s_num == current_stage:
            badge_icon = "📍"
            badge_bg = "#F59E0B" # Amber
            badge_text = "ACTIVE MILESTONE"
            card_border = "#F59E0B"
            card_bg = "#FFFBEB"
        else:
            badge_icon = "⏳"
            badge_bg = "#94A3B8" # Gray
            badge_text = "PENDING"
            card_border = "#E2E8F0"
            card_bg = "#FFFFFF"

        with stage_cols[i]:
            st.markdown(f"""
            <div style="background:{card_bg}; border:1.5px solid {card_border}; border-radius:8px; padding:12px 10px; min-height:140px; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
                        <span style="font-size:12px; font-weight:800; color:#0F172A;">STAGE {s_num}</span>
                        <span style="background:{badge_bg}; color:#FFFFFF; font-size:10px; font-weight:700; padding:1px 6px; border-radius:4px;">{badge_icon}</span>
                    </div>
                    <div style="font-weight:700; font-size:13px; color:#1E293B; line-height:1.2; margin-bottom:4px;">{stg['title']}</div>
                    <div style="font-size:11px; color:#64748B; line-height:1.3;">{stg['desc']}</div>
                </div>
                <div style="font-size:10px; font-weight:600; color:{badge_bg}; margin-top:8px;">{stg['timestamp']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # -------------------------------------------------------------
    # 3. Two-Column Main Section: Safety Checklist (Left) & Live Dispatch (Right)
    # -------------------------------------------------------------
    col_prep, col_dispatch = st.columns([5.5, 6.5])
    
    with col_prep:
        st.markdown("#### 🛡️ **In-Home Gas Relight Safety Checklist**")
        st.caption("Utilities code requires specific physical access conditions to avoid aborted truck rolls ($150 dry runs).")
        
        # Calculate completion percentage
        total_items = len(SAFETY_CHECKLIST_DEFAULTS)
        checked_count = sum(1 for item in SAFETY_CHECKLIST_DEFAULTS if checklist_state.get(item["id"], False))
        if photo_verified:
            checked_count = min(total_items, checked_count + 1)
        progress_pct = int((checked_count / total_items) * 100)
        
        st.progress(progress_pct / 100.0, text=f"**Move-In Readiness: {progress_pct}% Completed**")
        
        # Interactive checklist toggles
        chk_adult = st.checkbox(
            "Adult age 18+ present inside home during the appointment (Mandatory Safety Rule)",
            value=checklist_state.get("chk_adult", True),
            key="c6_chk_adult"
        )
        checklist_state["chk_adult"] = chk_adult
        
        chk_pets = st.checkbox(
            "Domestic pets secured in closed room / crate",
            value=checklist_state.get("chk_pets", True),
            key="c6_chk_pets"
        )
        checklist_state["chk_pets"] = chk_pets

        chk_water_power = st.checkbox(
            "Municipal water and electric power active at new residence",
            value=checklist_state.get("chk_water_power", True),
            key="c6_chk_water_power"
        )
        checklist_state["chk_water_power"] = chk_water_power
        
        st.session_state["c6_checklist"] = checklist_state
        
        st.markdown("""
        <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:12px; margin-top:10px;">
            <div style="font-size:13px; font-weight:700; color:#0F172A; margin-bottom:4px;">
                📸 Basement Furnace Access Verification (AI Photo Check)
            </div>
            <div style="font-size:12px; color:#475569; margin-bottom:8px;">
                Clear 3-foot walking path to furnace & water heater must be verified to prevent technician rescheduling.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if not photo_verified:
            if st.button("📷 Simulate Photo Upload: Basement Furnace Clear Path", key="btn_upload_furnace", use_container_width=True):
                st.session_state["c6_photo_verified"] = True
                st.toast("AI Computer Vision confirmed 36-inch clearance! Inspection ready.", icon="✅")
                st.rerun()
        else:
            st.success("✓ AI Photo Verification PASSED: 36-inch perimeter confirmed clear of moving boxes.")
            if st.button("↺ Retake Photo", key="btn_retake_photo"):
                st.session_state["c6_photo_verified"] = False
                st.rerun()

    with col_dispatch:
        st.markdown("#### 🚐 **Day-of-Service Live Technician ETA & Route Tracking**")
        st.caption("Live GPS location of assigned NiSource field technician. Dynamic reschedule eliminates missed appointments.")
        
        disp = TECHNICIAN_DISPATCH_INFO
        
        # Technician Dispatch Card
        st.markdown(f"""
        <div style="background:#FFFFFF; border:1.5px solid #005A9C; border-radius:10px; padding:14px 18px; margin-bottom:12px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-weight:800; font-size:15px; color:#004B87;">{disp['tech_name']}</div>
                    <div style="font-size:12px; color:#64748B;">{disp['title']} • {disp['vehicle_id']}</div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:11px; font-weight:600; color:#64748B;">ESTIMATED ARRIVAL:</div>
                    <div style="font-size:18px; font-weight:800; color:#059669;">~{disp['eta_minutes']} Minutes</div>
                </div>
            </div>
            <div style="margin-top:10px; padding-top:8px; border-top:1px solid #F1F5F9; font-size:12px; color:#334155; display:flex; justify-content:space-between;">
                <span>📍 Current Route: <b>{disp['stops_away']} stops away</b></span>
                <span>📞 Dispatch Contact: <b>{disp['contact_phone']}</b></span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Live interactive route map
        fig_map = create_technician_route_map(is_nipsco)
        st.plotly_chart(fig_map, use_container_width=True, config={"displayModeBar": False})
        
        # Dynamic Route Reschedule & Swap
        st.markdown("##### ⏱️ **Movers Delayed? 1-Click Route Slot Swap**")
        if not rescheduled:
            st.caption("Swap time slots with another customer on Dave's route today with zero penalty fee:")
            slot_choice = st.selectbox(
                "Select Alternative Arrival Window:",
                options=disp["reschedule_options"],
                index=0,
                key="c6_slot_select"
            )
            if st.button("Confirm 1-Click Route Swap to Afternoon Slot", key="btn_confirm_swap", use_container_width=True):
                st.session_state["c6_rescheduled"] = True
                st.session_state["c6_rescheduled_slot"] = slot_choice
                st.toast(f"Route swapped! Updated to {slot_choice}", icon="🚚")
                st.rerun()
        else:
            chosen_slot = st.session_state.get("c6_rescheduled_slot", disp["reschedule_options"][0])
            st.success(f"✓ Appointment Successfully Swapped: {chosen_slot} (Dispatch Ref #SWAP-4410)")
            if st.button("↺ Reset Route Swap Demo", key="btn_reset_swap"):
                st.session_state["c6_rescheduled"] = False
                st.rerun()

    st.markdown("---")
    st.caption("NiSource SmartConnect™ Moving Concierge • Operating under Columbia Gas & NIPSCO In-Home Safety Inspection Protocol.")
