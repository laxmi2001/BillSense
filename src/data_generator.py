"""
BillSense - Dynamic Customer & 3-Month AMI Telemetry Generator
Generates realistic dynamic customer accounts across Apex Power and Apex Gas territories,
along with 3 months (90 days x 24 hours = 2,160 readings) of smart meter (AMI) telemetry.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from src.config import OPERATING_TERRITORIES, get_fpl_annual
from src.weather_service import generate_90day_temperature_series

# Pre-seeded Diverse Customer Archetypes across Apex Power and Apex Gas
BASE_CUSTOMER_SEEDS = [
    {
        "id": "CUST-IN-001",
        "name": "Marcus Vance",
        "company": "APEX",
        "city": "Gary, IN",
        "zip": "46404",
        "fuel_type": "Dual Fuel (Gas & Electric)",
        "has_dual_meters": True,
        "gas_meter_id": "GMTR-IN-842109",
        "elec_meter_id": "EMTR-IN-310482",
        "gas_sa_id": "SA-GAS-40291",
        "elec_sa_id": "SA-ELEC-40292",
        "home_sqft": 1850,
        "insulation": "Poor / Vintage 1968 (Drafty)",
        "heating_type": "80% Standard Gas Furnace",
        "household_size": 4,
        "annual_income": 31200,  # ~97% FPL -> High EAP / Budget need
        "past_due": 148.20,
        "current_program": "Standard Monthly Billing",
        "notes": "Low-to-moderate income family, sharp polar vortex spike, high assistance qualification."
    },
    {
        "id": "CUST-OH-002",
        "name": "Sarah Jenkins",
        "company": "COLUMBIA_GAS",
        "city": "Columbus, OH",
        "zip": "43215",
        "fuel_type": "Natural Gas Distribution",
        "has_dual_meters": False,
        "gas_meter_id": "GMTR-OH-772183",
        "elec_meter_id": None,
        "gas_sa_id": "SA-GAS-88401",
        "elec_sa_id": None,
        "home_sqft": 2200,
        "insulation": "Average / Built 1994",
        "heating_type": "85% Mid-Efficiency Gas Furnace",
        "household_size": 3,
        "annual_income": 36000,  # ~135% FPL -> Qualifies for PIPP Plus (<175% FPL) & HEAP
        "past_due": 0.0,
        "current_program": "Standard Monthly Billing",
        "notes": "Single mother in Columbus, eligible for Ohio PIPP Plus (5% income cap)."
    },
    {
        "id": "CUST-IN-003",
        "name": "David Miller",
        "company": "APEX",
        "city": "Gary, IN",
        "zip": "46410",
        "fuel_type": "Dual Fuel (Gas & Electric)",
        "has_dual_meters": True,
        "gas_meter_id": "GMTR-IN-521940",
        "elec_meter_id": "EMTR-IN-908123",
        "gas_sa_id": "SA-GAS-61029",
        "elec_sa_id": "SA-ELEC-61030",
        "home_sqft": 2600,
        "insulation": "Average / Built 2002",
        "heating_type": "92% High Efficiency Gas Furnace",
        "household_size": 2,
        "annual_income": 78000,  # Middle income -> Budget Plan target
        "past_due": 0.0,
        "current_program": "Standard Monthly Billing",
        "target_bill_profile": "normal",
        "notes": "Working couple with high-efficiency heating and smart thermostat setback; usage tracks steadily on budget."
    },
    {
        "id": "CUST-OH-004",
        "name": "Elena Rodriguez",
        "company": "COLUMBIA_GAS",
        "city": "Springfield, OH",
        "zip": "45504",
        "fuel_type": "Natural Gas Distribution",
        "has_dual_meters": False,
        "gas_meter_id": "GMTR-OH-341908",
        "elec_meter_id": None,
        "gas_sa_id": "SA-GAS-19402",
        "elec_sa_id": None,
        "home_sqft": 1400,
        "insulation": "Poor / 1955 Bungalow",
        "heating_type": "Legacy Gravity Furnace",
        "household_size": 2,
        "annual_income": 22400,  # ~105% FPL -> High PIPP Plus & WarmChoice candidate
        "past_due": 89.50,
        "current_program": "Standard Monthly Billing",
        "notes": "Retired senior on fixed pension, prime candidate for WarmChoice free insulation."
    },
    {
        "id": "CUST-IN-005",
        "name": "Robert Chen",
        "company": "APEX",
        "city": "Hammond, IN",
        "zip": "46320",
        "fuel_type": "Dual Fuel (Gas & Electric)",
        "has_dual_meters": True,
        "gas_meter_id": "GMTR-IN-784012",
        "elec_meter_id": "EMTR-IN-445890",
        "gas_sa_id": "SA-GAS-33901",
        "elec_sa_id": "SA-ELEC-33902",
        "home_sqft": 3100,
        "insulation": "Energy Star / Built 2018",
        "heating_type": "Hybrid Electric Heat Pump + Gas Aux",
        "household_size": 5,
        "annual_income": 115000,
        "past_due": 0.0,
        "current_program": "Standard Monthly Billing",
        "target_bill_profile": "normal",
        "notes": "Modern high-efficiency home with hybrid electric heat pump; usage remains stable on budget during winter months."
    },
    {
        "id": "CUST-OH-006",
        "name": "Patricia Washington",
        "company": "COLUMBIA_GAS",
        "city": "Mansfield, OH",
        "zip": "44903",
        "fuel_type": "Natural Gas Distribution",
        "has_dual_meters": False,
        "gas_meter_id": "GMTR-OH-901844",
        "elec_meter_id": None,
        "gas_sa_id": "SA-GAS-77190",
        "elec_sa_id": None,
        "home_sqft": 1750,
        "insulation": "Average / Built 1988",
        "heating_type": "80% Standard Gas Furnace",
        "household_size": 4,
        "annual_income": 29800,  # ~92% FPL -> Emergency HEAP eligible
        "past_due": 210.00,
        "current_program": "Standard Monthly Billing",
        "notes": "Facing shutoff risk from past cold snap; needs immediate E-HEAP intervention."
    }
]

def get_customer_roster() -> List[Dict[str, Any]]:
    """Return the roster of dynamic customers with poverty thresholds computed."""
    roster = []
    for c in BASE_CUSTOMER_SEEDS:
        cust = dict(c)
        fpl_100 = get_fpl_annual(cust["household_size"])
        cust["fpl_100"] = fpl_100
        cust["fpl_pct"] = round((cust["annual_income"] / fpl_100) * 100, 1)
        cust["monthly_income"] = round(cust["annual_income"] / 12.0, 2)
        roster.append(cust)
    return roster

def create_custom_customer(
    name: str,
    company: str,
    city: str,
    fuel_type: str,
    home_sqft: int,
    insulation: str,
    heating_type: str,
    household_size: int,
    annual_income: float,
    past_due: float = 0.0
) -> Dict[str, Any]:
    """Dynamically creates a custom customer for interactive presentation demos."""
    fpl_100 = get_fpl_annual(household_size)
    fpl_pct = round((annual_income / fpl_100) * 100, 1)
    
    zip_code = "46404" if company == "APEX" else "43215"
    cust_id = f"CUST-CUSTOM-{np.random.randint(1000, 9999)}"
    
    has_dual = (company == "APEX" and "Electric" in fuel_type and "Gas" in fuel_type)
    gas_meter = f"GMTR-{'IN' if company == 'APEX' else 'OH'}-{np.random.randint(100000, 999999)}" if "Gas" in fuel_type else None
    elec_meter = f"EMTR-IN-{np.random.randint(100000, 999999)}" if "Electric" in fuel_type else None
    gas_sa = f"SA-GAS-{np.random.randint(10000, 99999)}" if gas_meter else None
    elec_sa = f"SA-ELEC-{np.random.randint(10000, 99999)}" if elec_meter else None
    
    return {
        "id": cust_id,
        "name": name,
        "company": company,
        "city": city,
        "zip": zip_code,
        "fuel_type": fuel_type,
        "has_dual_meters": has_dual,
        "gas_meter_id": gas_meter,
        "elec_meter_id": elec_meter,
        "gas_sa_id": gas_sa,
        "elec_sa_id": elec_sa,
        "home_sqft": home_sqft,
        "insulation": insulation,
        "heating_type": heating_type,
        "household_size": household_size,
        "annual_income": annual_income,
        "monthly_income": round(annual_income / 12.0, 2),
        "fpl_100": fpl_100,
        "fpl_pct": fpl_pct,
        "past_due": past_due,
        "current_program": "Standard Monthly Billing",
        "notes": "Custom customer synthesized for interactive judge demo."
    }

def generate_customer_ami_telemetry(
    customer: Dict[str, Any],
    scenario_id: str = "polar_vortex"
) -> Dict[str, Any]:
    """
    Generates 3 full months (90 days x 24 hours = 2,160 readings) of smart meter telemetry
    coupled with weather degree days and customer building thermal characteristics.
    """
    company_key = customer["company"]
    company_info = OPERATING_TERRITORIES[company_key]
    rates = company_info["rates"]
    
    # 1. Generate 90-day daily weather curve
    lat = company_info["lat"]
    lon = company_info["lon"]
    weather_days = generate_90day_temperature_series(scenario_id, lat=lat, lon=lon)
    
    # 2. Building thermal characteristics
    sqft = customer["home_sqft"]
    insulation = customer["insulation"]
    
    if "Poor" in insulation:
        heat_loss_factor = 0.00095 * (sqft / 1800.0)
        cool_gain_factor = 0.00120 * (sqft / 1800.0)
    elif "Energy Star" in insulation:
        heat_loss_factor = 0.00040 * (sqft / 1800.0)
        cool_gain_factor = 0.00055 * (sqft / 1800.0)
    else:  # Average
        heat_loss_factor = 0.00065 * (sqft / 1800.0)
        cool_gain_factor = 0.00085 * (sqft / 1800.0)
        
    # Baseloads (water heater, cooking, electronics, refrigeration)
    base_gas_therm_per_hour = 0.015 * (customer["household_size"] / 3.0)
    base_elec_kwh_per_hour = 0.35 * (sqft / 1800.0) + (customer["household_size"] * 0.08)
    
    # Hourly Diurnal Multipliers (24 hours)
    # Peak morning 6-8 AM, dip midday 10-15, peak evening 17-21, sleep night
    diurnal_profile = [
        0.65, 0.60, 0.58, 0.58, 0.62, 0.85, 1.40, 1.55, 1.25, 0.95,
        0.80, 0.78, 0.82, 0.85, 0.90, 1.05, 1.25, 1.50, 1.65, 1.45,
        1.25, 1.05, 0.85, 0.70
    ]
    
    hourly_records = []
    daily_records = []
    
    start_date = datetime.now() - timedelta(days=89)
    start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
    
    for d_idx, day_w in enumerate(weather_days):
        day_date = start_date + timedelta(days=d_idx)
        d_avg_temp = day_w["avg_temp"]
        d_hdd = day_w["hdd"]
        d_cdd = day_w["cdd"]
        
        day_gas_total = 0.0
        day_elec_total = 0.0
        
        for h in range(24):
            # Hourly temp cycle: coldest at 5 AM, warmest at 3 PM
            hour_temp = d_avg_temp + 6.0 * np.sin((h - 9) * np.pi / 12.0)
            hour_hdd = max(0.0, 65.0 - hour_temp) / 24.0
            hour_cdd = max(0.0, hour_temp - 65.0) / 24.0
            
            d_mult = diurnal_profile[h]
            noise = np.random.normal(1.0, 0.05)
            
            # Gas consumption (Therms or CCF)
            if "Gas" in customer["fuel_type"]:
                eff_hdd = (hour_hdd * 0.66) if (customer.get("target_bill_profile") == "normal" and d_idx >= 60) else hour_hdd
                h_gas = (base_gas_therm_per_hour * d_mult + (eff_hdd * 24.0 * heat_loss_factor * 8.0)) * noise
                h_gas = max(0.01, round(h_gas, 4))
            else:
                h_gas = 0.0
                
            # Electric consumption (kWh)
            if "Electric" in customer["fuel_type"]:
                h_elec = (base_elec_kwh_per_hour * d_mult + (hour_cdd * 24.0 * cool_gain_factor * 12.0)) * noise
                h_elec = max(0.1, round(h_elec, 3))
            else:
                h_elec = 0.0
                
            day_gas_total += h_gas
            day_elec_total += h_elec
            
            # Costs
            if company_key == "APEX":
                h_gas_cost = h_gas * (rates["gas"]["delivery_charge_per_therm"] + rates["gas"]["commodity_gcr_per_therm"] + rates["gas"]["regulatory_rider_per_therm"])
                h_elec_cost = h_elec * (rates["electric"]["delivery_charge_per_kwh"] + rates["electric"]["fuel_cost_per_kwh"] + rates["electric"]["regulatory_rider_per_kwh"]) if "Electric" in customer["fuel_type"] else 0.0
            else:  # Apex Gas
                h_gas_cost = h_gas * (rates["gas"]["delivery_charge_per_ccf"] + rates["gas"]["commodity_sco_per_ccf"] + rates["gas"]["regulatory_rider_per_ccf"] + rates["gas"]["excise_tax_per_ccf"])
                h_elec_cost = 0.0
                
            timestamp_str = (day_date + timedelta(hours=h)).strftime("%Y-%m-%d %H:%M")
            hourly_records.append({
                "timestamp": timestamp_str,
                "day_index": d_idx,
                "hour": h,
                "temp_f": round(hour_temp, 1),
                "gas_volume": h_gas,
                "elec_kwh": h_elec,
                "gas_cost": round(h_gas_cost, 3),
                "elec_cost": round(h_elec_cost, 3),
                "total_cost": round(h_gas_cost + h_elec_cost, 3)
            })
            
        # Daily summary record
        daily_records.append({
            "day_index": d_idx,
            "date": day_date.strftime("%Y-%m-%d"),
            "display_date": day_date.strftime("%b %d"),
            "is_current_cycle": day_w["is_current_cycle"],
            "cycle_day": day_w["cycle_day"],
            "avg_temp": d_avg_temp,
            "high_temp": day_w.get("high_temp", round(d_avg_temp + 6.0, 1)),
            "low_temp": day_w.get("low_temp", round(d_avg_temp - 6.0, 1)),
            "hdd": d_hdd,
            "cdd": d_cdd,
            "gas_volume": round(day_gas_total, 2),
            "elec_kwh": round(day_elec_total, 2)
        })
        
    df_daily = pd.DataFrame(daily_records)
    df_hourly = pd.DataFrame(hourly_records)
    
    # 3. Calculate 3 billing cycles
    # Cycle 1: Days 0 to 29 (2 months ago)
    # Cycle 2: Days 30 to 59 (last month)
    # Cycle 3: Days 60 to 89 (current month, mid-cycle at day 76 = cycle day 16)
    c1_gas = df_daily.iloc[0:30]["gas_volume"].sum()
    c2_gas = df_daily.iloc[30:60]["gas_volume"].sum()
    
    c1_elec = df_daily.iloc[0:30]["elec_kwh"].sum()
    c2_elec = df_daily.iloc[30:60]["elec_kwh"].sum()
    
    # Baseline normal cycle (average of past 2 cycles)
    baseline_gas = (c1_gas + c2_gas) / 2.0
    baseline_elec = (c1_elec + c2_elec) / 2.0
    
    return {
        "customer": customer,
        "company_info": company_info,
        "scenario_id": scenario_id,
        "hourly_df": df_hourly,
        "daily_df": df_daily,
        "baseline_gas": round(baseline_gas, 1),
        "baseline_elec": round(baseline_elec, 1),
        "c1_gas": round(c1_gas, 1),
        "c2_gas": round(c2_gas, 1)
    }
