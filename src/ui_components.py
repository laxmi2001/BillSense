"""
NiSource BillSense - Interactive Visual Components & Plotly Charts
Generates executive-ready, interactive Plotly visualizations:
1. Dual-Axis Consumption vs Outdoor Temperature (Independent Gas Therms, Electric kWh, or Stacked Cost)
2. Bill Decomposition Waterfall (itemizing weather surge vs base rate)
3. Neighborhood Peer Benchmarking distribution
4. 12-Month Levelized Budget Billing vs Volatile Seasonal Spikes
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from src.config import COLORS

def create_consumption_temperature_chart(
    telemetry: Dict[str, Any],
    forecast: Dict[str, Any],
    view_mode: str = "combined"
) -> go.Figure:
    """
    Creates a dual-axis interactive chart:
    - view_mode = "gas": Pure Gas Therms/CCF vs Outdoor Temp with 32°F Freezing line
    - view_mode = "electric": Pure Electric kWh vs Outdoor Temp
    - view_mode = "combined": Daily stacked energy cost ($) vs Outdoor Temp
    """
    df = telemetry["daily_df"].iloc[60:90].copy() # Current 30-day cycle
    df_hourly = telemetry["hourly_df"]
    customer = telemetry["customer"]
    company = customer["company"]
    
    # Split actual (days 1-16) and forecast (days 17-30)
    df_actual = df.iloc[0:16]
    df_forecast = df.iloc[16:30]
    cutoff_date = df_actual["display_date"].iloc[-1]
    
    fig = go.Figure()
    
    # -----------------------------------------------------------------
    # MODE 1: PURE GAS METER VIEW (Therms or CCF)
    # -----------------------------------------------------------------
    if view_mode == "gas":
        vol_unit = "Therms" if company == "NIPSCO" else "CCF"
        gas_m_id = customer.get("gas_meter_id", "GMTR-01")
        
        # 1. Actual Gas Usage
        fig.add_trace(go.Bar(
            x=df_actual["display_date"],
            y=df_actual["gas_volume"],
            name=f"Actual Gas Usage ({vol_unit})",
            marker=dict(
                color="#005A9C",
                line=dict(color="#003366", width=1)
            ),
            opacity=0.9,
            hovertemplate="<b>%{x}</b><br>Actual Gas: <b>%{y:.1f} " + vol_unit + "</b><extra></extra>"
        ))
        
        # 2. Projected Gas Usage
        fig.add_trace(go.Bar(
            x=df_forecast["display_date"],
            y=df_forecast["gas_volume"],
            name=f"Projected Gas Usage ({vol_unit})",
            marker=dict(
                color="#93C5FD",
                line=dict(color="#3B82F6", width=1.5)
            ),
            opacity=0.75,
            hovertemplate="<b>%{x}</b><br>Projected Gas: <b>%{y:.1f} " + vol_unit + "</b> (Forecast)<extra></extra>"
        ))
        
        # 3. Outdoor Temperature (Spline curve)
        fig.add_trace(go.Scatter(
            x=df["display_date"],
            y=df["avg_temp"],
            name="Outdoor Temp (°F)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#DC2626", width=2.8, shape="spline", smoothing=1.2),
            marker=dict(size=5, color="#DC2626", line=dict(color="#FFFFFF", width=1)),
            hovertemplate="<b>%{x}</b><br>🌡️ Avg Temp: <b>%{y:.1f}°F</b><extra></extra>"
        ))
        
        # 4. 32°F Freezing alert band
        fig.add_hrect(
            y0=-25.0,
            y1=32.0,
            yref="y2",
            fillcolor="rgba(59, 130, 246, 0.08)",
            layer="below",
            line=dict(color="#3B82F6", width=1, dash="dot"),
            annotation_text="❄️ Freezing Zone (< 32°F Heating Surge)",
            annotation_position="bottom right",
            annotation_font=dict(size=10.5, color="#1D4ED8")
        )
        
        chart_title = f"🔥 <b>Natural Gas Meter Telemetry ({gas_m_id}) vs. Ambient Temperature</b>"
        y_title = f"Gas Consumption ({vol_unit})"
        y_color = "#005A9C"

    # -----------------------------------------------------------------
    # MODE 2: PURE ELECTRIC METER VIEW (kWh)
    # -----------------------------------------------------------------
    elif view_mode == "electric":
        elec_m_id = customer.get("elec_meter_id", "EMTR-01")
        
        # 1. Actual Electric Usage
        fig.add_trace(go.Bar(
            x=df_actual["display_date"],
            y=df_actual["elec_kwh"],
            name="Actual Electric Usage (kWh)",
            marker=dict(
                color="#D97706",
                line=dict(color="#92400E", width=1)
            ),
            opacity=0.9,
            hovertemplate="<b>%{x}</b><br>Actual Electric: <b>%{y:.1f} kWh</b><extra></extra>"
        ))
        
        # 2. Projected Electric Usage
        fig.add_trace(go.Bar(
            x=df_forecast["display_date"],
            y=df_forecast["elec_kwh"],
            name="Projected Electric Usage (kWh)",
            marker=dict(
                color="#FDE68A",
                line=dict(color="#F59E0B", width=1.5)
            ),
            opacity=0.75,
            hovertemplate="<b>%{x}</b><br>Projected Electric: <b>%{y:.1f} kWh</b> (Forecast)<extra></extra>"
        ))
        
        # 3. Outdoor Temperature (Spline curve)
        fig.add_trace(go.Scatter(
            x=df["display_date"],
            y=df["avg_temp"],
            name="Outdoor Temp (°F)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#DC2626", width=2.8, shape="spline", smoothing=1.2),
            marker=dict(size=5, color="#DC2626", line=dict(color="#FFFFFF", width=1)),
            hovertemplate="<b>%{x}</b><br>🌡️ Avg Temp: <b>%{y:.1f}°F</b><extra></extra>"
        ))
        
        # Cooling Alert Band at 85°F
        fig.add_hrect(
            y0=85.0,
            y1=120.0,
            yref="y2",
            fillcolor="rgba(245, 158, 11, 0.10)",
            layer="below",
            line=dict(color="#F59E0B", width=1, dash="dot"),
            annotation_text="☀️ Cooling Alert (> 85°F AC Peak)",
            annotation_position="top right",
            annotation_font=dict(size=10.5, color="#B45309")
        )
        
        chart_title = f"⚡ <b>Electric Smart Meter Telemetry ({elec_m_id}) vs. Ambient Temperature</b>"
        y_title = "Electric Consumption (kWh)"
        y_color = "#D97706"

    # -----------------------------------------------------------------
    # MODE 3: CONSOLIDATED STATEMENT VIEW (Stacked Daily Cost $)
    # -----------------------------------------------------------------
    else:
        # Calculate daily gas and electric costs
        cycle_hourly = df_hourly[df_hourly["day_index"] >= 60]
        daily_gas_cost = cycle_hourly.groupby("day_index")["gas_cost"].sum().values
        daily_elec_cost = cycle_hourly.groupby("day_index")["elec_cost"].sum().values
        dates = df["display_date"].values
        
        # Gas cost bar
        fig.add_trace(go.Bar(
            x=dates,
            y=daily_gas_cost,
            name="Natural Gas Cost ($)",
            marker=dict(
                color="#005A9C",
                line=dict(color="#003366", width=0.8)
            ),
            opacity=0.9,
            hovertemplate="<b>%{x}</b><br>Gas Cost: <b>$%{y:.2f}</b><extra></extra>"
        ))
        
        # Electric cost bar (stacked)
        if "Electric" in customer["fuel_type"]:
            fig.add_trace(go.Bar(
                x=dates,
                y=daily_elec_cost,
                name="Electric Cost ($)",
                marker=dict(
                    color="#F59E0B",
                    line=dict(color="#D97706", width=0.8)
                ),
                opacity=0.9,
                hovertemplate="<b>%{x}</b><br>Electric Cost: <b>$%{y:.2f}</b><extra></extra>"
            ))
            
        # Outdoor Temperature (Spline curve)
        fig.add_trace(go.Scatter(
            x=dates,
            y=df["avg_temp"],
            name="Outdoor Temp (°F)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#DC2626", width=2.8, shape="spline", smoothing=1.2),
            marker=dict(size=5, color="#DC2626", line=dict(color="#FFFFFF", width=1)),
            hovertemplate="<b>%{x}</b><br>🌡️ Avg Temp: <b>%{y:.1f}°F</b><extra></extra>"
        ))
        
        # Thermal alert bands based on data
        min_temp = float(df["avg_temp"].min())
        max_temp = float(df["avg_temp"].max())
        if min_temp < 36.0:
            fig.add_hrect(
                y0=-25.0, y1=32.0,
                yref="y2",
                fillcolor="rgba(59, 130, 246, 0.08)",
                layer="below",
                line=dict(color="#3B82F6", width=1, dash="dot"),
                annotation_text="❄️ Freezing Zone (< 32°F Heating Surge)",
                annotation_position="bottom right",
                annotation_font=dict(size=10.5, color="#1D4ED8")
            )
        if max_temp > 82.0:
            fig.add_hrect(
                y0=85.0, y1=120.0,
                yref="y2",
                fillcolor="rgba(245, 158, 11, 0.10)",
                layer="below",
                line=dict(color="#F59E0B", width=1, dash="dot"),
                annotation_text="☀️ Heat Wave Zone (> 85°F)",
                annotation_position="top right",
                annotation_font=dict(size=10.5, color="#B45309")
            )
        
        chart_title = f"📑 <b>Consolidated Energy Cost ($) vs. Ambient Temperature</b> (Cycle Days 1–30)"
        y_title = "Daily Cost ($)"
        y_color = "#0A2540"

    # Mid-cycle Forecast Horizon vertical divider
    fig.add_vline(
        x=cutoff_date,
        line_width=1.5,
        line_dash="dash",
        line_color="#94A3B8"
    )
    fig.add_annotation(
        x=cutoff_date,
        y=1.06,
        yref="paper",
        text="📍 <b>Today</b> (Day 16 of 30)",
        showarrow=False,
        font=dict(size=11, color="#475569", family="system-ui, sans-serif"),
        xanchor="center"
    )

    # Layout update
    fig.update_layout(
        title=dict(
            text=chart_title,
            font=dict(size=16, color="#0A2540", family="system-ui, sans-serif")
        ),
        xaxis=dict(
            title=dict(text="Billing Cycle Timeline", font=dict(color="#475569")),
            tickangle=-45,
            gridcolor="#F1F5F9",
            zeroline=False
        ),
        yaxis=dict(
            title=dict(text=y_title, font=dict(color=y_color, size=13)),
            tickfont=dict(color=y_color),
            gridcolor="#F1F5F9",
            zeroline=False
        ),
        yaxis2=dict(
            title=dict(text="Outdoor Temperature (°F)", font=dict(color="#DC2626", size=13)),
            tickfont=dict(color="#DC2626"),
            overlaying="y",
            side="right",
            showgrid=False,
            zeroline=False
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            bgcolor="rgba(255, 255, 255, 0.85)",
            bordercolor="#E2E8F0",
            borderwidth=1
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#38BDF8"
        ),
        margin=dict(l=45, r=45, t=65, b=55),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        barmode="stack" if view_mode == "combined" else "group",
        height=410
    )
    
    return fig

def create_bill_decomposition_waterfall(forecast: Dict[str, Any], view_mode: str = "combined") -> go.Figure:
    """
    Creates an itemized waterfall chart showing how weather surge, baseload,
    and fixed rates build from Baseline Bill to Projected Bill.
    Supports: "combined", "gas", "electric"
    """
    if view_mode == "gas":
        baseline = forecast["gas_baseline_bill"]
        shock_d = forecast["gas_shock_dollars"]
        ratio = shock_d / max(0.1, forecast["shock_dollars"]) if forecast["shock_dollars"] > 0 else 1.0
        weather_surge = round(forecast["weather_dollar_share"] * min(1.0, max(0.0, ratio)), 2)
        other_variance = max(0.0, round(shock_d - weather_surge, 2))
        projected = forecast["gas_projected_bill"]
        title_text = "<b>Natural Gas Contract Cost Driver Decomposition</b>"
    elif view_mode == "electric":
        baseline = forecast["elec_baseline_bill"]
        shock_d = forecast["elec_shock_dollars"]
        ratio = shock_d / max(0.1, forecast["shock_dollars"]) if forecast["shock_dollars"] > 0 else 0.0
        weather_surge = round(forecast["weather_dollar_share"] * min(1.0, max(0.0, ratio)), 2)
        other_variance = max(0.0, round(shock_d - weather_surge, 2))
        projected = forecast["elec_projected_bill"]
        title_text = "<b>Electric Contract Cost Driver Decomposition</b>"
    else:  # combined
        baseline = forecast["baseline_bill"]
        weather_surge = forecast["weather_dollar_share"]
        other_variance = max(0.0, round(forecast["shock_dollars"] - weather_surge, 2))
        projected = forecast["projected_bill"]
        title_text = "<b>Consolidated Statement Cost Driver Decomposition</b>"
    
    x_labels = [
        "Normal Baseline",
        "Weather Shock Surge",
        "Baseload Variance",
        "Projected Statement"
    ]
    
    measures = ["absolute", "relative", "relative", "total"]
    
    # Format bar labels with +/- signs and bold values
    text_labels = [
        f"<b>${baseline:.2f}</b>",
        f"<b>+${weather_surge:.2f}</b>",
        f"<b>+${other_variance:.2f}</b>" if other_variance > 0 else f"${other_variance:.2f}",
        f"<b>${projected:.2f}</b>"
    ]
    
    fig = go.Figure(go.Waterfall(
        name="Cost Drivers",
        orientation="v",
        measure=measures,
        x=x_labels,
        textposition="outside",
        text=text_labels,
        textfont=dict(size=12, color="#0F172A", family="system-ui, sans-serif"),
        y=[baseline, weather_surge, other_variance, projected],
        connector={"line": {"color": "#64748B", "dash": "dot", "width": 1.5}},
        decreasing={"marker": {"color": "#10B981"}},
        increasing={"marker": {"color": "#EF4444"}},
        totals={"marker": {"color": "#004B87"}},
        hovertemplate="<b>%{x}</b><br>Impact: <b>%{text}</b><extra></extra>"
    ))
    
    total_spike = weather_surge + other_variance
    weather_pct = (weather_surge / max(0.1, total_spike)) * 100 if total_spike > 0 else 0
    if total_spike > 0:
        fig.add_annotation(
            xref="paper", yref="paper",
            x=0.48, y=0.95,
            text=f"⚡ <b>{weather_pct:.0f}%</b> of Bill Spike is Weather-Driven (External Factor)",
            showarrow=False,
            bgcolor="#FEF2F2",
            bordercolor="#FECACA",
            borderwidth=1,
            borderpad=6,
            font=dict(size=11, color="#DC2626", family="system-ui, sans-serif")
        )
    
    fig.update_layout(
        title=dict(
            text=title_text,
            font=dict(size=16, color="#0A2540", family="system-ui, sans-serif")
        ),
        showlegend=False,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        yaxis=dict(title="Bill Amount ($)", gridcolor="#F1F5F9", zeroline=False),
        xaxis=dict(gridcolor="#F1F5F9"),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#38BDF8"
        ),
        height=390,
        margin=dict(l=45, r=45, t=55, b=45)
    )
    
    return fig

def create_peer_comparison_chart(customer: Dict[str, Any], forecast: Dict[str, Any], view_mode: str = "combined") -> go.Figure:
    """
    Compares the customer's projected usage against similar neighborhood peers.
    """
    if view_mode == "gas":
        proj = forecast["gas_projected_bill"]
        base = forecast["gas_baseline_bill"]
        sub = "Natural Gas Heating"
    elif view_mode == "electric":
        proj = forecast["elec_projected_bill"]
        base = forecast["elec_baseline_bill"]
        sub = "Electric Usage"
    else:
        proj = forecast["projected_bill"]
        base = forecast["baseline_bill"]
        sub = "Consolidated Energy"
    
    efficient_peers = round(base * 0.82, 2)
    average_peers = round(base * 1.15, 2)
    high_peers = round(proj * 1.10, 2)
    
    diff_vs_avg = proj - average_peers
    diff_pct = (diff_vs_avg / max(1.0, average_peers)) * 100
    
    categories = [
        "Efficient / Energy Star",
        "Neighborhood Average",
        "<b>👉 Your Projected Bill</b>",
        "High-Usage Quartile"
    ]
    
    values = [efficient_peers, average_peers, proj, high_peers]
    colors = ["#10B981", "#60A5FA", "#EF4444", "#94A3B8"]
    border_colors = ["#059669", "#2563EB", "#B91C1C", "#64748B"]
    border_widths = [1, 1, 2.5, 1]
    
    text_labels = [
        f"<b>${efficient_peers:.2f}</b>",
        f"<b>${average_peers:.2f}</b>",
        f"<b>${proj:.2f}</b> ({'+' if diff_pct >= 0 else ''}{diff_pct:.0f}% vs Avg)",
        f"<b>${high_peers:.2f}</b>"
    ]
    
    fig = go.Figure(go.Bar(
        x=values,
        y=categories,
        orientation="h",
        marker=dict(
            color=colors,
            line=dict(color=border_colors, width=border_widths)
        ),
        text=text_labels,
        textposition="outside",
        textfont=dict(size=12, color="#0F172A", family="system-ui, sans-serif"),
        hovertemplate="<b>%{y}</b><br>Projected Cost: <b>$%{x:.2f}</b><extra></extra>"
    ))
    
    # Area Benchmark vertical reference line
    fig.add_vline(
        x=average_peers,
        line_width=1.5,
        line_dash="dot",
        line_color="#2563EB",
        annotation_text=f"Benchmark: ${average_peers:.2f}",
        annotation_position="bottom right",
        annotation_font=dict(size=10.5, color="#1D4ED8")
    )
    
    fig.update_layout(
        title=dict(
            text=f"<b>Neighborhood Peer Benchmark: {sub}</b> ({customer['zip']} Area)",
            font=dict(size=15, color="#0A2540", family="system-ui, sans-serif")
        ),
        xaxis=dict(title="Projected Monthly Bill ($)", gridcolor="#F1F5F9", zeroline=False),
        yaxis=dict(autorange="reversed"),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#38BDF8"
        ),
        height=310,
        margin=dict(l=45, r=45, t=50, b=45)
    )
    
    return fig

def create_annual_budget_comparison_chart(forecast: Dict[str, Any]) -> go.Figure:
    """
    Demonstrates 12-Month Levelized Budget Billing vs Volatile Seasonal Spikes.
    """
    baseline = forecast["baseline_bill"]
    spike = forecast["projected_bill"]
    levelized_installment = round(baseline * 1.05, 2)
    
    months = ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
    
    seasonal_bills = [
        round(baseline * 0.9, 1),
        round(baseline * 1.25, 1),
        round(spike, 1),             # Current spike month (Jan)
        round(spike * 0.92, 1),       # Feb cold
        round(baseline * 1.05, 1),
        round(baseline * 0.65, 1),
        round(baseline * 0.55, 1),
        round(baseline * 0.70, 1),
        round(baseline * 0.75, 1),
        round(baseline * 0.60, 1),
        round(baseline * 0.50, 1),
        round(baseline * 0.65, 1)
    ]
    
    levelized_line = [levelized_installment] * 12
    
    # Distinguish current shock month (Jan) from typical months
    bar_colors = ["#93C5FD"] * 12
    bar_borders = ["#60A5FA"] * 12
    bar_colors[2] = "#EF4444"    # Current Jan spike
    bar_borders[2] = "#B91C1C"
    bar_colors[3] = "#FCA5A5"    # Follow-on cold Feb
    bar_borders[3] = "#EF4444"
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=months,
        y=seasonal_bills,
        name="Volatile Standard Billing",
        marker=dict(
            color=bar_colors,
            line=dict(color=bar_borders, width=1.5)
        ),
        opacity=0.9,
        hovertemplate="<b>%{x}</b><br>Standard Seasonal Bill: <b>$%{y:.2f}</b><extra></extra>"
    ))
    
    fig.add_trace(go.Scatter(
        x=months,
        y=levelized_line,
        name=f"Levelized Budget Plan (${levelized_installment:.2f}/mo)",
        mode="lines+markers",
        line=dict(color="#004B87", width=3.5),
        marker=dict(size=8, color="#FFFFFF", line=dict(color="#004B87", width=2.5)),
        hovertemplate="<b>Levelized Budget Cap</b>: <b>$%{y:.2f}/mo</b><extra></extra>"
    ))
    
    # Arrow callout to Jan spike
    if spike > levelized_installment:
        savings = spike - levelized_installment
        fig.add_annotation(
            x="Jan",
            y=spike,
            text=f"⚠️ Uncapped Surge: <b>${spike:.2f}</b><br>Budget Cap Protects <b>${savings:.2f}</b> Shock",
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=1.5,
            arrowcolor="#DC2626",
            ax=45,
            ay=-40,
            bgcolor="#FEF2F2",
            bordercolor="#FECACA",
            borderwidth=1,
            borderpad=5,
            font=dict(size=11, color="#991B1B", family="system-ui, sans-serif")
        )
    
    fig.update_layout(
        title=dict(
            text="<b>12-Month Cashflow Smoothing</b>: Volatile Bills vs. Levelized Budget Plan",
            font=dict(size=15, color="#0A2540", family="system-ui, sans-serif")
        ),
        xaxis=dict(title="Billing Month", gridcolor="#F1F5F9"),
        yaxis=dict(title="Bill Amount ($)", gridcolor="#F1F5F9", zeroline=False),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            bgcolor="rgba(255, 255, 255, 0.85)",
            bordercolor="#E2E8F0",
            borderwidth=1
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#38BDF8"
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        height=340,
        margin=dict(l=45, r=45, t=55, b=45)
    )
    
    return fig


def create_dynamic_burn_rate_chart(
    forecast: Dict[str, Any],
    custom_budget_cap: Optional[float] = None
) -> go.Figure:
    """
    Creates an interactive 30-day cumulative spend trajectory chart:
    - Actual cumulative spend to date (Days 1 to eval_day)
    - Projected closing trajectory (Days eval_day to 30)
    - Normal baseline expected trajectory
    - Customer budget cap horizontal line (if set)
    - Breach annotations (first threshold cross date, budget cross date)
    """
    df_traj = forecast.get("daily_trajectory_df")
    eval_day = forecast.get("cycle_day_current", 16)
    baseline_total = forecast.get("baseline_bill", 250.0)
    projected_total = forecast.get("projected_bill", 330.0)
    is_alert = forecast.get("is_alert", False)
    first_threshold_breach_day = forecast.get("first_threshold_breach_day")
    first_budget_breach_day = forecast.get("first_budget_breach_day")
    actual_budget_cross_day = forecast.get("actual_budget_cross_day")
    
    cap = custom_budget_cap if custom_budget_cap is not None else forecast.get("custom_budget_cap")

    fig = go.Figure()

    if df_traj is None or len(df_traj) == 0:
        return fig

    df_actual = df_traj[df_traj["day"] <= eval_day]
    df_forecast = df_traj[df_traj["day"] >= eval_day]

    # 1. Normal Baseline Expected Trajectory (linear)
    fig.add_trace(go.Scatter(
        x=df_traj["display_date"],
        y=df_traj["baseline_burn"],
        mode="lines",
        line=dict(color="#94A3B8", width=2, dash="dot"),
        name=f"Historical Baseline (${baseline_total:.2f})",
        hovertemplate="<b>Normal Baseline Pace</b>: $%{y:.2f}<extra></extra>"
    ))

    # 2. Alert Threshold Pace Line (Visible in Hybrid, Velocity, and Mid-Cycle modes)
    alert_mode = forecast.get("alert_mode", "hybrid")
    shock_thresh = forecast.get("shock_threshold_pct", 25.0)
    
    if alert_mode != "custom_budget":
        threshold_burn = [round(b * (1.0 + shock_thresh / 100.0), 2) for b in df_traj["baseline_burn"]]
        threshold_closing_val = round(baseline_total * (1.0 + shock_thresh / 100.0), 2)
        fig.add_trace(go.Scatter(
            x=df_traj["display_date"],
            y=threshold_burn,
            mode="lines",
            line=dict(color="#F59E0B", width=2, dash="dash"),
            name=f"Threshold Limit (+{shock_thresh:.0f}% Pace: ${threshold_closing_val:.2f})",
            hovertemplate=f"<b>Threshold Limit (+{shock_thresh:.0f}%)</b>: $%{{y:.2f}}<extra></extra>"
        ))

    # 3. Actual Spend to Date (solid line + area fill)
    fig.add_trace(go.Scatter(
        x=df_actual["display_date"],
        y=df_actual["actual_cumulative_spend"],
        mode="lines+markers",
        line=dict(color="#004B87", width=3.5),
        marker=dict(size=6, color="#004B87"),
        fill="tozeroy",
        fillcolor="rgba(0, 75, 135, 0.08)",
        name=f"Actual Spend to Date (Day {eval_day})",
        hovertemplate="<b>Actual Cumulative Spend</b>: <b>$%{y:.2f}</b><br>Cycle Day %{text}<extra></extra>",
        text=df_actual["day"]
    ))

    # 4. Projected Closing Trajectory
    if len(df_forecast) > 0:
        actual_last_val = df_actual["actual_cumulative_spend"].iloc[-1]
        proj_steps = np.linspace(actual_last_val, projected_total, len(df_forecast))
        
        fig.add_trace(go.Scatter(
            x=df_forecast["display_date"],
            y=proj_steps,
            mode="lines+markers",
            line=dict(color="#DC2626" if is_alert else "#059669", width=3, dash="dash"),
            marker=dict(size=5, color="#DC2626" if is_alert else "#059669"),
            name=f"Projected Statement (${projected_total:.2f})",
            hovertemplate="<b>Projected Trajectory</b>: <b>$%{y:.2f}</b><br>Cycle Day %{text}<extra></extra>",
            text=df_forecast["day"]
        ))

    # 5. Customer Budget Cap Line (if set)
    if cap is not None and cap > 0:
        cap_color = "#E11D48" if projected_total > cap else "#10B981"
        fig.add_trace(go.Scatter(
            x=df_traj["display_date"],
            y=[cap] * len(df_traj),
            mode="lines",
            line=dict(color=cap_color, width=2.5, dash="dashdot"),
            name=f"Customer Budget Cap (${cap:.2f})",
            hovertemplate="<b>Personal Budget Cap</b>: <b>$%{y:.2f}</b><extra></extra>"
        ))

    # 6. Day Marker: Current Evaluation Day
    eval_date_label = df_actual["display_date"].iloc[-1] if len(df_actual) > 0 else f"Day {eval_day}"
    fig.add_vline(
        x=eval_date_label,
        line_width=2,
        line_dash="dash",
        line_color="#64748B"
    )
    fig.add_annotation(
        x=eval_date_label,
        y=1.02,
        yref="paper",
        text=f"Day {eval_day} Eval",
        showarrow=False,
        xanchor="right",
        font=dict(size=11, color="#475569", family="system-ui, sans-serif")
    )

    # 7. Callout Annotations
    if alert_mode != "custom_budget" and first_threshold_breach_day is not None and first_threshold_breach_day <= eval_day:
        breach_row = df_traj[df_traj["day"] == first_threshold_breach_day].iloc[0]
        fig.add_annotation(
            x=breach_row["display_date"],
            y=breach_row["actual_cumulative_spend"],
            text=f"🚨 <b>Threshold Crossed</b><br>Day {first_threshold_breach_day} (+{breach_row['variance_pct']}%)",
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=1.5,
            arrowcolor="#DC2626",
            ax=-35,
            ay=-40,
            bgcolor="#FEF2F2",
            bordercolor="#FECACA",
            borderwidth=1,
            borderpad=4,
            font=dict(size=10.5, color="#991B1B", family="system-ui, sans-serif")
        )

    if cap is not None and cap > 0 and actual_budget_cross_day is not None and actual_budget_cross_day <= eval_day:
        budget_row = df_traj[df_traj["day"] == actual_budget_cross_day].iloc[0]
        fig.add_annotation(
            x=budget_row["display_date"],
            y=cap,
            text=f"💵 <b>Budget Exceeded</b><br>Day {actual_budget_cross_day} (${budget_row['actual_cumulative_spend']:.2f})",
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=1.5,
            arrowcolor="#D97706",
            ax=35,
            ay=-35,
            bgcolor="#FFFBEB",
            bordercolor="#FDE68A",
            borderwidth=1,
            borderpad=4,
            font=dict(size=10.5, color="#B45309", family="system-ui, sans-serif")
        )

    mode_names = {
        "hybrid": f"Hybrid Staged (Threshold: +{shock_thresh:.0f}%)",
        "dynamic_threshold": f"Dynamic Velocity (Threshold: +{shock_thresh:.0f}%)",
        "mid_cycle": f"Statutory Mid-Cycle (Day 16 Review)",
        "custom_budget": f"Personal Budget Limit (${cap:.2f})" if (cap and cap > 0) else "Personal Budget Mode (No Cap)"
    }
    chart_subtitle = mode_names.get(alert_mode, f"Threshold: +{shock_thresh:.0f}%")

    fig.update_layout(
        title=dict(
            text=f"<b>30-Day Cumulative Spend vs. {chart_subtitle}</b> (Day {eval_day} of 30)",
            font=dict(size=14.5, color="#0A2540", family="system-ui, sans-serif")
        ),
        xaxis=dict(
            title="Cycle Day & Timeline",
            gridcolor="#F1F5F9",
            tickangle=-45,
            tickfont=dict(size=10.5)
        ),
        yaxis=dict(
            title="Cumulative Energy Spend ($)",
            gridcolor="#F1F5F9",
            zeroline=False
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            bgcolor="rgba(255, 255, 255, 0.9)",
            bordercolor="#E2E8F0",
            borderwidth=1,
            font=dict(size=11)
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#38BDF8"
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        height=360,
        margin=dict(l=45, r=45, t=60, b=45)
    )

    return fig

