"""
NiSource Customer Intelligence Suite – Concept 4: AccountHealth & Financial Guardian
Module: src/account_health.py

Implements autonomous delinquency mitigation, real-time account health scoring (0-100),
self-service payment cure arrangements (Plans A, B, C), and budget billing drift recalibration.
100% non-invasive, preserves existing Concept 3 code.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from src.config import COLORS
from src.suite_shared import (
    get_customer_payment_ledger,
    get_budget_drift_series
)

# =============================================================================
# 1. Account Health Scoring Engine
# =============================================================================

def calculate_account_health(
    customer: Dict[str, Any],
    cure_plan_active: bool = False,
    score_boost: int = 0
) -> Dict[str, Any]:
    """
    Computes real-time Account Health Score (0-100) based on arrears balance,
    payment history, and active payment arrangement protections.
    """
    past_due = float(customer.get("past_due", 0.0))
    is_delinquent = past_due > 0
    
    if not is_delinquent:
        # Healthy account baseline
        base_score = 92
        status_tier = "Optimal Standing"
        badge_color = "#059669" # Green
        disconnect_scheduled = False
        disrupt_days = None
        work_order_id = None
    else:
        # Delinquent account (e.g. Marcus Vance with $148.20 overdue yields exactly 58 initial score)
        # Base penalty proportional to balance
        penalty = min(35, int(past_due / 6.0))
        base_score = max(35, 74 - penalty)
        
        # Credit for prior 4 months on-time payments (+8)
        base_score += 8
        base_score = min(62, base_score) # Cap below 60 without cure plan
        
        if cure_plan_active:
            # Score restored by approved payment arrangement
            base_score = min(90, base_score + 30 + score_boost)
            status_tier = "Protected (Arrangement Active)"
            badge_color = "#059669" # Green
            disconnect_scheduled = False
            disrupt_days = None
            work_order_id = "WO-DISC-942109 (CANCELLED)"
        else:
            base_score = min(58, base_score)
            status_tier = "At Risk of Service Action"
            badge_color = "#DC2626" # Red
            disconnect_scheduled = True
            disrupt_days = 12
            work_order_id = "WO-DISC-942109"

    # Pre-calculated cure plans for delinquent balance
    cure_plans = generate_cure_plans(customer)

    return {
        "score": base_score,
        "status_tier": status_tier,
        "badge_color": badge_color,
        "past_due": past_due,
        "is_delinquent": is_delinquent,
        "cure_plan_active": cure_plan_active,
        "disconnect_scheduled": disconnect_scheduled,
        "disrupt_days": disrupt_days,
        "work_order_id": work_order_id,
        "cure_plans": cure_plans
    }


def generate_cure_plans(customer: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Evaluates utility credit guidelines and synthesizes 3 tailored self-cure plans.
    """
    past_due = float(customer.get("past_due", 148.20))
    company = customer.get("company", "NIPSCO")
    is_nipsco = company == "NIPSCO"
    
    # Plan A: 3-Month Split
    down_payment = min(50.0, round(past_due * 0.35, 2))
    remaining_balance = round(past_due - down_payment, 2)
    monthly_installment = round(remaining_balance / 2.0, 2)
    
    # Plan C: Program Name
    relief_program = "Indiana EAP & Hardship Hold" if is_nipsco else "Ohio PIPP Plus / HEAP Hold"
    
    return [
        {
            "id": "plan_a",
            "name": "Plan A: Flexible 3-Month Split Arrangement",
            "badge": "⭐ Most Popular",
            "down_payment": down_payment,
            "monthly_add_on": monthly_installment,
            "duration": "Down payment today + 2 monthly installments",
            "terms": f"Pay ${down_payment:.2f} today. Spread remaining ${remaining_balance:.2f} across your next 2 monthly bills (${monthly_installment:.2f}/mo). Zero late fees.",
            "button_label": f"Enroll in Plan A (Pay ${down_payment:.2f} Today)",
            "impact": "Cancels disconnection order immediately & extends payments."
        },
        {
            "id": "plan_b",
            "name": "Plan B: 14-Day Payday Grace Extension",
            "badge": "📅 100% Free Extension",
            "down_payment": 0.0,
            "monthly_add_on": 0.0,
            "duration": "14 Calendar Days",
            "terms": f"Shift your full ${past_due:.2f} payment deadline forward by 14 days to align with your next payroll deposit. Disconnect hold applied immediately.",
            "button_label": "Request 14-Day Payday Extension ($0 Today)",
            "impact": "Gives you 14 additional days with zero disconnect action."
        },
        {
            "id": "plan_c",
            "name": f"Plan C: {relief_program}",
            "badge": "🤝 Statutory Relief",
            "down_payment": 0.0,
            "monthly_add_on": 0.0,
            "duration": "30-Day Emergency Moratorium Hold",
            "terms": f"Apply for state energy grant assistance. Places an official 30-day statutory hold on service action while your application is reviewed.",
            "button_label": "Request 30-Day Emergency Relief Hold",
            "impact": "Protects home under utility crisis moratorium guidelines."
        }
    ]


# =============================================================================
# 2. Interactive Visualizations (Gauge & Budget Drift)
# =============================================================================

def create_account_health_gauge(
    score: int,
    status_tier: str,
    badge_color: str
) -> go.Figure:
    """
    Renders an executive radial health gauge (0-100) with color thresholds.
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={
            "suffix": " / 100",
            "font": {"size": 36, "color": "#0F172A", "family": "Inter, sans-serif"}
        },
        title={
            "text": f"<b>ACCOUNT HEALTH INDEX</b><br><span style='font-size:14px;color:{badge_color};font-weight:700;'>● {status_tier.upper()}</span>",
            "font": {"size": 15, "color": "#1E293B", "family": "Inter, sans-serif"}
        },
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#94A3B8"},
            "bar": {"color": badge_color, "thickness": 0.28},
            "bgcolor": "#F1F5F9",
            "borderwidth": 1,
            "bordercolor": "#CBD5E1",
            "steps": [
                {"range": [0, 59], "color": "#FEE2E2"},   # Soft Red (At Risk)
                {"range": [60, 84], "color": "#FEF3C7"},  # Soft Amber (Attention Needed)
                {"range": [85, 100], "color": "#D1FAE5"}  # Soft Green (Optimal)
            ],
            "threshold": {
                "line": {"color": "#0F172A", "width": 3},
                "thickness": 0.8,
                "value": score
            }
        }
    ))
    
    fig.update_layout(
        height=260,
        margin=dict(l=25, r=25, t=50, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#1F2937")
    )
    return fig


def create_budget_drift_chart(
    drift_df: pd.DataFrame,
    recalibrated_installment: float = 143.0
) -> go.Figure:
    """
    Visualizes 12-month actual heating usage vs. levelized monthly installments,
    highlighting cumulative drift and settlement month true-up balance.
    """
    months = drift_df["Month"]
    actuals = drift_df["Actual_Consumption_Cost"]
    baseline_budget = drift_df["Budget_Installment"].iloc[0]
    
    # Calculate recalibrated drift
    recalib_drift = []
    run_sum = 0.0
    for act in actuals:
        run_sum += (act - recalibrated_installment)
        recalib_drift.append(round(run_sum, 2))
        
    fig = go.Figure()
    
    # 1. Actual Monthly Usage Bars
    fig.add_trace(go.Bar(
        x=months,
        y=actuals,
        name="Actual Energy Consumption",
        marker=dict(color="#005A9C", opacity=0.75),
        hovertemplate="<b>%{x}</b>: Actual Usage: <b>$%{y:.2f}</b><extra></extra>"
    ))
    
    # 2. Baseline Budget Installment ($135)
    fig.add_trace(go.Scatter(
        x=months,
        y=[baseline_budget] * len(months),
        mode="lines",
        name=f"Current Installment (${baseline_budget:.0f}/mo)",
        line=dict(color="#DC2626", width=2.5, dash="dash"),
        hovertemplate="Current Budget: <b>$%{y:.2f}/mo</b><extra></extra>"
    ))
    
    # 3. Recalibrated Budget Installment
    fig.add_trace(go.Scatter(
        x=months,
        y=[recalibrated_installment] * len(months),
        mode="lines",
        name=f"Recalibrated (${recalibrated_installment:.0f}/mo)",
        line=dict(color="#059669", width=2.5),
        hovertemplate="Recalibrated Budget: <b>$%{y:.2f}/mo</b><extra></extra>"
    ))
    
    # 4. Baseline Cumulative Drift Curve (Secondary Axis)
    current_deficit = drift_df["Cumulative_Settlement_Drift"].iloc[-1]
    recalib_deficit = recalib_drift[-1]
    
    fig.add_trace(go.Scatter(
        x=months,
        y=drift_df["Cumulative_Settlement_Drift"],
        mode="lines+markers",
        name=f"Current Drift (${baseline_budget:.0f}/mo)",
        line=dict(color="#D97706", width=2, dash="dot"),
        marker=dict(size=5),
        yaxis="y2",
        hovertemplate="Current Drift (Unadjusted): <b>$%{y:+.2f}</b><extra></extra>"
    ))
    
    # 5. Recalibrated Cumulative Drift Curve (Secondary Axis)
    if abs(recalib_deficit) < 15:
        recalib_color = "#059669"
        annot_text = f"<b>✓ True-Up: $0.00 Balanced</b><br>(At ${recalibrated_installment:.0f}/mo)"
        annot_bg = "#DCFCE7"
        annot_border = "#16A34A"
        annot_font = "#15803D"
        arrow_color = "#16A34A"
    elif recalib_deficit > 0:
        recalib_color = "#DC2626"
        annot_text = f"<b>True-Up: +${recalib_deficit:.2f} Deficit</b><br>(At ${recalibrated_installment:.0f}/mo)"
        annot_bg = "#FEE2E2"
        annot_border = "#DC2626"
        annot_font = "#991B1B"
        arrow_color = "#DC2626"
    else:
        recalib_color = "#0284C7"
        annot_text = f"<b>True-Up: -${abs(recalib_deficit):.2f} Credit</b><br>(At ${recalibrated_installment:.0f}/mo)"
        annot_bg = "#E0F2FE"
        annot_border = "#0284C7"
        annot_font = "#0369A1"
        arrow_color = "#0284C7"

    fig.add_trace(go.Scatter(
        x=months,
        y=recalib_drift,
        mode="lines+markers",
        name=f"Recalibrated Drift (${recalibrated_installment:.0f}/mo)",
        line=dict(color=recalib_color, width=2.5),
        marker=dict(size=7),
        yaxis="y2",
        hovertemplate="Recalibrated Drift: <b>$%{y:+.2f}</b><extra></extra>"
    ))
    
    # Annotate settlement month for the recalibrated installment
    fig.add_annotation(
        x=months.iloc[-1],
        y=recalib_deficit,
        yref="y2",
        text=annot_text,
        showarrow=True,
        arrowhead=2,
        arrowcolor=arrow_color,
        arrowsize=1,
        arrowwidth=1.5,
        ax=-55,
        ay=-35 if recalib_deficit <= 0 else -40,
        bgcolor=annot_bg,
        bordercolor=annot_border,
        font=dict(size=11, color=annot_font)
    )
    
    fig.update_layout(
        height=320,
        margin=dict(l=45, r=50, t=30, b=30),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11)
        ),
        xaxis=dict(title=None, showgrid=False),
        yaxis=dict(
            title="Monthly Cost ($)",
            showgrid=True,
            gridcolor="#E2E8F0"
        ),
        yaxis2=dict(
            title="Cumulative Drift ($)",
            overlaying="y",
            side="right",
            showgrid=False
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    return fig


# =============================================================================
# 3. Main Streamlit Component Renderer
# =============================================================================

def render_account_health_tab(customer: Dict[str, Any], is_nipsco: bool) -> None:
    """
    Renders the complete Concept 4: NiSource AccountHealth & Financial Guardian view.
    """
    # Read session state
    cure_active = st.session_state.get("c4_active_plan") is not None
    score_boost = st.session_state.get("c4_health_score_boost", 0)
    
    # Calculate health metrics
    health = calculate_account_health(customer, cure_plan_active=cure_active, score_boost=score_boost)
    
    # -------------------------------------------------------------
    # 1. Top Emergency / Status Alert Banner
    # -------------------------------------------------------------
    if health["is_delinquent"] and not health["cure_plan_active"]:
        st.markdown(f"""
        <div style="background-color:#FEE2E2; border:2px solid #EF4444; border-radius:10px; padding:16px 20px; margin-bottom:20px;">
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
                <div>
                    <h3 style="margin:0; color:#991B1B; font-size:18px;">
                        🚨 Service Disruption Warning: Past-Due Balance ${health['past_due']:.2f}
                    </h3>
                    <p style="margin:6px 0 0 0; color:#7F1D1D; font-size:14px;">
                        Account has an unpaid balance due on <b>October 10, 2026</b>. 
                        Field meter shutoff work order <code>{health['work_order_id']}</code> is scheduled in 
                        <b>{health['disrupt_days']} calendar days</b>.
                    </p>
                </div>
                <div style="background:#FFFFFF; border:1px solid #DC2626; border-radius:8px; padding:8px 14px; text-align:right;">
                    <span style="font-size:12px; color:#6B7280; font-weight:600;">ACTIVE ACTION:</span><br>
                    <span style="font-size:14px; color:#DC2626; font-weight:800;">DISCONNECT NOTICE ISSUED</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    elif health["cure_plan_active"]:
        active_plan_id = st.session_state.get("c4_active_plan")
        plan_desc = "3-Month Split Arrangement" if active_plan_id == "plan_a" else ("14-Day Payday Extension" if active_plan_id == "plan_b" else "Emergency Relief Moratorium Hold")
        
        st.markdown(f"""
        <div style="background-color:#D1FAE5; border:2px solid #10B981; border-radius:10px; padding:16px 20px; margin-bottom:20px;">
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
                <div>
                    <h3 style="margin:0; color:#065F46; font-size:18px;">
                        ✅ Disconnection Protection Confirmed: {plan_desc}
                    </h3>
                    <p style="margin:6px 0 0 0; color:#047857; font-size:14px;">
                        Disconnection work order <code>WO-DISC-942109</code> has been <b>IMMEDIATELY CANCELLED</b>. 
                        Confirmation Agreement: <code>ARR-NI-2026-8819</code>. Your service remains active with zero late fees.
                    </p>
                </div>
                <div style="background:#FFFFFF; border:1px solid #059669; border-radius:8px; padding:8px 14px; text-align:right;">
                    <span style="font-size:12px; color:#6B7280; font-weight:600;">STATUS:</span><br>
                    <span style="font-size:14px; color:#059669; font-weight:800;">PROTECTION ACTIVE</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background-color:#ECFDF5; border:1.5px solid #10B981; border-radius:10px; padding:14px 20px; margin-bottom:20px;">
            <h3 style="margin:0; color:#065F46; font-size:16px;">
                ✅ Account in Optimal Standing: No Overdue Balances
            </h3>
            <p style="margin:4px 0 0 0; color:#047857; font-size:13px;">
                All recent cycles paid in full. AutoPay is active and energy usage is within standard thresholds.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. Main Row: Health Score Gauge (Left) & Payment Cures (Right)
    # -------------------------------------------------------------
    col_gauge, col_cure = st.columns([5, 7])
    
    with col_gauge:
        st.markdown("#### 🩺 **Real-Time Account Health Diagnostic**")
        st.caption("Dynamic score evaluated against utility credit rules, payment history, and shutoff moratorium guidelines.")
        
        fig_gauge = create_account_health_gauge(
            score=health["score"],
            status_tier=health["status_tier"],
            badge_color=health["badge_color"]
        )
        st.plotly_chart(fig_gauge, use_container_width=True, config={"displayModeBar": False})
        
        # Diagnostic Breakdown Metrics
        st.markdown("""
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:14px; margin-top:5px;">
            <div style="font-weight:700; color:#0F172A; margin-bottom:8px; font-size:13px;">HEALTH SCORE DRIVERS</div>
            <div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid #F1F5F9; font-size:13px;">
                <span style="color:#64748B;">6-Month Payment Reliability:</span>
                <span style="font-weight:600; color:#059669;">4 of 5 Cycles Paid On-Time</span>
            </div>
            <div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid #F1F5F9; font-size:13px;">
                <span style="color:#64748B;">Current Past-Due Balance:</span>
                <span style="font-weight:700; color:#DC2626;">${:.2f}</span>
            </div>
            <div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid #F1F5F9; font-size:13px;">
                <span style="color:#64748B;">Disconnection Moratorium Risk:</span>
                <span style="font-weight:600; color:#DC2626;">{}</span>
            </div>
            <div style="display:flex; justify-content:space-between; padding:4px 0; font-size:13px;">
                <span style="color:#64748B;">Active Payment Arrangement:</span>
                <span style="font-weight:600; color:#059669;">{}</span>
            </div>
        </div>
        """.format(
            health["past_due"],
            "Active Work Order Scheduled" if health["disconnect_scheduled"] else "No Action Scheduled",
            "Enrolled (Protection Locked)" if health["cure_plan_active"] else "None (Immediate Cure Eligible)"
        ), unsafe_allow_html=True)
        
        # Reset button for testing during live pitch
        if health["cure_plan_active"]:
            st.write("")
            if st.button("↺ Reset Demo: Test Delinquent State Again", key="c4_reset_btn", use_container_width=True):
                st.session_state["c4_active_plan"] = None
                st.session_state["c4_health_score_boost"] = 0
                st.rerun()

    with col_cure:
        st.markdown("#### ⚡ **Autonomous Payment Recovery Portal**")
        st.caption("Self-service utility payment solutions approved by NiSource credit policy. No call center agent required.")
        
        for plan in health["cure_plans"]:
            is_this_plan_active = st.session_state.get("c4_active_plan") == plan["id"]
            
            card_border = "#059669" if is_this_plan_active else "#E2E8F0"
            card_bg = "#F0FDF4" if is_this_plan_active else "#FFFFFF"
            
            st.markdown(f"""
            <div style="background:{card_bg}; border:1.5px solid {card_border}; border-radius:10px; padding:14px 18px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div style="font-weight:700; font-size:15px; color:#0F172A;">{plan['name']}</div>
                    <span style="background:#E0F2FE; color:#0369A1; font-size:11px; font-weight:700; padding:2px 8px; border-radius:6px;">{plan['badge']}</span>
                </div>
                <div style="font-size:13px; color:#334155; margin-top:6px; line-height:1.4;">
                    {plan['terms']}
                </div>
                <div style="font-size:12px; color:#059669; font-weight:600; margin-top:6px;">
                    ✓ {plan['impact']}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if is_this_plan_active:
                st.success(f"✓ Currently Enrolled in {plan['name']} (Agreement #ARR-NI-2026-8819)")
            else:
                if st.button(plan["button_label"], key=f"btn_{plan['id']}", use_container_width=True):
                    st.session_state["c4_active_plan"] = plan["id"]
                    st.session_state["c4_health_score_boost"] = 30
                    st.toast(f"Enrolled in {plan['name']}! Disconnect cancelled.", icon="🎉")
                    st.rerun()

    st.markdown("---")
    
    # -------------------------------------------------------------
    # 3. Budget Billing Drift Predictor & Recalibration
    # -------------------------------------------------------------
    st.markdown("### 📊 **Budget Billing Drift Predictor & 1-Click Recalibration**")
    st.caption("Continuously monitors actual winter/summer consumption against equal payment installments to prevent annual 'settlement month' true-up shock.")
    
    drift_df = get_budget_drift_series(customer)
    current_deficit = drift_df["Cumulative_Settlement_Drift"].iloc[-1]
    
    drift_col1, drift_col2 = st.columns([8, 4])
    
    with drift_col2:
        st.markdown("#### 🎯 **Recalibration Controls**")
        st.markdown(f"""
        <div style="background:#FFFBEB; border:1px solid #F59E0B; border-radius:8px; padding:12px; font-size:13px; color:#92400E; margin-bottom:12px;">
            ⚠️ <b>Projected True-Up Deficit: +${current_deficit:.2f}</b><br>
            Your current installment of <b>$135.00/mo</b> is tracking <b>$8.00/mo lower</b> than actual winter usage. Adjusting now eliminates a sudden surprise at annual settlement.
        </div>
        """, unsafe_allow_html=True)
        
        slider_val = st.slider(
            "Test Recalibrated Monthly Installment ($/mo):",
            min_value=125.0,
            max_value=165.0,
            value=float(st.session_state.get("c4_budget_slider_val", 143.0)),
            step=1.0,
            format="$%.2f",
            key="c4_budget_slider"
        )
        st.session_state["c4_budget_slider_val"] = slider_val
        
        # Calculate new projected deficit
        new_annual_total = slider_val * 12
        actual_annual_total = drift_df["Actual_Consumption_Cost"].sum()
        new_deficit = actual_annual_total - new_annual_total
        
        if abs(new_deficit) < 15:
            deficit_color = "#059669"
            deficit_str = "$0.00 (Balanced)"
            deficit_sub = "✓ Fully Balanced True-Up ($0.00 surprise)"
        elif new_deficit > 0:
            deficit_color = "#DC2626"
            deficit_str = f"+${new_deficit:.2f} Deficit"
            deficit_sub = "Adjustment needed to balance"
        else:
            deficit_color = "#0284C7"
            deficit_str = f"-${abs(new_deficit):.2f} Surplus Credit"
            deficit_sub = "Overpaying into account credit"
            
        st.markdown(f"""
        <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:12px; margin-bottom:12px;">
            <div style="font-size:12px; color:#64748B;">Recalibrated Settlement Balance:</div>
            <div style="font-size:20px; font-weight:800; color:{deficit_color};">
                {deficit_str}
            </div>
            <div style="font-size:11px; color:#64748B;">
                {deficit_sub}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        btn_label = f"Apply New Budget Installment (${slider_val:.0f}/mo)"
        if st.button(btn_label, key="btn_apply_recalib", use_container_width=True):
            st.session_state["c4_budget_applied_val"] = slider_val
            st.toast(f"Monthly Budget Installment updated to ${slider_val:.2f}! Settlement drift resolved.", icon="✅")
            
        if "c4_budget_applied_val" in st.session_state:
            applied = st.session_state["c4_budget_applied_val"]
            st.success(f"✓ Active Plan: Locked at ${applied:.2f}/mo (No settlement shock)")
            
    with drift_col1:
        fig_drift = create_budget_drift_chart(drift_df, recalibrated_installment=slider_val)
        st.plotly_chart(fig_drift, use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")

    # -------------------------------------------------------------
    # 4. Verified Customer Payment Ledger History
    # -------------------------------------------------------------
    with st.expander("📜 **View 6-Month Account Statement & Payment History Ledger**", expanded=False):
        ledger = get_customer_payment_ledger(customer)
        df_ledger = pd.DataFrame(ledger)
        st.dataframe(
            df_ledger[[
                "cycle_desc",
                "statement_date",
                "due_date",
                "amount_billed",
                "amount_paid",
                "balance_remaining",
                "status",
                "payment_method"
            ]].rename(columns={
                "cycle_desc": "Billing Cycle",
                "statement_date": "Statement Date",
                "due_date": "Due Date",
                "amount_billed": "Billed ($)",
                "amount_paid": "Paid ($)",
                "balance_remaining": "Balance ($)",
                "status": "Payment Status",
                "payment_method": "Method / Channel"
            }),
            use_container_width=True,
            hide_index=True
        )
