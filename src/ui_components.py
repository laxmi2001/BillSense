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
from typing import Dict, Any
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
            marker_color="#005A9C",
            opacity=0.85,
            hovertemplate="<b>%{x}</b><br>Actual Gas: %{y} " + vol_unit + "<extra></extra>"
        ))
        
        # 2. Projected Gas Usage
        fig.add_trace(go.Bar(
            x=df_forecast["display_date"],
            y=df_forecast["gas_volume"],
            name=f"Projected Gas Usage ({vol_unit})",
            marker_color="#93C5FD",
            opacity=0.65,
            hovertemplate="<b>%{x}</b><br>Projected Gas: %{y} " + vol_unit + "<extra></extra>"
        ))
        
        # 3. Outdoor Temperature
        fig.add_trace(go.Scatter(
            x=df["display_date"],
            y=df["avg_temp"],
            name="Outdoor Temp (°F)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#DC2626", width=2.5),
            marker=dict(size=5),
            hovertemplate="<b>%{x}</b><br>Avg Temperature: %{y}°F<extra></extra>"
        ))
        
        # 4. 32°F Freezing threshold
        fig.add_shape(
            type="line",
            xref="paper",
            yref="y2",
            x0=0,
            x1=1,
            y0=32.0,
            y1=32.0,
            line=dict(dash="dot", color="#EF4444", width=1.5)
        )
        fig.add_annotation(
            xref="paper",
            yref="y2",
            x=0.98,
            y=32.0,
            text="32°F Freezing Threshold",
            showarrow=False,
            font=dict(color="#EF4444", size=11),
            xanchor="right",
            yanchor="bottom"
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
            marker_color="#D97706",
            opacity=0.85,
            hovertemplate="<b>%{x}</b><br>Actual Electric: %{y} kWh<extra></extra>"
        ))
        
        # 2. Projected Electric Usage
        fig.add_trace(go.Bar(
            x=df_forecast["display_date"],
            y=df_forecast["elec_kwh"],
            name="Projected Electric Usage (kWh)",
            marker_color="#FDE68A",
            opacity=0.65,
            hovertemplate="<b>%{x}</b><br>Projected Electric: %{y} kWh<extra></extra>"
        ))
        
        # 3. Outdoor Temperature
        fig.add_trace(go.Scatter(
            x=df["display_date"],
            y=df["avg_temp"],
            name="Outdoor Temp (°F)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#DC2626", width=2.5),
            marker=dict(size=5),
            hovertemplate="<b>%{x}</b><br>Avg Temperature: %{y}°F<extra></extra>"
        ))
        
        # Heat reference line at 85°F
        fig.add_shape(
            type="line",
            xref="paper",
            yref="y2",
            x0=0,
            x1=1,
            y0=85.0,
            y1=85.0,
            line=dict(dash="dot", color="#F59E0B", width=1.5)
        )
        fig.add_annotation(
            xref="paper",
            yref="y2",
            x=0.98,
            y=85.0,
            text="85°F Cooling Threshold",
            showarrow=False,
            font=dict(color="#F59E0B", size=11),
            xanchor="right",
            yanchor="bottom"
        )
        
        chart_title = f"⚡ <b>Electric Smart Meter Telemetry ({elec_m_id}) vs. Ambient Temperature</b>"
        y_title = "Electric Consumption (kWh)"
        y_color = "#D97706"

    # -----------------------------------------------------------------
    # MODE 3: CONSOLIDATED STATEMENT VIEW (Stacked Daily Cost $)
    # -----------------------------------------------------------------
    else:
        # Calculate daily gas and electric costs
        # Sum hourly costs for each day in current cycle (days 60 to 89)
        cycle_hourly = df_hourly[df_hourly["day_index"] >= 60]
        daily_gas_cost = cycle_hourly.groupby("day_index")["gas_cost"].sum().values
        daily_elec_cost = cycle_hourly.groupby("day_index")["elec_cost"].sum().values
        dates = df["display_date"].values
        
        # Gas cost bar
        fig.add_trace(go.Bar(
            x=dates,
            y=daily_gas_cost,
            name="Natural Gas Cost ($)",
            marker_color="#005A9C",
            hovertemplate="<b>%{x}</b><br>Gas Cost: $%{y:.2f}<extra></extra>"
        ))
        
        # Electric cost bar (stacked)
        if "Electric" in customer["fuel_type"]:
            fig.add_trace(go.Bar(
                x=dates,
                y=daily_elec_cost,
                name="Electric Cost ($)",
                marker_color="#F59E0B",
                hovertemplate="<b>%{x}</b><br>Electric Cost: $%{y:.2f}<extra></extra>"
            ))
            
        # Outdoor Temperature
        fig.add_trace(go.Scatter(
            x=dates,
            y=df["avg_temp"],
            name="Outdoor Temp (°F)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#DC2626", width=2.5),
            marker=dict(size=5),
            hovertemplate="<b>%{x}</b><br>Avg Temperature: %{y}°F<extra></extra>"
        ))
        
        chart_title = f"📑 <b>Consolidated Energy Cost ($) vs. Ambient Temperature</b> (Cycle Days 1–30)"
        y_title = "Daily Cost ($)"
        y_color = "#0A2540"

    # Layout update
    fig.update_layout(
        title=dict(
            text=chart_title,
            font=dict(size=16, color="#0A2540")
        ),
        xaxis=dict(title="Billing Cycle Timeline", tickangle=-45),
        yaxis=dict(
            title=dict(text=y_title, font=dict(color=y_color)),
            tickfont=dict(color=y_color),
            gridcolor="#F3F4F6"
        ),
        yaxis2=dict(
            title=dict(text="Outdoor Temperature (°F)", font=dict(color="#DC2626")),
            tickfont=dict(color="#DC2626"),
            overlaying="y",
            side="right",
            showgrid=False
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=60, b=50),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        barmode="stack" if view_mode == "combined" else "group",
        height=400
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
    
    y_values = [
        baseline,
        weather_surge,
        other_variance,
        projected
    ]
    
    measures = ["absolute", "relative", "relative", "total"]
    
    fig = go.Figure(go.Waterfall(
        name="Variance Decomposition",
        orientation="v",
        measure=measures,
        x=x_labels,
        textposition="outside",
        text=[f"${v:.2f}" for v in y_values],
        y=[baseline, weather_surge, other_variance, projected],
        connector={"line": {"color": "#9CA3AF", "dash": "dot"}},
        decreasing={"marker": {"color": "#10B981"}},
        increasing={"marker": {"color": "#EF4444"}},
        totals={"marker": {"color": "#004B87"}}
    ))
    
    fig.update_layout(
        title=dict(
            text=title_text,
            font=dict(size=16, color="#0A2540")
        ),
        showlegend=False,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        yaxis=dict(title="Bill Amount ($)", gridcolor="#F3F4F6"),
        height=380,
        margin=dict(l=40, r=40, t=50, b=40)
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
    
    categories = [
        "Energy Star Homes",
        "Neighborhood Average",
        "Your Projected Bill",
        "High-Usage Homes"
    ]
    
    values = [efficient_peers, average_peers, proj, high_peers]
    colors = ["#10B981", "#3B82F6", "#EF4444", "#9CA3AF"]
    
    fig = go.Figure(go.Bar(
        x=values,
        y=categories,
        orientation="h",
        marker=dict(color=colors),
        text=[f"${v:.2f}" for v in values],
        textposition="outside"
    ))
    
    fig.update_layout(
        title=dict(
            text=f"<b>Neighborhood Peer Benchmark: {sub}</b> ({customer['zip']} Area)",
            font=dict(size=15, color="#0A2540")
        ),
        xaxis=dict(title="Projected Monthly Bill ($)", gridcolor="#F3F4F6"),
        yaxis=dict(autorange="reversed"),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        height=300,
        margin=dict(l=40, r=40, t=50, b=40)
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
    
    # Volatile standard billing (winter heating spikes up, summer electric mild or summer heat)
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
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=months,
        y=seasonal_bills,
        name="Volatile Standard Billing",
        marker_color="#F87171",
        opacity=0.75,
        hovertemplate="<b>%{x}</b>: $%{y:.2f}<extra></extra>"
    ))
    
    fig.add_trace(go.Scatter(
        x=months,
        y=levelized_line,
        name=f"Levelized Budget Plan (${levelized_installment:.2f}/mo)",
        mode="lines+markers",
        line=dict(color="#005A9C", width=3.5, dash="solid"),
        marker=dict(size=7),
        hovertemplate="<b>Budget Plan</b>: $%{y:.2f}/mo<extra></extra>"
    ))
    
    fig.update_layout(
        title=dict(
            text="<b>12-Month Cashflow Smoothing</b>: Volatile Bills vs. Levelized Budget Plan",
            font=dict(size=15, color="#0A2540")
        ),
        xaxis=dict(title="Month"),
        yaxis=dict(title="Bill Amount ($)", gridcolor="#F3F4F6"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        height=320,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    
    return fig
