"""
NiSource BillSense - Weather Service & Scenario Generator
Integrates live real-time weather from Open-Meteo API and provides
instant presentation scenario profiles (Arctic Polar Vortex, Summer Heatwave, Mild Seasonal).
"""

import json
import urllib.request
import urllib.error
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from src.config import OPERATING_TERRITORIES

SCENARIOS = {
    "polar_vortex": {
        "id": "polar_vortex",
        "name": "❄️ Arctic Polar Vortex Freeze (Winter Gas Spike)",
        "season": "winter",
        "description": "Sub-zero arctic air mass hits Northern Indiana / Central Ohio. Consecutive days with lows of 2°F to -8°F, driving heating runtimes up 65%.",
        "baseline_temp": 34.0,
        "shock_event_days": (12, 18),
        "shock_temp_range": (2.0, 14.0),
        "target_utility": "Both (Ideal for NIPSCO Gas & Columbia Gas)"
    },
    "summer_heatwave": {
        "id": "summer_heatwave",
        "name": "☀️ Summer Heatwave Surge (Electric AC Peak)",
        "season": "summer",
        "description": "Prolonged high-humidity heat dome with highs reaching 96°F-102°F. Air conditioning units run nearly non-stop across Northern Indiana.",
        "baseline_temp": 74.0,
        "shock_event_days": (11, 17),
        "shock_temp_range": (94.0, 102.0),
        "target_utility": "NIPSCO Electric"
    },
    "mild_baseline": {
        "id": "mild_baseline",
        "name": "🍂 Mild Seasonal Normal (Stable Baseline)",
        "season": "shoulder",
        "description": "Temperate seasonal weather with minimal heating or cooling degree days. Serves as normal operational baseline.",
        "baseline_temp": 54.0,
        "shock_event_days": None,
        "shock_temp_range": (50.0, 62.0),
        "target_utility": "Both"
    },
    "live_realtime": {
        "id": "live_realtime",
        "name": "🌦️ Live Real-Time Weather (Open-Meteo API)",
        "season": "current",
        "description": "Fetched live from Open-Meteo API for customer's actual service coordinates.",
        "baseline_temp": 50.0,
        "shock_event_days": None,
        "shock_temp_range": None,
        "target_utility": "Both"
    }
}

def fetch_live_weather(lat: float, lon: float) -> Dict[str, Any]:
    """
    Fetch live current and hourly forecast weather from Open-Meteo API.
    Gracefully falls back to realistic defaults if network is offline.
    """
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
        f"&hourly=temperature_2m,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch&timezone=auto"
    )
    
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "NiSource-BillSense/1.0"})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))
            current = data.get("current", {})
            hourly = data.get("hourly", {})
            return {
                "source": "Open-Meteo Live API",
                "current_temp": current.get("temperature_2m", 55.0),
                "humidity": current.get("relative_humidity_2m", 60),
                "wind_speed": current.get("wind_speed_10m", 8.0),
                "weather_code": current.get("weather_code", 0),
                "hourly_temps": hourly.get("temperature_2m", [])[:72],
                "is_live": True
            }
    except Exception as e:
        return {
            "source": f"Local Fallback ({str(e)[:30]})",
            "current_temp": 52.0,
            "humidity": 55,
            "wind_speed": 7.5,
            "weather_code": 1,
            "hourly_temps": [52.0 + np.sin(i / 4.0) * 8.0 for i in range(72)],
            "is_live": False
        }

def compute_hdd(avg_daily_temp: float) -> float:
    """Heating Degree Days: measure of how much heating is required (base 65°F)."""
    return max(0.0, 65.0 - avg_daily_temp)

def compute_cdd(avg_daily_temp: float) -> float:
    """Cooling Degree Days: measure of how much air conditioning is required (base 65°F)."""
    return max(0.0, avg_daily_temp - 65.0)

def generate_90day_temperature_series(scenario_id: str, lat: float = 41.5934, lon: float = -87.3464) -> List[Dict[str, Any]]:
    """
    Generates 90 days of daily weather records (Days -89 to Day 0 = today, mid-cycle at day 16 of current cycle).
    Includes daily average, high, low, HDD, and CDD.
    """
    np.random.seed(42)  # For consistent, reproducible demo patterns
    scenario = SCENARIOS.get(scenario_id, SCENARIOS["polar_vortex"])
    
    # Days 0 to 59 = Past 2 billing cycles (baseline months)
    # Days 60 to 89 = Current billing cycle (30 days), today is day 76 (Day 16 of cycle)
    days_data = []
    base_date = datetime.now() - timedelta(days=89)
    
    if scenario_id == "live_realtime":
        live = fetch_live_weather(lat, lon)
        live_curr = live.get("current_temp", 50.0)
        base_temp = live_curr
    else:
        base_temp = scenario["baseline_temp"]
        
    for day_idx in range(90):
        current_date = base_date + timedelta(days=day_idx)
        is_current_cycle = day_idx >= 60
        cycle_day_num = (day_idx - 60) + 1 if is_current_cycle else None
        
        # Realistic seasonal progression across 3 months (90 days)
        if scenario_id == "polar_vortex":
            # Month 1 (Nov): ~48°F, Month 2 (Dec): ~38°F, Month 3 (Jan): ~26°F base
            month_progression = (day_idx / 89.0) * -22.0
            base_temp = 48.0 + month_progression
        elif scenario_id == "summer_heatwave":
            # Month 1 (May): ~68°F, Month 2 (Jun): ~76°F, Month 3 (Jul): ~84°F base
            month_progression = (day_idx / 89.0) * 16.0
            base_temp = 68.0 + month_progression
        elif scenario_id == "live_realtime":
            base_temp = 52.0 + np.sin(day_idx / 12.0) * 4.0
        else: # mild_baseline
            base_temp = 54.0 + np.sin(day_idx / 15.0) * 3.0
            
        daily_noise = np.random.normal(0, 2.5)
        avg_temp = base_temp + daily_noise
        
        # Inject scenario shock during current billing cycle (days 12 to 18)
        if scenario_id == "polar_vortex" and is_current_cycle and 12 <= cycle_day_num <= 18:
            peak_day = 15
            dist = abs(cycle_day_num - peak_day)
            arctic_chill = 22.0 - (dist * 3.5)
            avg_temp = max(4.0, avg_temp - arctic_chill)
        elif scenario_id == "summer_heatwave" and is_current_cycle and 11 <= cycle_day_num <= 17:
            peak_day = 14
            dist = abs(cycle_day_num - peak_day)
            heat_surge = 18.0 - (dist * 2.8)
            avg_temp = min(100.0, avg_temp + heat_surge)
            
        high_temp = avg_temp + np.random.uniform(5.0, 9.0)
        low_temp = avg_temp - np.random.uniform(5.0, 9.0)
        
        hdd = compute_hdd(avg_temp)
        cdd = compute_cdd(avg_temp)
        
        days_data.append({
            "day_index": day_idx,
            "date": current_date.strftime("%Y-%m-%d"),
            "display_date": current_date.strftime("%b %d"),
            "is_current_cycle": is_current_cycle,
            "cycle_day": cycle_day_num,
            "avg_temp": round(avg_temp, 1),
            "high_temp": round(high_temp, 1),
            "low_temp": round(low_temp, 1),
            "hdd": round(hdd, 1),
            "cdd": round(cdd, 1)
        })
        
    return days_data
