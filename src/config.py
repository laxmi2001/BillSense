"""
BillSense - Configuration & Official Utility Metadata
Contains operating company rates, branding, and assistance program guidelines
for Apex Power & Gas (Indiana) and Apex Gas (Ohio).
"""

from typing import Dict, Any

# Design Palette
COLORS = {
    "brand_navy": "#0A2540",
    "brand_blue": "#004B87",
    "primary_blue": "#004B87",
    "columbia_blue": "#005A9C",
    "apex_gas_blue": "#005A9C",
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
    "APEX": {
        "company_name": "Apex Power & Gas",
        "state": "IN",
        "primary_city": "Gary, IN",
        "lat": 41.5934,
        "lon": -87.3464,
        "secondary_cities": ["Gary, IN", "Hammond, IN", "Valparaiso, IN", "South Bend, IN"],
        "primary_fuel": "Dual Fuel (Gas & Electric)",
        "brand_color": COLORS["brand_blue"],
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
                "id": "apex_budget_plan",
                "name": "Apex Equal Payment Budget Plan",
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
                "id": "apex_hardship",
                "name": "Customer Hardship Assistance Program",
                "description": "Partnered with local community agencies for customers experiencing sudden financial hardship or medical crisis.",
                "eligibility_type": "Hardship / Crisis Review",
                "income_limit_pct_fpl": 250,
                "grant_range": [150, 400],
                "benefit_summary": "Up to $400 emergency crisis credit applied to past-due or current balances.",
                "type": "Utility Crisis Fund"
            },
            {
                "id": "apex_flexible_arrangement",
                "name": "Flexible Payment Arrangement",
                "description": "Spreads your current overdue or spike balance across 3 to 6 monthly installments with zero late fees and active shutoff hold.",
                "eligibility_type": "Universal Residential",
                "income_limit_pct_fpl": None,
                "benefit_summary": "Immediate disconnection protection + 3-6 month installment repayment.",
                "type": "Payment Agreement"
            }        ],
        "official_energy_rebates": [
            {
                "id": "smart_thermostat_rebate",
                "name": "Smart Wi-Fi Thermostat Instant Rebate",
                "rebate_amount": 75.00,
                "annual_savings": 180.00,
                "monthly_savings": 15.00,
                "qualifying_models": "Google Nest, Ecobee Smart, Honeywell Home (Energy Star)",
                "type": "Instant Retail / Bill Credit",
                "description": "Instant $75 cash-back rebate on certified smart thermostats. Smart setback algorithms automatically adjust temperatures during sleep and away hours, reducing winter heating bills by 10%–15%.",
                "eligibility_type": "Universal Residential (All Customers)",
                "benefit_summary": "$75 upfront rebate + ~$180/yr ongoing energy savings.",
                "action_label": "Claim $75 Thermostat Rebate"
            },
            {
                "id": "high_eff_furnace_rebate",
                "name": "High-Efficiency 96%+ Gas Furnace Rebate",
                "rebate_amount": 500.00,
                "annual_savings": 340.00,
                "monthly_savings": 28.00,
                "qualifying_models": ">=96% AFUE condensing gas furnaces installed by licensed contractors",
                "type": "Direct Equipment Rebate Check",
                "description": "Receive $500 direct cash rebate when replacing older standard 80% furnaces with high-efficiency 96%+ condensing systems, permanently lowering winter heating consumption.",
                "eligibility_type": "Universal Residential Gas Customers",
                "benefit_summary": "$500 direct cash-back check + ~$340/yr permanent gas savings.",
                "action_label": "Claim $500 Furnace Rebate"
            },
            {
                "id": "attic_insulation_rebate",
                "name": "Home Weatherization & Attic Air Sealing Incentive",
                "rebate_amount": 600.00,
                "annual_savings": 260.00,
                "monthly_savings": 22.00,
                "qualifying_models": "Attic insulation upgraded to R-49+ with professional blower-door air sealing",
                "type": "Energy Efficiency Grant",
                "description": "Covers up to $600 towards professional attic air sealing and insulation to stop heated indoor air from escaping through ceiling bypasses during freezing cold snaps.",
                "eligibility_type": "Universal Residential (Homeowners & Landlords)",
                "benefit_summary": "$600 instant contractor discount + ~$260/yr heating bill reduction.",
                "action_label": "Claim $600 Weatherization Incentive"
            },
            {
                "id": "heat_pump_water_heater_rebate",
                "name": "Hybrid Heat Pump Water Heater Rebate",
                "rebate_amount": 400.00,
                "annual_savings": 220.00,
                "monthly_savings": 18.00,
                "qualifying_models": "Energy Star hybrid heat pump water heaters (UEF >= 3.3)",
                "type": "Direct Equipment Rebate",
                "description": "Provides $400 cash back for upgrading traditional electric resistance tanks to hybrid electric heat pump technology, using up to 70% less electricity.",
                "eligibility_type": "Universal Dual-Fuel / Electric Customers",
                "benefit_summary": "$400 cash back + ~$220/yr electric savings.",
                "action_label": "Claim $400 Water Heater Rebate"
            }
        ]
    },
    "COLUMBIA_GAS": {
        "company_name": "Apex Gas",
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
                "id": "apex_gas_budget_plan",
                "name": "Apex Gas Budget Payment Plan",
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
                "id": "apex_warmchoice",
                "name": "Apex WarmChoice Weatherization",
                "description": "Free energy inspection, attic/wall insulation, air sealing, and high-efficiency furnace repairs or replacement at no cost.",
                "eligibility_type": "Income-Qualified (<= 200% Federal Poverty Guidelines)",
                "income_limit_pct_fpl": 200,
                "benefit_summary": "100% free home weatherization & furnace upgrade to reduce ongoing gas consumption by up to 30%.",
                "type": "Energy Efficiency Grant"
            }        ],
        "official_energy_rebates": [
            {
                "id": "smart_thermostat_rebate",
                "name": "Smart Wi-Fi Thermostat Instant Rebate",
                "rebate_amount": 75.00,
                "annual_savings": 180.00,
                "monthly_savings": 15.00,
                "qualifying_models": "Google Nest, Ecobee, Honeywell Home (Energy Star certified)",
                "type": "Instant Retail / Bill Credit",
                "description": "Instant $75 cash-back rebate on certified smart thermostats. Automatically adjusts nighttime temperatures during sub-zero polar vortex events without sacrificing comfort.",
                "eligibility_type": "Universal Residential (All Customers)",
                "benefit_summary": "$75 upfront discount + ~$180/yr ongoing gas heating savings.",
                "action_label": "Claim $75 Thermostat Rebate"
            },
            {
                "id": "high_eff_furnace_rebate",
                "name": "High-Efficiency 96%+ Gas Furnace Rebate",
                "rebate_amount": 500.00,
                "annual_savings": 340.00,
                "monthly_savings": 28.00,
                "qualifying_models": ">=96% AFUE condensing gas furnace installed by licensed trade ally",
                "type": "Direct Equipment Rebate Check",
                "description": "Cash rebate up to $500 for replacing an older standard furnace with a qualifying 96%+ AFUE condensing furnace, significantly reducing natural gas CCF consumption.",
                "eligibility_type": "Universal Residential Gas Customers",
                "benefit_summary": "$500 direct cash-back check + ~$340/yr gas reduction.",
                "action_label": "Claim $500 Furnace Rebate"
            },
            {
                "id": "attic_insulation_rebate",
                "name": "Home Weatherization & Attic Air Sealing Incentive",
                "rebate_amount": 600.00,
                "annual_savings": 260.00,
                "monthly_savings": 22.00,
                "qualifying_models": "Attic insulation upgraded to R-49+ with professional air sealing",
                "type": "Energy Efficiency Grant",
                "description": "Covers up to $600 towards professional attic air sealing and insulation to eliminate thermal bypasses and structural heat loss throughout Ohio winters.",
                "eligibility_type": "Universal Residential (Homeowners & Landlords)",
                "benefit_summary": "$600 instant contractor discount + ~$260/yr lower bills.",
                "action_label": "Claim $600 Weatherization Incentive"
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
