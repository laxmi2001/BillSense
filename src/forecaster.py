"""
BillSense - Dynamic Multi-Threshold Monitoring & Bill Shock Forecaster
Calculates mid-cycle projections, continuous threshold-crossing triggers,
customer budget cap tracking, and multi-channel proactive notifications.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from src.config import OPERATING_TERRITORIES

def calculate_mid_cycle_forecast(
    telemetry: Dict[str, Any],
    eval_day: int = 16,
    shock_threshold_pct: float = 25.0,
    custom_budget_cap: Optional[float] = None,
    alert_mode: str = "hybrid"
) -> Dict[str, Any]:
    """
    Evaluates current billing cycle at `eval_day` (defaults to Day 16 of 30).
    Supports:
    - Dynamic Multi-Threshold Monitoring: Staged thresholds (Early Day 1-9 >45%, Mid Day 10-20 >25%, Late Day 21-30 >15%)
    - Continuous Velocity / Threshold-Crossing: Detects the earliest day threshold was breached.
    - Customer Budget Setting: Monitors against customer personal monthly dollar ceiling.
    - Statutory Mid-Cycle: Evaluates Day 16 variance.
    """
    # Clamp eval_day to [1, 29]
    eval_day = max(1, min(29, int(eval_day)))
    days_remaining = 30 - eval_day
    
    customer = telemetry["customer"]
    company_key = customer["company"]
    company_info = OPERATING_TERRITORIES.get(company_key, OPERATING_TERRITORIES.get("APEX"))
    rates = company_info["rates"]
    df_daily = telemetry["daily_df"]
    
    # Days 0 to 59 = Past 2 cycles (60 days)
    # Days 60 to 89 = Current cycle (30 days)
    current_cycle_df = df_daily.iloc[60:90].copy()
    actual_days_df = current_cycle_df.iloc[0:eval_day]
    remaining_days_df = current_cycle_df.iloc[eval_day:30]
    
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
        if company_key == "APEX":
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
    gas_is_alert = gas_shock_pct >= shock_threshold_pct
    gas_severity = "Severe Shock" if gas_shock_pct >= 45.0 else ("High Shock" if gas_shock_pct >= 25.0 else ("Moderate" if gas_shock_pct >= 10.0 else "Stable"))

    elec_base_breakdown = compute_elec_cost(baseline_elec)
    elec_proj_breakdown = compute_elec_cost(projected_total_elec)
    elec_base_total = elec_base_breakdown["total"]
    elec_proj_total = elec_proj_breakdown["total"]
    elec_shock_dollars = round(elec_proj_total - elec_base_total, 2)
    elec_shock_pct = round((elec_shock_dollars / max(1.0, elec_base_total)) * 100.0, 1)
    elec_is_alert = elec_shock_pct >= shock_threshold_pct
    elec_severity = "Severe Shock" if elec_shock_pct >= 45.0 else ("High Shock" if elec_shock_pct >= 25.0 else ("Moderate" if elec_shock_pct >= 10.0 else "Stable"))

    # Consolidated Statement Totals
    baseline_total = round(gas_base_total + elec_base_total, 2)
    projected_total = round(gas_proj_total + elec_proj_total, 2)
    shock_dollars = round(projected_total - baseline_total, 2)
    shock_pct = round((shock_dollars / max(1.0, baseline_total)) * 100.0, 1)

    primary_shock_meter = "gas" if gas_shock_dollars >= elec_shock_dollars else "electric"

    # Weather attribution
    hdd_pct_increase = round(((projected_total_hdd - baseline_cycle_hdd) / max(1.0, baseline_cycle_hdd)) * 100.0, 1)
    weather_attribution_pct = min(94.0, max(65.0, round(shock_pct * 1.3, 1))) if shock_pct > 15 else 40.0
    weather_dollar_share = round((weather_attribution_pct / 100.0) * max(0.0, shock_dollars), 2)
    
    # -------------------------------------------------------------
    # 3. 30-Day Cumulative Daily Trajectory & Multi-Threshold Matrix
    # -------------------------------------------------------------
    trajectory_records = []
    first_threshold_breach_day = None
    first_budget_breach_day = None
    actual_budget_cross_day = None

    gas_fixed_charge = rates["gas"]["customer_charge"] if "Gas" in customer["fuel_type"] else 0.0
    elec_fixed_charge = rates["electric"]["customer_charge"] if "Electric" in customer["fuel_type"] else 0.0

    for d in range(1, 31):
        d_actual_gas = current_cycle_df.iloc[0:d]["gas_volume"].sum()
        d_actual_elec = current_cycle_df.iloc[0:d]["elec_kwh"].sum()
        
        # Prorated actual spend to day d
        # Prorate fixed charge per day + variable volume charges
        gas_var_spend = compute_gas_cost(d_actual_gas)["total"] - gas_fixed_charge if d_actual_gas > 0 else 0.0
        elec_var_spend = compute_elec_cost(d_actual_elec)["total"] - elec_fixed_charge if d_actual_elec > 0 else 0.0
        fixed_prorated = ((gas_fixed_charge + elec_fixed_charge) / 30.0) * d
        cumulative_actual_spend = round(fixed_prorated + gas_var_spend + elec_var_spend, 2)

        # Baseline linear progression up to day d
        baseline_burn_d = round((baseline_total / 30.0) * d, 2)

        # True cumulative burn rate variance up to day d
        actual_var_pct = round(((cumulative_actual_spend - baseline_burn_d) / max(1.0, baseline_burn_d)) * 100.0, 1)

        # Extrapolated month-end bill based on velocity up to day d
        d_proj_total_bill = round(cumulative_actual_spend + (cumulative_actual_spend / d) * (30 - d), 2)

        # Dynamic threshold staging based on alert_mode
        if alert_mode == "dynamic_threshold":
            stage_code = "velocity"
            stage_name = f"Dynamic Velocity Trigger (>{shock_threshold_pct:.0f}%)"
            active_threshold = shock_threshold_pct
            # Filter single-day cold snap / meter reading noise on day 1
            is_threshold_breached = (d >= 2) and (actual_var_pct >= active_threshold)
        elif alert_mode == "custom_budget":
            stage_code = "budget"
            stage_name = f"Personal Budget Cap (${custom_budget_cap:.2f})" if (custom_budget_cap and custom_budget_cap > 0) else "Personal Budget Mode"
            active_threshold = 999.0
            is_threshold_breached = False
        elif alert_mode == "mid_cycle":
            stage_code = "mid_cycle"
            stage_name = f"Statutory Mid-Cycle Review (Day {eval_day})"
            active_threshold = shock_threshold_pct
            is_threshold_breached = (d == eval_day) and (actual_var_pct >= active_threshold)
        else:  # hybrid staged mode (default)
            if d <= 9:
                stage_code = "early"
                stage_name = "Stage 1: Early Cycle (Surge Protection >40%)"
                active_threshold = max(40.0, round(shock_threshold_pct * 1.4, 1))
            elif d <= 20:
                stage_code = "mid"
                stage_name = f"Stage 2: Mid-Cycle (Standard Review >{shock_threshold_pct:.0f}%)"
                active_threshold = shock_threshold_pct
            else:
                stage_code = "late"
                stage_name = "Stage 3: Late Cycle (Payment Bridge >15%)"
                active_threshold = max(10.0, min(15.0, round(shock_threshold_pct * 0.65, 1)))
            is_threshold_breached = actual_var_pct >= active_threshold

        # Check breach conditions
        is_budget_breached = (custom_budget_cap is not None) and (custom_budget_cap > 0) and (d_proj_total_bill > custom_budget_cap)
        is_actual_over_budget = (custom_budget_cap is not None) and (custom_budget_cap > 0) and (cumulative_actual_spend > custom_budget_cap)

        if is_threshold_breached and first_threshold_breach_day is None:
            first_threshold_breach_day = d
        if is_budget_breached and first_budget_breach_day is None:
            first_budget_breach_day = d
        if is_actual_over_budget and actual_budget_cross_day is None:
            actual_budget_cross_day = d

        disp_date = current_cycle_df.iloc[d - 1].get("display_date", f"Day {d}")

        trajectory_records.append({
            "day": d,
            "display_date": disp_date,
            "actual_cumulative_spend": cumulative_actual_spend,
            "projected_total_bill": d_proj_total_bill,
            "baseline_burn": baseline_burn_d,
            "variance_pct": actual_var_pct,
            "stage_code": stage_code,
            "stage_name": stage_name,
            "active_threshold_pct": active_threshold,
            "is_threshold_breached": is_threshold_breached,
            "is_budget_breached": is_budget_breached,
            "is_actual_over_budget": is_actual_over_budget
        })

    daily_trajectory_df = pd.DataFrame(trajectory_records)

    # -------------------------------------------------------------
    # 4. Multi-Threshold Decision Engine & Severity Classification
    # -------------------------------------------------------------
    budget_is_alert = (custom_budget_cap is not None) and (projected_total > custom_budget_cap)
    budget_breach_amount = round(projected_total - custom_budget_cap, 2) if budget_is_alert else 0.0

    # Severity level
    if shock_pct >= 45.0 or (gas_shock_pct >= 45.0 and gas_shock_dollars > 40.0) or (budget_is_alert and budget_breach_amount > 50.0):
        severity = "Severe Shock"
        badge_color = "#DC2626"
    elif shock_pct >= shock_threshold_pct or gas_is_alert or elec_is_alert or budget_is_alert:
        severity = "High Shock"
        badge_color = "#F59E0B"
    elif shock_pct >= 10.0:
        severity = "Moderate Variance"
        badge_color = "#3B82F6"
    else:
        severity = "Normal Stability"
        badge_color = "#10B981"

    # Current evaluation stage
    if eval_day <= 9:
        current_stage = "Stage 1: Early Cycle"
        stage_desc = "Early-Cycle Anomaly Detection (Extreme Surge Protection)"
    elif eval_day <= 20:
        current_stage = "Stage 2: Mid-Cycle"
        stage_desc = "Mid-Cycle Proactive Assessment (Day 16 Statutory Default)"
    else:
        current_stage = "Stage 3: Late Cycle"
        stage_desc = "Late-Cycle Statement Imminent & Payment Bridge Window"

    # Mode-Aware Alert Triggering
    if alert_mode == "custom_budget":
        is_alert = budget_is_alert or shock_pct >= shock_threshold_pct
        if budget_is_alert and custom_budget_cap is not None:
            alert_type = "budget_cap"
            alert_headline = f"💵 CUSTOMER BUDGET EXCEEDED: Projected at ${projected_total:.2f} (+${budget_breach_amount:.2f} over ${custom_budget_cap:.2f} budget)"
            alert_trigger_reason = f"Personal budget cap of ${custom_budget_cap:.2f} was breached on Cycle Day {first_budget_breach_day or eval_day}."
        elif custom_budget_cap is not None and custom_budget_cap > 0:
            if is_alert:
                alert_type = "standard"
                alert_headline = f"⚠️ HIGH USAGE TRENDING: Projected at ${projected_total:.2f} (+{shock_pct}%)"
                alert_trigger_reason = f"Usage tracking within ${custom_budget_cap:.2f} budget cap, but variance is +{shock_pct}%."
            else:
                alert_type = "budget_normal"
                alert_headline = f"✅ TRACKING WITHIN BUDGET: Projected bill ${projected_total:.2f} (Budget Cap: ${custom_budget_cap:.2f})"
                alert_trigger_reason = f"Account tracking within ${custom_budget_cap:.2f} monthly budget cap."
        else:
            if is_alert:
                alert_type = "standard"
                alert_headline = f"⚠️ HIGH USAGE ALERT: Projected bill is ${projected_total:.2f} (+{shock_pct}%)"
                alert_trigger_reason = f"Personal budget cap not configured ($0.00). Alerting on +{shock_pct}% variance above baseline."
            else:
                alert_type = "standard_normal"
                alert_headline = f"✅ STABLE ENERGY USAGE: Projected bill ${projected_total:.2f}"
                alert_trigger_reason = f"Personal budget cap not configured ($0.00). Usage is tracking within normal seasonal baseline."

    elif alert_mode == "dynamic_threshold":
        breached_early = (first_threshold_breach_day is not None and first_threshold_breach_day <= eval_day)
        is_alert = breached_early or (shock_pct >= shock_threshold_pct)
        if breached_early:
            alert_type = "velocity_threshold"
            days_earlier = 16 - first_threshold_breach_day if first_threshold_breach_day < 16 else 0
            earlier_str = f" ({days_earlier} days earlier than standard Day 16 review)" if days_earlier > 0 else ""
            alert_headline = f"🎯 DYNAMIC THRESHOLD BREACH ON DAY {first_threshold_breach_day}: Crossed +{shock_threshold_pct}% threshold{earlier_str}"
            alert_trigger_reason = f"Real-time velocity detected +{shock_pct}% projected variance on Day {first_threshold_breach_day} of 30."
        else:
            alert_type = "standard"
            if is_alert:
                alert_headline = f"⚠️ HIGH USAGE ALERT: Projected bill is ${projected_total:.2f} (+{shock_pct}%)"
                alert_trigger_reason = f"Account projected variance (+{shock_pct}%) exceeds +{shock_threshold_pct}% threshold on Day {eval_day}."
            else:
                alert_headline = f"✅ NORMAL CONSUMPTION: Projected bill ${projected_total:.2f} ({shock_pct:+0.1f}%)"
                alert_trigger_reason = f"Account tracking within dynamic threshold on Day {eval_day}."

    elif alert_mode == "mid_cycle":
        is_alert = shock_pct >= shock_threshold_pct or gas_is_alert or elec_is_alert
        alert_type = "mid_cycle"
        if is_alert:
            alert_headline = f"⚠️ MID-CYCLE HIGH BILL WARNING (DAY {eval_day}): Projected at ${projected_total:.2f} (+{shock_pct}%)"
            alert_trigger_reason = f"Statutory mid-cycle evaluation at Day {eval_day} detected +{shock_pct}% variance."
        else:
            alert_headline = f"✅ STABLE ENERGY CONSUMPTION: Projected bill ${projected_total:.2f} ({shock_pct:+0.1f}%)"
            alert_trigger_reason = f"Statutory mid-cycle evaluation at Day {eval_day} confirmed normal consumption."

    else:  # Hybrid Multi-Threshold (Recommended Default)
        if budget_is_alert and custom_budget_cap is not None:
            is_alert = True
            alert_type = "hybrid_budget"
            alert_headline = f"🎯 MULTI-THRESHOLD ALERT: Projected bill (${projected_total:.2f}) exceeds ${custom_budget_cap:.2f} budget (+${budget_breach_amount:.2f})"
            alert_trigger_reason = f"Customer budget of ${custom_budget_cap:.2f} breached on Day {first_budget_breach_day or eval_day} alongside +{shock_pct}% weather surge."
        elif first_threshold_breach_day is not None and first_threshold_breach_day <= eval_day:
            is_alert = True
            alert_type = "hybrid_staged"
            alert_headline = f"🚨 {current_stage.upper()} ANOMALY ALERT: Breached staged threshold on Day {first_threshold_breach_day} of 30 (+{shock_pct}% surge)"
            alert_trigger_reason = f"Staged anomaly engine detected weather surge on Day {first_threshold_breach_day} ({days_remaining} days remaining to mitigate)."
        else:
            is_alert = shock_pct >= shock_threshold_pct or gas_is_alert or elec_is_alert
            alert_type = "standard"
            if is_alert:
                alert_headline = f"⚠️ HIGH BILL WARNING: Projected bill of ${projected_total:.2f} (+{shock_pct}%)"
                alert_trigger_reason = f"Variance +{shock_pct}% compared against historical normal baseline (${baseline_total:.2f})."
            else:
                alert_headline = f"✅ STABLE ENERGY CONSUMPTION: Projected bill ${projected_total:.2f} ({shock_pct:+0.1f}%)"
                alert_trigger_reason = f"Energy tracking within normal baseline limits on Day {eval_day} of 30."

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
        
    # Notification Payloads (Dynamic & Mode-Aware)
    company_name_short = "Apex Power" if company_key == "APEX" else "Columbia Gas"
    
    if budget_is_alert and custom_budget_cap is not None:
        sms_text = (
            f"🚨 {company_name_short} Budget Alert: Your projected bill for cycle ending "
            f"{(pd.to_datetime('today') + pd.Timedelta(days=days_remaining)).strftime('%b %d')} is ${projected_total:.2f}, "
            f"trending ${budget_breach_amount:.2f} over your ${custom_budget_cap:.2f} budget cap due to {weather_driver_phrase}. "
            f"Tap to view options & lock levelized billing: billsense.utility.com/c/{customer['id']}"
        )
    elif first_threshold_breach_day is not None and first_threshold_breach_day < eval_day:
        sms_text = (
            f"🚨 {company_name_short} Velocity Alert: Bill trending +{shock_pct}% above baseline detected on Cycle Day {first_threshold_breach_day} of 30 "
            f"(Threshold: {shock_threshold_pct}%). Projected statement: ${projected_total:.2f}. "
            f"{days_remaining} days remaining to mitigate: billsense.utility.com/c/{customer['id']}"
        )
    else:
        sms_text = (
            f"🚨 {company_name_short} Proactive Alert: Your projected bill for cycle ending "
            f"{(pd.to_datetime('today') + pd.Timedelta(days=days_remaining)).strftime('%b %d')} is ${projected_total:.2f} "
            f"({'+' if shock_pct > 0 else ''}{shock_pct}% vs normal ${baseline_total:.2f}) due to {weather_driver_phrase}. "
            f"Tap here to explore $0-down relief: billsense.utility.com/c/{customer['id']}"
        )
    
    budget_email_line = f"\n• Personal Monthly Budget Cap: ${custom_budget_cap:.2f} (Status: +${budget_breach_amount:.2f} Over Budget)" if (budget_is_alert and custom_budget_cap is not None) else ""
    trigger_email_line = f"\n• Trigger Mechanism: {alert_trigger_reason}"

    email_subject = f"Important Notice: High Energy Usage Warning from {company_name_short} (Day {eval_day} of 30)"
    email_body = f"""Dear {customer['name']},

We are reaching out through our proactive AMI monitoring system because your energy account has triggered an alert on Day {eval_day} of your 30-day billing cycle.

• Normal Monthly Bill: ${baseline_total:.2f}
• Current Projected Bill: ${projected_total:.2f} (+{shock_pct}%){budget_email_line}{trigger_email_line}
• Primary Driver: {weather_driver_desc} Weather accounts for ${weather_dollar_share:.2f} of this increase.
• Days Remaining to Mitigate: {days_remaining} days

What You Can Do Today (No Penalty):
1. Spread this spike evenly over 12 months with the {company_name_short} Levelized Budget Plan.
2. Check your eligibility for Indiana EAP / Ohio PIPP Plus grants with one click.
3. {conservation_tip}

Visit your BillSense Copilot portal to manage your energy and assistance options before statement closing.
"""

    if budget_is_alert:
        push_notification = (
            f"💵 Budget Alert: Projected at ${projected_total:.0f} (over your ${custom_budget_cap:.0f} cap). "
            f"{days_remaining} days left to spread payments with 1 click."
        )
    elif first_threshold_breach_day is not None and first_threshold_breach_day < eval_day:
        push_notification = (
            f"🎯 Velocity Alert: Crossed +{shock_threshold_pct}% threshold on Day {first_threshold_breach_day}. "
            f"Projected at ${projected_total:.0f}. Tap to mitigate."
        )
    else:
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
        "cycle_day_current": eval_day,
        "cycle_total_days": 30,
        "days_remaining": days_remaining,
        "baseline_bill": baseline_total,
        "projected_bill": projected_total,
        "shock_dollars": shock_dollars,
        "shock_pct": shock_pct,
        "is_alert": is_alert,
        "severity": severity,
        "badge_color": badge_color,
        "baseline_breakdown": combined_base_breakdown,
        "projected_breakdown": combined_proj_breakdown,
        # Dynamic Multi-Threshold & Budget Attributes
        "eval_day": eval_day,
        "shock_threshold_pct": shock_threshold_pct,
        "custom_budget_cap": custom_budget_cap,
        "alert_mode": alert_mode,
        "alert_type": alert_type,
        "alert_headline": alert_headline,
        "alert_trigger_reason": alert_trigger_reason,
        "current_stage": current_stage,
        "stage_desc": stage_desc,
        "first_threshold_breach_day": first_threshold_breach_day,
        "first_budget_breach_day": first_budget_breach_day,
        "actual_budget_cross_day": actual_budget_cross_day,
        "budget_is_alert": budget_is_alert,
        "budget_breach_amount": budget_breach_amount,
        "daily_trajectory_df": daily_trajectory_df,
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
