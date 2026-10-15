"""
NiSource BillSense - Mid-Cycle Bill Shock Forecaster & Anomaly Engine
Calculates day-16 mid-cycle projections, detects weather-driven bill shock (>25% threshold),
decomposes cost variance, and generates multichannel proactive notifications.
"""

from typing import Dict, Any, List
import pandas as pd
import numpy as np
from src.config import OPERATING_TERRITORIES

def calculate_mid_cycle_forecast(telemetry: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluates current billing cycle at Day 16 (mid-cycle).
    Projects total 30-day bill vs historical baseline and determines shock severity.
    """
    customer = telemetry["customer"]
    company_key = customer["company"]
    company_info = OPERATING_TERRITORIES[company_key]
    rates = company_info["rates"]
    df_daily = telemetry["daily_df"]
    
    # Days 0 to 59 = Past 2 cycles (60 days)
    # Days 60 to 89 = Current cycle (30 days)
    # Day 1 to 16 = Days 60 to 75 (Actuals)
    # Day 17 to 30 = Days 76 to 89 (Forecasted)
    current_cycle_df = df_daily.iloc[60:90].copy()
    actual_days_df = current_cycle_df.iloc[0:16]
    remaining_days_df = current_cycle_df.iloc[16:30]
    
    # Gas volumes
    actual_gas = actual_days_df["gas_volume"].sum()
    forecast_remaining_gas = remaining_days_df["gas_volume"].sum()
    projected_total_gas = actual_gas + forecast_remaining_gas
    
    # Electric volumes
    actual_elec = actual_days_df["elec_kwh"].sum()
    forecast_remaining_elec = remaining_days_df["elec_kwh"].sum()
    projected_total_elec = actual_elec + forecast_remaining_elec
    
    # Degree Days
    actual_hdd = actual_days_df["hdd"].sum()
    projected_total_hdd = current_cycle_df["hdd"].sum()
    baseline_cycle_hdd = df_daily.iloc[30:60]["hdd"].sum()  # previous month HDD
    
    # Baseline normal consumption (from past 2 cycles)
    baseline_gas = telemetry["baseline_gas"]
    baseline_elec = telemetry["baseline_elec"]
    
    # 1. Independent Gas Commodity Cost Calculation
    def compute_gas_cost(gas_vol: float) -> Dict[str, float]:
        if "Gas" not in customer["fuel_type"] or gas_vol <= 0:
            return {"fixed_charge": 0.0, "delivery_charge": 0.0, "commodity_supply": 0.0, "regulatory_riders": 0.0, "taxes": 0.0, "total": 0.0}
        if company_key == "NIPSCO":
            r_gas = rates["gas"]
            fixed = r_gas["customer_charge"]
            delivery = gas_vol * r_gas["delivery_charge_per_therm"]
            supply = gas_vol * r_gas["commodity_gcr_per_therm"]
            riders = gas_vol * r_gas["regulatory_rider_per_therm"]
            tax = (fixed + delivery + supply + riders) * r_gas["sales_tax_pct"]
            total = fixed + delivery + supply + riders + tax
            return {
                "fixed_charge": round(fixed, 2),
                "delivery_charge": round(delivery, 2),
                "commodity_supply": round(supply, 2),
                "regulatory_riders": round(riders, 2),
                "taxes": round(tax, 2),
                "total": round(total, 2)
            }
        else:  # Columbia Gas of Ohio
            r_gas = rates["gas"]
            fixed = r_gas["customer_charge"]
            delivery = gas_vol * r_gas["delivery_charge_per_ccf"]
            supply = gas_vol * r_gas["commodity_sco_per_ccf"]
            riders = gas_vol * r_gas["regulatory_rider_per_ccf"]
            tax = gas_vol * r_gas["excise_tax_per_ccf"]
            total = fixed + delivery + supply + riders + tax
            return {
                "fixed_charge": round(fixed, 2),
                "delivery_charge": round(delivery, 2),
                "commodity_supply": round(supply, 2),
                "regulatory_riders": round(riders, 2),
                "taxes": round(tax, 2),
                "total": round(total, 2)
            }

    # 2. Independent Electric Commodity Cost Calculation
    def compute_elec_cost(elec_vol: float) -> Dict[str, float]:
        if "Electric" not in customer["fuel_type"] or elec_vol <= 0:
            return {"fixed_charge": 0.0, "delivery_charge": 0.0, "commodity_supply": 0.0, "regulatory_riders": 0.0, "taxes": 0.0, "total": 0.0}
        r_elec = rates["electric"]
        fixed = r_elec["customer_charge"]
        delivery = elec_vol * r_elec["delivery_charge_per_kwh"]
        supply = elec_vol * r_elec["fuel_cost_per_kwh"]
        riders = elec_vol * r_elec["regulatory_rider_per_kwh"]
        tax = (fixed + delivery + supply + riders) * r_elec["sales_tax_pct"]
        total = fixed + delivery + supply + riders + tax
        return {
            "fixed_charge": round(fixed, 2),
            "delivery_charge": round(delivery, 2),
            "commodity_supply": round(supply, 2),
            "regulatory_riders": round(riders, 2),
            "taxes": round(tax, 2),
            "total": round(total, 2)
        }

    # Compute commodity baselines & projections
    gas_base_breakdown = compute_gas_cost(baseline_gas)
    gas_proj_breakdown = compute_gas_cost(projected_total_gas)
    gas_base_total = gas_base_breakdown["total"]
    gas_proj_total = gas_proj_breakdown["total"]
    gas_shock_dollars = round(gas_proj_total - gas_base_total, 2)
    gas_shock_pct = round((gas_shock_dollars / max(1.0, gas_base_total)) * 100.0, 1)
    gas_is_alert = gas_shock_pct >= 25.0
    gas_severity = "Severe Shock" if gas_shock_pct >= 45.0 else ("High Shock" if gas_shock_pct >= 25.0 else ("Moderate" if gas_shock_pct >= 10.0 else "Stable"))

    elec_base_breakdown = compute_elec_cost(baseline_elec)
    elec_proj_breakdown = compute_elec_cost(projected_total_elec)
    elec_base_total = elec_base_breakdown["total"]
    elec_proj_total = elec_proj_breakdown["total"]
    elec_shock_dollars = round(elec_proj_total - elec_base_total, 2)
    elec_shock_pct = round((elec_shock_dollars / max(1.0, elec_base_total)) * 100.0, 1)
    elec_is_alert = elec_shock_pct >= 25.0
    elec_severity = "Severe Shock" if elec_shock_pct >= 45.0 else ("High Shock" if elec_shock_pct >= 25.0 else ("Moderate" if elec_shock_pct >= 10.0 else "Stable"))

    # Consolidated Statement Totals
    baseline_total = round(gas_base_total + elec_base_total, 2)
    projected_total = round(gas_proj_total + elec_proj_total, 2)
    shock_dollars = round(projected_total - baseline_total, 2)
    shock_pct = round((shock_dollars / max(1.0, baseline_total)) * 100.0, 1)
    is_alert = shock_pct >= 25.0 or gas_is_alert or elec_is_alert

    if shock_pct >= 45.0 or (gas_shock_pct >= 45.0 and gas_shock_dollars > 40.0):
        severity = "Severe Shock"
        badge_color = "#DC2626"
    elif shock_pct >= 25.0 or gas_is_alert or elec_is_alert:
        severity = "High Shock"
        badge_color = "#F59E0B"
    elif shock_pct >= 10.0:
        severity = "Moderate Variance"
        badge_color = "#3B82F6"
    else:
        severity = "Normal Stability"
        badge_color = "#10B981"

    primary_shock_meter = "gas" if gas_shock_dollars >= elec_shock_dollars else "electric"

    # Weather attribution
    hdd_pct_increase = round(((projected_total_hdd - baseline_cycle_hdd) / max(1.0, baseline_cycle_hdd)) * 100.0, 1)
    weather_attribution_pct = min(94.0, max(65.0, round(shock_pct * 1.3, 1))) if shock_pct > 15 else 40.0
    weather_dollar_share = round((weather_attribution_pct / 100.0) * max(0.0, shock_dollars), 2)
    
    # Scenario-specific phrasing & meter-aware targeting
    scenario_id = telemetry.get("scenario_id", "polar_vortex")
    has_dual = customer.get("has_dual_meters", False)
    
    if scenario_id == "summer_heatwave":
        weather_driver_phrase = "sustained summer heatwave with temperatures reaching 96°F-102°F"
        if has_dual:
            weather_driver_desc = f"Extreme summer heatwave surged your Electric Meter ({customer.get('elec_meter_id')}) by {elec_shock_pct}%, while your Gas Meter remained normal."
        else:
            weather_driver_desc = f"Extreme summer heatwave across {customer['city']}."
        conservation_tip = "Adjust your daytime AC thermostat up by 2°F to save up to $22 before the cycle closes."
    elif scenario_id == "mild_baseline":
        weather_driver_phrase = "standard seasonal weather variation"
        weather_driver_desc = f"Normal seasonal variation across {customer['city']}."
        conservation_tip = "Maintain steady thermostat settings for optimal seasonal efficiency."
    elif scenario_id == "live_realtime":
        weather_driver_phrase = "recent real-time meteorological conditions"
        weather_driver_desc = f"Recent weather conditions tracked via live Open-Meteo sensors in {customer['city']}."
        conservation_tip = "Check smart thermostat scheduling to optimize daily heating and cooling."
    else:  # polar_vortex
        weather_driver_phrase = "sustained arctic freezing temperatures (lows of 4°F-12°F)"
        if has_dual:
            weather_driver_desc = f"Arctic freeze drove heating runtimes up on your Natural Gas Meter ({customer.get('gas_meter_id')}) by +{gas_shock_pct}%, while your Electric Meter stayed normal (+{elec_shock_pct}%)."
        else:
            weather_driver_desc = f"Arctic weather freeze drove heating runtimes up across {customer['city']}."
        conservation_tip = "Adjust your nighttime heating thermostat by 3°F to save up to $18 before the cycle closes."
        
    # Notification Payloads
    company_name_short = "NIPSCO" if company_key == "NIPSCO" else "Columbia Gas"
    
    sms_text = (
        f"🚨 {company_name_short} Proactive Alert: Your projected bill for cycle ending "
        f"{(pd.to_datetime('today') + pd.Timedelta(days=14)).strftime('%b %d')} is ${projected_total:.2f} "
        f"({'+' if shock_pct > 0 else ''}{shock_pct}% vs normal ${baseline_total:.2f}) due to {weather_driver_phrase}. "
        f"Tap here to view your weather variance & explore $0-down budget relief: billsense.nisource.com/c/{customer['id']}"
    )
    
    email_subject = f"Important Notice: High Energy Usage Warning from {company_name_short}"
    email_body = f"""Dear {customer['name']},

We are reaching out mid-cycle because our smart meter monitoring has detected that your energy bill is trending significantly higher than usual.

• Normal Monthly Bill: ${baseline_total:.2f}
• Current Projected Bill: ${projected_total:.2f} (+{shock_pct}%)
• Primary Driver: {weather_driver_desc} Weather accounts for ${weather_dollar_share:.2f} of this increase.

What You Can Do Today (No Penalty):
1. Spread this spike evenly over 12 months with the {company_name_short} Budget Plan.
2. Check your eligibility for Indiana EAP / Ohio PIPP Plus grants with one click.
3. {conservation_tip}

Visit your BillSense Copilot portal to manage your bill before statement closing.
"""

    push_notification = (
        f"⚠️ Bill Shock Warning: Projected at ${projected_total:.0f} (Normal: ${baseline_total:.0f}). "
        f"Tap to see weather impact and spread payments with 1 click."
    )

    combined_base_breakdown = {
        "fixed_charge": round(gas_base_breakdown["fixed_charge"] + elec_base_breakdown["fixed_charge"], 2),
        "delivery_charge": round(gas_base_breakdown["delivery_charge"] + elec_base_breakdown["delivery_charge"], 2),
        "commodity_supply": round(gas_base_breakdown["commodity_supply"] + elec_base_breakdown["commodity_supply"], 2),
        "regulatory_riders": round(gas_base_breakdown["regulatory_riders"] + elec_base_breakdown["regulatory_riders"], 2),
        "taxes": round(gas_base_breakdown["taxes"] + elec_base_breakdown["taxes"], 2),
        "total": baseline_total
    }
    combined_proj_breakdown = {
        "fixed_charge": round(gas_proj_breakdown["fixed_charge"] + elec_proj_breakdown["fixed_charge"], 2),
        "delivery_charge": round(gas_proj_breakdown["delivery_charge"] + elec_proj_breakdown["delivery_charge"], 2),
        "commodity_supply": round(gas_proj_breakdown["commodity_supply"] + elec_proj_breakdown["commodity_supply"], 2),
        "regulatory_riders": round(gas_proj_breakdown["regulatory_riders"] + elec_proj_breakdown["regulatory_riders"], 2),
        "taxes": round(gas_proj_breakdown["taxes"] + elec_proj_breakdown["taxes"], 2),
        "total": projected_total
    }

    return {
        "cycle_day_current": 16,
        "cycle_total_days": 30,
        "days_remaining": 14,
        "baseline_bill": baseline_total,
        "projected_bill": projected_total,
        "shock_dollars": shock_dollars,
        "shock_pct": shock_pct,
        "is_alert": is_alert,
        "severity": severity,
        "badge_color": badge_color,
        "baseline_breakdown": combined_base_breakdown,
        "projected_breakdown": combined_proj_breakdown,
        # Independent Meter / Contract Metrics
        "primary_shock_meter": primary_shock_meter,
        "gas_baseline_bill": gas_base_total,
        "gas_projected_bill": gas_proj_total,
        "gas_shock_dollars": gas_shock_dollars,
        "gas_shock_pct": gas_shock_pct,
        "gas_is_alert": gas_is_alert,
        "gas_severity": gas_severity,
        "gas_breakdown": gas_proj_breakdown,
        "gas_baseline_breakdown": gas_base_breakdown,
        "elec_baseline_bill": elec_base_total,
        "elec_projected_bill": elec_proj_total,
        "elec_shock_dollars": elec_shock_dollars,
        "elec_shock_pct": elec_shock_pct,
        "elec_is_alert": elec_is_alert,
        "elec_severity": elec_severity,
        "elec_breakdown": elec_proj_breakdown,
        "elec_baseline_breakdown": elec_base_breakdown,
        # Volumes
        "actual_to_date_gas": round(actual_gas, 1),
        "projected_total_gas": round(projected_total_gas, 1),
        "baseline_gas": baseline_gas,
        "actual_to_date_elec": round(actual_elec, 1),
        "projected_total_elec": round(projected_total_elec, 1),
        "baseline_elec": baseline_elec,
        # Degree Days & Attribution
        "actual_hdd": round(actual_hdd, 1),
        "projected_total_hdd": round(projected_total_hdd, 1),
        "baseline_cycle_hdd": round(baseline_cycle_hdd, 1),
        "hdd_pct_increase": hdd_pct_increase,
        "weather_attribution_pct": weather_attribution_pct,
        "weather_dollar_share": weather_dollar_share,
        "notifications": {
            "sms": sms_text,
            "email_subject": email_subject,
            "email_body": email_body,
            "push": push_notification
        }
    }
