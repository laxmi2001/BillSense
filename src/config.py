"""
NiSource BillSense - Configuration & Official Utility Metadata
Contains official NiSource operating company rates, branding, and assistance program guidelines
for NIPSCO (Indiana) and Columbia Gas (Ohio).
"""

from typing import Dict, Any

# NiSource Official Design Palette
COLORS = {
    "nisource_navy": "#0A2540",
    "nipsco_blue": "#004B87",
    "columbia_blue": "#005A9C",
    "accent_cyan": "#00A3E0",
    "energy_green": "#28A745",
    "warning_amber": "#F59E0B",
    "alert_red": "#DC2626",
    "neutral_dark": "#1F2937",
    "neutral_gray": "#6B7280",
    "neutral_light": "#F3F4F6",
    "card_bg": "#FFFFFF",
    "chart_grid": "#E5E7EB",
}

# Geolocation Coordinates for Real-Time Weather
OPERATING_TERRITORIES = {
    "NIPSCO": {
        "company_name": "Northern Indiana Public Service Company (NIPSCO)",
        "state": "IN",
        "primary_city": "Gary, IN",
        "lat": 41.5934,
        "lon": -87.3464,
        "secondary_cities": ["Merrillville, IN", "Hammond, IN", "Valparaiso, IN", "South Bend, IN"],
        "primary_fuel": "Dual Fuel (Gas & Electric)",
        "brand_color": COLORS["nipsco_blue"],
        "rates": {
            "gas": {
                "customer_charge": 14.50,       # Monthly fixed base charge ($)
                "delivery_charge_per_therm": 0.32, # Distribution charge per Therm ($)
                "commodity_gcr_per_therm": 0.48,   # Gas Cost Recovery supply charge ($)
                "regulatory_rider_per_therm": 0.08,# Energy efficiency, tracker riders ($)
                "sales_tax_pct": 0.07              # Indiana 7% sales tax
            },
            "electric": {
                "customer_charge": 12.00,       # Monthly fixed base charge ($)
                "delivery_charge_per_kwh": 0.055,  # Delivery transmission & distribution ($)
                "fuel_cost_per_kwh": 0.085,        # Fuel Adjustment Clause commodity ($)
                "regulatory_rider_per_kwh": 0.015, # Environmental & tracker riders ($)
                "sales_tax_pct": 0.07              # Indiana 7% sales tax
            }
        },
        "official_assistance_programs": [
            {
                "id": "nipsco_budget_plan",
                "name": "NIPSCO Equal Payment Budget Plan",
                "description": "Levelizes your 12-month annual energy costs into predictable, equal monthly payments. Spreads high winter heating spikes over 12 months.",
                "eligibility_type": "Universal (All Residential Customers)",
                "income_limit_pct_fpl": None,
                "benefit_summary": "Replaces volatile mid-cycle spike with levelized 12-month installment.",
                "type": "Budgeting"
            },
            {
                "id": "indiana_eap",
                "name": "Indiana Energy Assistance Program (EAP / LIHEAP)",
                "description": "State-administered through IHCDA and local Community Action Agencies. Provides one-time direct credits to heating/electric utility accounts for qualifying households.",
                "eligibility_type": "Income-Qualified (<= 60% State Median Income)",
                "income_limit_pct_fpl": 200,
                "grant_range": [300, 650],
                "benefit_summary": "$300 to $650 direct grant applied directly to utility account.",
                "type": "Government Grant"
            },
            {
                "id": "nipsco_hardship",
                "name": "NIPSCO Customer Hardship Program",
                "description": "Partnered with local community agencies for customers experiencing sudden financial hardship or medical crisis.",
                "eligibility_type": "Hardship / Crisis Review",
                "income_limit_pct_fpl": 250,
                "grant_range": [150, 400],
                "benefit_summary": "Up to $400 emergency crisis credit applied to past-due or current balances.",
                "type": "Utility Crisis Fund"
            },
            {
                "id": "nipsco_flexible_arrangement",
                "name": "NIPSCO Flexible Payment Arrangement",
                "description": "Spreads your current overdue or spike balance across 3 to 6 monthly installments with zero late fees and active shutoff hold.",
                "eligibility_type": "Universal Residential",
                "income_limit_pct_fpl": None,
                "benefit_summary": "Immediate disconnection protection + 3-6 month installment repayment.",
                "type": "Payment Agreement"
            }
        ]
    },
    "COLUMBIA_GAS": {
        "company_name": "Columbia Gas of Ohio",
        "state": "OH",
        "primary_city": "Columbus, OH",
        "lat": 39.9612,
        "lon": -82.9988,
        "secondary_cities": ["Springfield, OH", "Mansfield, OH", "Toledo, OH", "Athens, OH"],
        "primary_fuel": "Natural Gas Distribution",
        "brand_color": COLORS["columbia_blue"],
        "rates": {
            "gas": {
                "customer_charge": 18.25,        # Monthly fixed customer charge ($)
                "delivery_charge_per_ccf": 0.34,  # Distribution delivery charge per CCF ($)
                "commodity_sco_per_ccf": 0.46,    # Standard Choice Offer gas supply ($)
                "regulatory_rider_per_ccf": 0.11, # Infrastructure Replacement (IRP) + PIPP riders ($)
                "excise_tax_per_ccf": 0.03        # Ohio MCF excise tax
            }
        },
        "official_assistance_programs": [
            {
                "id": "columbia_budget_plan",
                "name": "Columbia Gas Budget Payment Plan",
                "description": "Calculates monthly payments based on past 12-month usage and projected gas prices, eliminating sharp seasonal heating spikes.",
                "eligibility_type": "Universal (All Residential Customers)",
                "income_limit_pct_fpl": None,
                "benefit_summary": "Stable, levelized monthly billing with annual August true-up.",
                "type": "Budgeting"
            },
            {
                "id": "ohio_pipp_plus",
                "name": "Ohio PIPP Plus (Percentage of Income Payment Plan Plus)",
                "description": "Official PUCO-regulated program. Caps gas heating payment at exactly 5% of gross monthly household income (or $10 minimum). Every on-time monthly payment earns an additional credit toward past debt!",
                "eligibility_type": "Income-Qualified (<= 175% Federal Poverty Guidelines)",
                "income_limit_pct_fpl": 175,
                "benefit_summary": "Gas bill capped at 5% of monthly income + 1/24th debt forgiveness per on-time payment.",
                "type": "Income-Capped Plan"
            },
            {
                "id": "ohio_heap",
                "name": "Ohio HEAP & Winter Crisis Emergency Fund",
                "description": "State of Ohio Home Energy Assistance Program providing direct account relief credits, plus emergency winter crisis help to avoid service disconnects.",
                "eligibility_type": "Income-Qualified (<= 175% Federal Poverty Guidelines)",
                "income_limit_pct_fpl": 175,
                "grant_range": [175, 450],
                "benefit_summary": "$175 to $450 direct credit to heating account.",
                "type": "Government Grant"
            },
            {
                "id": "columbia_warmchoice",
                "name": "Columbia Gas WarmChoice Weatherization",
                "description": "Free energy inspection, attic/wall insulation, air sealing, and high-efficiency furnace repairs or replacement at no cost.",
                "eligibility_type": "Income-Qualified (<= 200% Federal Poverty Guidelines)",
                "income_limit_pct_fpl": 200,
                "benefit_summary": "100% free home weatherization & furnace upgrade to reduce ongoing gas consumption by up to 30%.",
                "type": "Energy Efficiency Grant"
            }
        ]
    }
}

# Federal Poverty Level (FPL) Guidelines (2025/2026 Annual Base)
FPL_GUIDELINES_2025 = {
    1: 15650,
    2: 21150,
    3: 26650,
    4: 32150,
    5: 37650,
    6: 43150,
    7: 48650,
    8: 54150
}
FPL_ADDITIONAL_PER_PERSON = 5500

# 60% State Median Income (Indiana EAP Benchmark 2025/2026)
INDIANA_60_PCT_SMI = {
    1: 33200,
    2: 43400,
    3: 53600,
    4: 63800,
    5: 74000,
    6: 84200
}

def get_fpl_annual(household_size: int) -> float:
    """Calculate 100% FPL baseline for a given household size."""
    if household_size in FPL_GUIDELINES_2025:
        return float(FPL_GUIDELINES_2025[household_size])
    if household_size > 8:
        return float(FPL_GUIDELINES_2025[8] + (household_size - 8) * FPL_ADDITIONAL_PER_PERSON)
    return float(FPL_GUIDELINES_2025[1])
