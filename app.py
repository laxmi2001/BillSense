"""
NiSource BillSense – Proactive Bill Shock & Energy Assistance Copilot
NiSource & TCS AI Ideathon Functional Prototype
Operating Companies: NIPSCO (Northern Indiana) & Columbia Gas (Ohio)
"""

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import os
from datetime import datetime

# Import BillSense Core Modules
from src.config import COLORS, OPERATING_TERRITORIES, get_fpl_annual
from src.weather_service import SCENARIOS, fetch_live_weather
from src.data_generator import (
    get_customer_roster,
    create_custom_customer,
    generate_customer_ami_telemetry
)
from src.forecaster import calculate_mid_cycle_forecast
from src.assistance_engine import (
    evaluate_assistance_eligibility,
    simulate_enrollment
)
from src.copilot import query_copilot, SUGGESTED_PROMPTS
from src.ui_components import (
    create_consumption_temperature_chart,
    create_bill_decomposition_waterfall,
    create_peer_comparison_chart,
    create_annual_budget_comparison_chart,
    create_dynamic_burn_rate_chart
)
from src.suite_shared import init_suite_session_state
from src.account_health import render_account_health_tab
from src.account_shield import render_account_shield_tab
from src.moving_concierge import render_moving_concierge_tab
from src.home_pulse import render_home_pulse_tab

# -------------------------------------------------------------
# Streamlit Page Setup & Styling
# -------------------------------------------------------------
st.set_page_config(
    page_title="NiSource BillSense | Proactive Energy Copilot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize Multi-Concept Suite Session State
init_suite_session_state(st.session_state)

# Custom CSS for Authentic NIPSCO Website / Customer Portal UI
st.markdown("""
<style>
    /* -------------------------------------------------------------
       THEME & COLOR LOCK: Prevent text from turning white in dark mode
       ------------------------------------------------------------- */
    :root, [data-theme="dark"], [data-theme="light"], .stApp {
        --text-color: #1F2937 !important;
        --background-color: #F4F6F9 !important;
        --secondary-background-color: #FFFFFF !important;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"], section.main {
        background-color: #F4F6F9 !important;
        color: #1F2937 !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
    }
    
    .block-container {
        padding-top: 0.75rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1640px !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
    }

    /* -------------------------------------------------------------
       DISABLE STREAMLIT HEADER & OFF-CANVAS SIDEBAR COMPLETELY
       ------------------------------------------------------------- */
    #MainMenu,
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    footer,
    section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    button[aria-label="Expand sidebar"] {
        display: none !important;
        visibility: hidden !important;
        height: 0px !important;
    }

    /* -------------------------------------------------------------
       IN-PAGE UNTITLED UI SIDEBAR STYLING
       ------------------------------------------------------------- */
    [class*="st-key-nav_sidebar_container"],
    .inpage-sidebar-card {
        background-color: #FFFFFF !important;
        border: 1px solid #D8DFE6 !important;
        border-radius: 12px !important;
        padding: 18px 16px 30px 16px !important;
        box-shadow: 0 2px 10px rgba(0, 75, 135, 0.04) !important;
        margin-bottom: 24px !important;
    }
    @media (min-width: 992px) {
        [class*="st-key-nav_sidebar_container"],
        .inpage-sidebar-card {
            position: sticky !important;
            top: 16px !important;
            z-index: 10 !important;
        }
    }

    /* Transform In-Page Radio into Untitled UI Navigation Pills */
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] > div[role="radiogroup"],
    .inpage-sidebar-card [data-testid="stRadio"] > div[role="radiogroup"] {
        gap: 4px !important;
        display: flex !important;
        flex-direction: column !important;
    }

    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label,
    .inpage-sidebar-card [data-testid="stRadio"] label {
        display: flex !important;
        align-items: center !important;
        padding: 10px 14px !important;
        border-radius: 8px !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        color: #344054 !important;
        background-color: transparent !important;
        border: 1px solid transparent !important;
        cursor: pointer !important;
        transition: all 0.15s ease-in-out !important;
        margin-bottom: 2px !important;
        width: 100% !important;
    }

    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label p,
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label span,
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label div,
    .inpage-sidebar-card [data-testid="stRadio"] label p,
    .inpage-sidebar-card [data-testid="stRadio"] label span,
    .inpage-sidebar-card [data-testid="stRadio"] label div {
        color: #344054 !important;
        font-weight: 500 !important;
        font-size: 13.5px !important;
        margin: 0 !important;
    }

    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:hover,
    .inpage-sidebar-card [data-testid="stRadio"] label:hover {
        background-color: #F8FAFC !important;
        border-color: #E2E8F0 !important;
    }

    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:hover p,
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:hover span,
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:hover div,
    .inpage-sidebar-card [data-testid="stRadio"] label:hover p,
    .inpage-sidebar-card [data-testid="stRadio"] label:hover span,
    .inpage-sidebar-card [data-testid="stRadio"] label:hover div {
        color: #004B87 !important;
    }

    /* Active Selected Nav Item (Untitled UI active pill state) */
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:has(input:checked),
    .inpage-sidebar-card [data-testid="stRadio"] label:has(input:checked) {
        background-color: #EFF6FF !important;
        border: 1px solid #BAE6FD !important;
        box-shadow: 0 1px 3px rgba(0, 75, 135, 0.08) !important;
    }

    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:has(input:checked) p,
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:has(input:checked) span,
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] label:has(input:checked) div,
    .inpage-sidebar-card [data-testid="stRadio"] label:has(input:checked) p,
    .inpage-sidebar-card [data-testid="stRadio"] label:has(input:checked) span,
    .inpage-sidebar-card [data-testid="stRadio"] label:has(input:checked) div {
        color: #004B87 !important;
        font-weight: 700 !important;
    }

    /* Hide default radio input circles */
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] input[type="radio"],
    .inpage-sidebar-card [data-testid="stRadio"] input[type="radio"] {
        display: none !important;
    }
    [class*="st-key-nav_sidebar_container"] [data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child,
    .inpage-sidebar-card [data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }

    /* Scoped Markdown Typography (prevents dark custom cards & footer from being corrupted) */
    .stMarkdown > p,
    .stMarkdown > ul,
    .stMarkdown > ol,
    [data-testid="stMarkdownContainer"] > p,
    [data-testid="stMarkdownContainer"] > ul,
    [data-testid="stMarkdownContainer"] > ol {
        color: #334155 !important;
    }

    [data-testid="stMarkdownContainer"] > h1,
    [data-testid="stMarkdownContainer"] > h2,
    [data-testid="stMarkdownContainer"] > h3,
    [data-testid="stMarkdownContainer"] > h4,
    [data-testid="stMarkdownContainer"] > h5,
    [data-testid="stMarkdownContainer"] > h6 {
        color: #002D54 !important;
    }

    /* Widget Labels */
    label, [data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p {
        color: #1E293B !important;
        font-weight: 600 !important;
    }

    /* Alerts and notification callouts */
    [data-testid="stAlert"] * {
        color: #1F2937 !important;
    }
    [data-testid="stAlert"] code {
        color: #004B87 !important;
        background-color: #F1F5F9 !important;
    }
    
    /* -------------------------------------------------------------
       TAB NAVIGATION: Completely remove orange bars & keep ONLY blue line
       ------------------------------------------------------------- */
    [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-highlight"],
    div[data-baseweb="tab-highlight"] {
        display: none !important;
        background-color: transparent !important;
        background: transparent !important;
        height: 0px !important;
        width: 0px !important;
        border: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }

    [data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-border"],
    div[data-baseweb="tab-border"] {
        display: none !important;
        background-color: transparent !important;
        height: 0px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px !important;
        border-bottom: 2px solid #E2E8F0 !important;
        background-color: #FFFFFF !important;
        padding: 8px 12px 0 12px !important;
        border-radius: 8px 8px 0 0 !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03) !important;
    }

    .stTabs button[data-baseweb="tab"] {
        font-size: 14px !important;
        font-weight: 600 !important;
        color: #475569 !important;
        padding: 10px 18px !important;
        border-radius: 6px 6px 0 0 !important;
        border: none !important;
        border-bottom: 3px solid transparent !important;
        background-color: transparent !important;
        transition: all 0.15s ease-in-out !important;
    }

    .stTabs button[data-baseweb="tab"] * {
        color: #475569 !important;
    }

    .stTabs button[data-baseweb="tab"]:hover {
        color: #004B87 !important;
        background-color: #F8FAFC !important;
    }
    .stTabs button[data-baseweb="tab"]:hover * {
        color: #004B87 !important;
    }

    /* Active tab gets ONLY clean NIPSCO Blue bottom line */
    .stTabs button[data-baseweb="tab"][aria-selected="true"] {
        color: #004B87 !important;
        background-color: #EFF6FF !important;
        border-bottom: 3px solid #0072CE !important;
    }

    .stTabs button[data-baseweb="tab"][aria-selected="true"] * {
        color: #004B87 !important;
        font-weight: 700 !important;
    }
    
    /* -------------------------------------------------------------
       METRIC CARDS: Consistent dark text on white cards
       ------------------------------------------------------------- */
    .stMetric {
        background-color: #FFFFFF !important;
        border: 1px solid #D8DFE6 !important;
        border-top: 3px solid #004B87 !important;
        padding: 14px 18px !important;
        border-radius: 6px !important;
        box-shadow: 0 1px 4px rgba(0,0,0,0.04) !important;
    }
    [data-testid="stMetric"] * {
        color: #1E293B !important;
    }
    [data-testid="stMetricLabel"] *, 
    [data-testid="stMetricLabel"] p, 
    [data-testid="stMetricLabel"] label,
    [data-testid="stMetricLabel"] div {
        color: #475569 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"] *, 
    [data-testid="stMetricValue"] div {
        color: #0F172A !important;
        font-weight: 700 !important;
        font-size: 26px !important;
    }
    
    /* -------------------------------------------------------------
       ALERT BANNERS: Strict contrast lock
       ------------------------------------------------------------- */
    .alert-banner-severe {
        background: linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%) !important;
        border-left: 6px solid #DC2626 !important;
        padding: 16px 20px !important;
        border-radius: 8px !important;
        margin-bottom: 20px !important;
        box-shadow: 0 2px 4px rgba(220, 38, 38, 0.08) !important;
    }
    .alert-banner-severe, .alert-banner-severe p, .alert-banner-severe span, .alert-banner-severe div {
        color: #374151 !important;
    }
    .alert-banner-severe h3 {
        color: #991B1B !important;
    }
    .alert-banner-severe b, .alert-banner-severe strong {
        color: #7F1D1D !important;
    }

    .alert-banner-moderate {
        background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%) !important;
        border-left: 6px solid #F59E0B !important;
        padding: 16px 20px !important;
        border-radius: 8px !important;
        margin-bottom: 20px !important;
        box-shadow: 0 2px 4px rgba(245, 158, 11, 0.08) !important;
    }
    .alert-banner-moderate, .alert-banner-moderate p, .alert-banner-moderate span, .alert-banner-moderate div {
        color: #374151 !important;
    }
    .alert-banner-moderate h3 {
        color: #92400E !important;
    }
    .alert-banner-moderate b, .alert-banner-moderate strong {
        color: #78350F !important;
    }

    .alert-banner-normal {
        background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%) !important;
        border-left: 6px solid #10B981 !important;
        padding: 16px 20px !important;
        border-radius: 8px !important;
        margin-bottom: 20px !important;
    }
    .alert-banner-normal, .alert-banner-normal p, .alert-banner-normal span, .alert-banner-normal div {
        color: #374151 !important;
    }
    .alert-banner-normal h3 {
        color: #065F46 !important;
    }
    .alert-banner-normal b, .alert-banner-normal strong {
        color: #064E3B !important;
    }
    
    /* -------------------------------------------------------------
       NIPSCO HEADER & HERO ACCOUNT CARD
       ------------------------------------------------------------- */
    .nipsco-topbar {
        background-color: #002D54 !important;
        color: #E2E8F0 !important;
        padding: 7px 20px !important;
        font-size: 12px !important;
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        border-radius: 8px 8px 0 0 !important;
        border-bottom: 1px solid rgba(255,255,255,0.1) !important;
    }
    .nipsco-parent-tag {
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
        color: #93C5FD !important;
    }
    .nipsco-hotline {
        color: #FDE047 !important;
        font-weight: 600 !important;
    }
    .nipsco-top-link {
        color: #E2E8F0 !important;
        text-decoration: none !important;
    }
    .nipsco-top-link:hover {
        color: #FFFFFF !important;
        text-decoration: underline !important;
    }
    
    /* -------------------------------------------------------------
       NIPSCO NAVBAR & HEADER DROPDOWN (ELEVATED "POP-UP" VISUAL LOOK)
       ------------------------------------------------------------- */
    div[data-testid="stHorizontalBlock"]:has(.nipsco-popup-dropdown) {
        align-items: center !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.nipsco-navbar-left) {
        background-color: #FFFFFF !important;
        padding: 8px 22px !important;
        border-bottom: 3px solid #004B87 !important;
        box-shadow: 0 4px 10px rgba(0, 75, 135, 0.07) !important;
        align-items: center !important;
        margin-bottom: 0px !important;
        border-radius: 0 !important;
    }
    
    .nipsco-navbar-left {
        display: flex !important;
        align-items: center !important;
        gap: 28px !important;
    }
    .nipsco-nav-menu {
        display: flex !important;
        align-items: center !important;
        gap: 22px !important;
        flex-wrap: wrap !important;
    }
    .nipsco-nav-link {
        font-size: 13.5px !important;
        font-weight: 600 !important;
        color: #374151 !important;
        padding: 6px 2px !important;
        text-decoration: none !important;
        white-space: nowrap !important;
    }
    .nipsco-nav-link-active {
        color: #004B87 !important;
        border-bottom: 3px solid #0072CE !important;
        padding-bottom: 5px !important;
    }

    /* -------------------------------------------------------------
       ELEVATED "POP-UP" VISUAL LOOK FOR BOTH DROPDOWNS
       (Customer Profile & Weather Simulation Dropdowns)
       ------------------------------------------------------------- */
    .nipsco-popup-dropdown {
        display: flex !important;
        justify-content: flex-end !important;
        width: 100% !important;
    }
    .nipsco-popup-dropdown div[data-testid="stSelectbox"] {
        margin-bottom: 0 !important;
        width: 100% !important;
    }
    .nipsco-popup-dropdown div[data-baseweb="select"] > div {
        background: #FFFFFF !important;
        border: 1.5px solid #0072CE !important;
        border-radius: 22px !important;
        font-size: 13px !important;
        font-weight: 700 !important;
        color: #004B87 !important;
        box-shadow: 0 4px 14px rgba(0, 75, 135, 0.16), 0 1px 3px rgba(0, 0, 0, 0.08) !important;
        min-height: 38px !important;
        height: 38px !important;
        cursor: pointer !important;
        transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
        padding-left: 14px !important;
        padding-right: 10px !important;
    }
    .nipsco-popup-dropdown div[data-baseweb="select"] > div:hover {
        border-color: #003366 !important;
        background-color: #F8FAFC !important;
        box-shadow: 0 6px 18px rgba(0, 75, 135, 0.24), 0 2px 5px rgba(0, 0, 0, 0.1) !important;
        transform: translateY(-1.5px) !important;
    }
    .nipsco-popup-dropdown div[data-baseweb="select"] * {
        color: #004B87 !important;
        font-weight: 700 !important;
        font-size: 13px !important;
    }
    .nipsco-popup-dropdown div[data-baseweb="select"] svg {
        fill: #0072CE !important;
    }

    /* Elevated Floating Menu List Popup */
    ul[data-baseweb="menu"] {
        background-color: #FFFFFF !important;
        border-radius: 10px !important;
        box-shadow: 0 12px 28px rgba(0, 45, 84, 0.2), 0 3px 8px rgba(0, 0, 0, 0.08) !important;
        border: 1.5px solid #CBD5E1 !important;
        padding: 6px !important;
    }
    ul[data-baseweb="menu"] li {
        color: #1E293B !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        padding: 9px 14px !important;
        border-radius: 6px !important;
        margin-bottom: 2px !important;
        transition: background 0.15s ease !important;
    }
    ul[data-baseweb="menu"] li:hover,
    ul[data-baseweb="menu"] li[aria-selected="true"] {
        background-color: #EFF6FF !important;
        color: #004B87 !important;
        font-weight: 700 !important;
    }

    /* Breadcrumbs Bar Row with Directly Stacked Weather Dropdown Below Profile */
    div[data-testid="stHorizontalBlock"]:has(.nipsco-breadcrumbs-container) {
        background-color: #EAEEF3 !important;
        padding: 6px 18px !important;
        border-radius: 0 0 6px 6px !important;
        border: 1px solid #E2E8F0 !important;
        border-top: none !important;
        align-items: center !important;
        margin-bottom: 18px !important;
    }
    .nipsco-breadcrumbs-container {
        font-size: 12px !important;
        color: #64748B !important;
    }
    .nipsco-breadcrumbs-container a {
        color: #004B87 !important;
        text-decoration: none !important;
        font-weight: 500 !important;
    }

    .nipsco-account-card {
        background-color: #FFFFFF !important;
        border: 1px solid #D8DFE6 !important;
        border-left: 6px solid #004B87 !important;
        border-radius: 8px !important;
        padding: 18px 22px !important;
        margin-bottom: 22px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04) !important;
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        flex-wrap: wrap !important;
        gap: 16px !important;
        color: #334155 !important;
    }
    .official-nipsco-badge {
        background-color: #004B87 !important;
        color: #FFFFFF !important;
        padding: 3px 10px !important;
        border-radius: 4px !important;
        font-size: 11px !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
        display: inline-block !important;
        line-height: 1.4 !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1) !important;
    }
    .official-nipsco-badge,
    .official-nipsco-badge * {
        color: #FFFFFF !important;
    }
    .nac-ami-status {
        color: #059669 !important;
        font-size: 12px !important;
        font-weight: 600 !important;
    }
    .nac-title {
        font-size: 22px !important;
        font-weight: 700 !important;
        color: #004B87 !important;
        margin: 4px 0 4px 0 !important;
    }
    .nac-sub {
        font-size: 13.5px !important;
        color: #475569 !important;
        margin-bottom: 10px !important;
    }
    .nac-sub strong {
        color: #0F172A !important;
        font-weight: 700 !important;
    }
    .nac-meters-row {
        display: flex !important;
        align-items: center !important;
        flex-wrap: wrap !important;
        gap: 10px !important;
    }
    .nac-meter-badge-gas {
        background: #E0F2FE !important;
        color: #0369A1 !important;
        padding: 4px 10px !important;
        border-radius: 5px !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        border: 1px solid #BAE6FD !important;
    }
    .nac-meter-badge-gas strong {
        color: #0369A1 !important;
    }
    .nac-meter-badge-elec {
        background: #FEF3C7 !important;
        color: #92400E !important;
        padding: 4px 10px !important;
        border-radius: 5px !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        border: 1px solid #FDE68A !important;
    }
    .nac-meter-badge-elec strong {
        color: #92400E !important;
    }
    .nac-cycle-pill {
        background: #F1F5F9 !important;
        color: #334155 !important;
        padding: 4px 10px !important;
        border-radius: 5px !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        border: 1px solid #CBD5E1 !important;
    }

    /* -------------------------------------------------------------
       WEATHER BOX & SIMULATION SELECTOR (EMBEDDED TEMPERATURE CARD)
       ------------------------------------------------------------- */
    .nac-weather-card-container {
        background: #F8FAFC !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 10px !important;
        padding: 12px 16px !important;
        box-shadow: 0 2px 8px rgba(0, 75, 135, 0.07) !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-between !important;
        text-align: right !important;
        min-width: 230px !important;
    }
    .nac-weather-card-container * {
        color: #475569 !important;
    }
    .nac-weather-label {
        font-size: 11px !important;
        font-weight: 700 !important;
        color: #004B87 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.6px !important;
        margin-bottom: 2px !important;
    }
    .nac-weather-temp {
        font-size: 26px !important;
        font-weight: 800 !important;
        color: #0F172A !important;
        line-height: 1.1 !important;
    }
    .nac-weather-desc {
        font-size: 12px !important;
        color: #64748B !important;
        margin-top: 3px !important;
    }
    /* Weather Simulation Popover Button inside Temperature Card */
    .nac-weather-card-container .stPopover {
        margin-top: 8px !important;
        width: 100% !important;
    }
    .nac-weather-card-container .stPopover > button {
        background-color: #EFF6FF !important;
        border: 1.5px solid #BFDBFE !important;
        border-radius: 6px !important;
        padding: 5px 8px !important;
        min-height: 28px !important;
        height: auto !important;
        width: 100% !important;
        box-shadow: 0 1px 3px rgba(0, 75, 135, 0.08) !important;
        transition: all 0.15s ease !important;
        text-align: center !important;
    }
    .nac-weather-card-container .stPopover > button,
    .nac-weather-card-container .stPopover > button *,
    .nac-weather-card-container .stPopover > button p {
        color: #1D4ED8 !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        background-color: transparent !important;
    }
    .nac-weather-card-container .stPopover > button:hover {
        background-color: #DBEAFE !important;
        border-color: #93C5FD !important;
        color: #1E40AF !important;
    }

    /* -------------------------------------------------------------
       PROGRAM CARDS & ASSISTANCE (TAB 4)
       ------------------------------------------------------------- */
    .program-card {
        background-color: #FFFFFF !important;
        border: 1.5px solid #E2E8F0 !important;
        border-radius: 10px !important;
        padding: 20px 22px !important;
        margin-bottom: 16px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04) !important;
        transition: all 0.2s ease-in-out !important;
    }
    .program-card * {
        color: #334155 !important;
    }
    .program-card h4 {
        color: #004B87 !important;
        font-size: 17px !important;
        font-weight: 700 !important;
        margin-top: 0 !important;
        margin-bottom: 6px !important;
    }
    .program-card strong, .program-card b {
        color: #0F172A !important;
        font-weight: 700 !important;
    }
    .program-card:hover {
        border-color: #0072CE !important;
        box-shadow: 0 4px 14px rgba(0, 114, 206, 0.1) !important;
    }
    .badge {
        display: inline-block !important;
        padding: 4px 10px !important;
        border-radius: 4px !important;
        font-size: 11.5px !important;
        font-weight: 700 !important;
        letter-spacing: 0.3px !important;
        margin-left: 8px !important;
    }

    /* -------------------------------------------------------------
       CONTROLS, INPUTS, TEXT BOXES & CHAT (HIGH VISIBILITY LOCK)
       ------------------------------------------------------------- */
    /* Universal Button Contrast: Enforce WHITE text on Navy buttons */
    .stButton > button {
        background-color: #004B87 !important;
        border-radius: 6px !important;
        border: none !important;
        padding: 8px 18px !important;
        transition: all 0.15s ease !important;
        box-shadow: 0 2px 6px rgba(0, 75, 135, 0.15) !important;
    }
    .stButton > button,
    .stButton > button *,
    .stButton > button p,
    .stButton > button span,
    .stButton > button div,
    .stButton > button [data-testid="stMarkdownContainer"] p {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover {
        background-color: #003366 !important;
        box-shadow: 0 4px 10px rgba(0, 75, 135, 0.25) !important;
    }
    .stButton > button:hover *,
    .stButton > button:hover p {
        color: #FFFFFF !important;
    }
    .stButton > button:disabled,
    button[disabled],
    .stButton > button:disabled *,
    button[disabled] * {
        background-color: #F1F5F9 !important;
        color: #64748B !important;
        border: 1px solid #CBD5E1 !important;
        cursor: not-allowed !important;
        opacity: 0.85 !important;
        box-shadow: none !important;
    }

    /* Copilot Suggestion Chips (Tab 3: Distinct Rounded Interactive Pills) */
    .copilot-chips-container div[data-testid="column"] .stButton > button {
        background-color: #F0F7FF !important;
        border: 1.5px solid #BFDBFE !important;
        border-radius: 20px !important;
        padding: 8px 12px !important;
        min-height: 48px !important;
        box-shadow: 0 1px 3px rgba(0, 75, 135, 0.08) !important;
        transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
    }
    .copilot-chips-container div[data-testid="column"] .stButton > button,
    .copilot-chips-container div[data-testid="column"] .stButton > button *,
    .copilot-chips-container div[data-testid="column"] .stButton > button p {
        color: #004B87 !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        background-color: transparent !important;
    }
    .copilot-chips-container div[data-testid="column"] .stButton > button:hover {
        background-color: #004B87 !important;
        border-color: #003366 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(0, 75, 135, 0.22) !important;
    }
    .copilot-chips-container div[data-testid="column"] .stButton > button:hover *,
    .copilot-chips-container div[data-testid="column"] .stButton > button:hover p {
        color: #FFFFFF !important;
    }

    /* Universal Inputs, Textareas & Text Boxes */
    input, textarea,
    .stTextInput input, 
    .stTextArea textarea, 
    .stNumberInput input {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 6px !important;
        font-size: 14px !important;
    }
    input:focus, textarea:focus {
        border-color: #0072CE !important;
        box-shadow: 0 0 0 2px rgba(0, 114, 206, 0.18) !important;
        color: #0F172A !important;
    }

    /* Chat Input in Conversational Copilot (Tab 3: Elevated Modern Pill Design) */
    [data-testid="stChatInput"] {
        background-color: #FFFFFF !important;
        border: 2px solid #0072CE !important;
        border-radius: 28px !important;
        box-shadow: 0 4px 18px rgba(0, 114, 206, 0.14), 0 1px 4px rgba(0, 0, 0, 0.05) !important;
        padding: 4px 12px !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: #004B87 !important;
        box-shadow: 0 6px 24px rgba(0, 75, 135, 0.22) !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: transparent !important;
        color: #0F172A !important;
        font-size: 14.5px !important;
        font-weight: 500 !important;
        padding: 8px 12px !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #64748B !important;
        font-size: 14px !important;
        font-weight: 400 !important;
    }
    [data-testid="stChatInput"] button {
        background-color: #004B87 !important;
        border-radius: 50% !important;
        width: 36px !important;
        height: 36px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        border: none !important;
        box-shadow: 0 2px 6px rgba(0, 75, 135, 0.25) !important;
        transition: all 0.15s ease !important;
    }
    [data-testid="stChatInput"] button:hover {
        background-color: #0072CE !important;
        transform: scale(1.05) !important;
    }
    [data-testid="stChatInput"] button svg {
        fill: #FFFFFF !important;
        color: #FFFFFF !important;
        width: 18px !important;
        height: 18px !important;
    }

    /* Inline Code Boxes & Preformatted Text (Tab 3 & Tab 4) */
    code,
    kbd,
    samp,
    .stMarkdown code,
    [data-testid="stMarkdownContainer"] code,
    [data-testid="stChatMessage"] code {
        background-color: #EFF6FF !important;
        color: #004B87 !important;
        border: 1px solid #BFDBFE !important;
        border-radius: 4px !important;
        padding: 2px 7px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
    }
    pre, .stCode, [data-testid="stCodeBlock"] {
        background-color: #F8FAFC !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 6px !important;
    }
    pre code {
        background-color: transparent !important;
        border: none !important;
        padding: 0 !important;
    }

    /* Program Code Tag in Assistance Cards */
    .program-code-tag {
        background-color: #EFF6FF !important;
        color: #004B87 !important;
        border: 1px solid #BFDBFE !important;
        border-radius: 4px !important;
        padding: 2px 8px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        display: inline-block !important;
    }

    /* Sidebar controls */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #D8DFE6 !important;
    }
    [data-testid="stSidebar"] * {
        color: #334155 !important;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4 {
        color: #002D54 !important;
    }
    [data-testid="stSidebar"] strong, [data-testid="stSidebar"] b, [data-testid="stSidebar"] label {
        color: #0F172A !important;
    }

    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #D8DFE6 !important;
    }
    [data-testid="stExpander"] * {
        color: #334155 !important;
    }
    [data-testid="stExpander"] summary * {
        color: #004B87 !important;
        font-weight: 600 !important;
    }

    [data-testid="stChatMessage"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 8px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03) !important;
    }
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] div,
    [data-testid="stChatMessage"] li {
        color: #1F2937 !important;
        font-size: 14px !important;
        line-height: 1.55 !important;
    }
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] b {
        color: #0F172A !important;
        font-weight: 700 !important;
    }

    /* -------------------------------------------------------------
       NIPSCO FOOTER (HIGH CONTRAST ON DARK NAVY)
       ------------------------------------------------------------- */
    .nipsco-portal-footer {
        background-color: #002D54 !important;
        color: #E2E8F0 !important;
        padding: 36px 26px 24px 26px !important;
        border-radius: 8px !important;
        margin-top: 40px !important;
        font-size: 13px !important;
        box-shadow: 0 4px 12px rgba(0, 45, 84, 0.15) !important;
    }
    .nipsco-portal-footer,
    .nipsco-portal-footer p,
    .nipsco-portal-footer div,
    .nipsco-portal-footer span {
        color: #CBD5E1 !important;
    }
    .nipsco-portal-footer h4,
    .npf-col h4 {
        color: #FFFFFF !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        margin-bottom: 14px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }
    .npf-grid {
        display: grid !important;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)) !important;
        gap: 24px !important;
        margin-bottom: 24px !important;
    }
    .npf-col ul {
        list-style: none !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    .npf-col li,
    .nipsco-portal-footer li {
        margin-bottom: 10px !important;
        color: #E2E8F0 !important;
        font-size: 13px !important;
        line-height: 1.5 !important;
    }
    .npf-emergency-gas {
        color: #FDE047 !important;
        font-weight: 700 !important;
    }
    .npf-emergency-elec {
        color: #93C5FD !important;
        font-weight: 700 !important;
    }
    .npf-emergency-dig {
        color: #FCA5A5 !important;
        font-weight: 700 !important;
    }
    .npf-emergency-tty {
        color: #E2E8F0 !important;
        font-weight: 700 !important;
    }
    .npf-phone-val {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    .npf-col a,
    .nipsco-portal-footer a {
        color: #93C5FD !important;
        text-decoration: none !important;
        transition: color 0.15s ease !important;
    }
    .npf-col a:hover,
    .nipsco-portal-footer a:hover {
        color: #FFFFFF !important;
        text-decoration: underline !important;
    }
    .npf-bottom,
    .nipsco-portal-footer .npf-bottom {
        border-top: 1px solid rgba(255,255,255,0.18) !important;
        padding-top: 18px !important;
        margin-top: 16px !important;
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        flex-wrap: wrap !important;
        font-size: 12px !important;
        gap: 10px !important;
    }
    .npf-bottom div,
    .nipsco-portal-footer .npf-bottom div {
        color: #CBD5E1 !important;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# -------------------------------------------------------------
# Initialize Session State
# -------------------------------------------------------------
if "active_enrollment" not in st.session_state:
    st.session_state.active_enrollment = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "custom_customers" not in st.session_state:
    st.session_state.custom_customers = []
if "active_customer_id" not in st.session_state:
    st.session_state.active_customer_id = "CUST-IN-001"
if "active_scenario_id" not in st.session_state:
    st.session_state.active_scenario_id = "polar_vortex"
if "show_synthesis_modal" not in st.session_state:
    st.session_state.show_synthesis_modal = False

# Read Keys.txt for convenience if present
default_key = ""
keys_file_path = os.path.join(os.path.dirname(__file__), "Keys.txt")
if os.path.exists(keys_file_path):
    try:
        with open(keys_file_path, "r") as f:
            lines = [line.strip() for line in f if line.strip()]
            if lines:
                default_key = lines[0]
    except Exception:
        pass

# -------------------------------------------------------------
# Customer Roster & Active Profile Resolution
# -------------------------------------------------------------
roster = get_customer_roster() + st.session_state.custom_customers
customer_map = {c["id"]: c for c in roster}

# Guard against missing active_customer_id
if st.session_state.active_customer_id not in customer_map:
    st.session_state.active_customer_id = roster[0]["id"]

customer = customer_map[st.session_state.active_customer_id]

# Validate active weather scenario
scenario_id = st.session_state.active_scenario_id
if scenario_id not in SCENARIOS:
    scenario_id = "polar_vortex"
    st.session_state.active_scenario_id = scenario_id
current_scenario = SCENARIOS[scenario_id]

# -------------------------------------------------------------
# Custom Customer Profile Synthesis Modal Dialog
# -------------------------------------------------------------
@st.dialog("⚡ Synthesize Custom Customer Profile", width="large")
def render_synthesis_modal():
    st.markdown("""
    <div style="margin-top:-8px; margin-bottom:14px; color:#475569; font-size:13.5px;">
        Synthesize an authenticated residential customer account with custom household, building thermal envelope, and income parameters for live mid-cycle AMI forecasting.
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("modal_custom_cust_form"):
        col1, col2 = st.columns(2)
        with col1:
            new_name = st.text_input("Account Holder Name:", value="Jordan Hayes")
            new_comp = st.selectbox(
                "Operating Utility Company:",
                ["NIPSCO", "COLUMBIA_GAS"],
                format_func=lambda x: "NIPSCO (Northern Indiana Dual-Fuel)" if x == "NIPSCO" else "Columbia Gas of Ohio (Natural Gas Only)"
            )
            new_city = "Gary, IN" if new_comp == "NIPSCO" else "Columbus, OH"
            new_fuel = "Dual Fuel (Gas & Electric)" if new_comp == "NIPSCO" else "Natural Gas Distribution"
            new_sqft = st.slider("Home Square Footage:", min_value=900, max_value=4500, value=2100, step=50, help="Conditioned floor area affecting thermal heating/cooling degree load.")
            new_insul = st.selectbox("Building Envelope & Insulation:", [
                "Poor / Vintage 1968 (Drafty, High Heat Loss)",
                "Average / Built 1994 (Moderate Heat Loss)",
                "Energy Star / Built 2018 (Tight Envelope)"
            ])
        with col2:
            new_heating = st.selectbox("Primary Heating System:", [
                "80% Standard Gas Furnace",
                "95% High-Efficiency Condensing Furnace",
                "Electric Heat Pump w/ Resistance Backup"
            ])
            new_hh = st.slider("Household Occupants (Family Size):", min_value=1, max_value=8, value=3)
            new_income = st.number_input("Annual Household Income ($):", min_value=10000, max_value=160000, value=28500, step=1000, help="Evaluated against Federal Poverty Level (FPL) and State Median Income (SMI).")
            new_past_due = st.number_input("Past-Due Balance / Arrears ($):", min_value=0.0, max_value=1200.0, value=65.0, step=10.0, help="Existing arrears balance affecting disconnect protection and payment plans.")

        btn1, btn2 = st.columns([1, 1])
        with btn1:
            submitted = st.form_submit_button("⚡ Generate & Load Customer Profile", use_container_width=True)
        with btn2:
            cancelled = st.form_submit_button("Cancel", use_container_width=True)

        if submitted:
            cust_obj = create_custom_customer(
                name=new_name,
                company=new_comp,
                city=new_city,
                fuel_type=new_fuel,
                home_sqft=new_sqft,
                insulation=new_insul,
                heating_type=new_heating,
                household_size=new_hh,
                annual_income=float(new_income),
                past_due=float(new_past_due)
            )
            st.session_state.custom_customers.append(cust_obj)
            st.session_state.active_customer_id = cust_obj["id"]
            st.session_state.header_account_selector = cust_obj["id"]
            st.session_state.show_synthesis_modal = False
            st.rerun()

        if cancelled:
            st.session_state.show_synthesis_modal = False
            st.rerun()

# -------------------------------------------------------------
# Corporate Metadata & Operating Entity Resolution
# -------------------------------------------------------------
is_nipsco = (customer["company"] == "NIPSCO")
comp_short = "NIPSCO" if is_nipsco else "Columbia Gas"
comp_meta = OPERATING_TERRITORIES[customer["company"]]
gas_hotline = "1-800-634-3524" if is_nipsco else "1-800-344-4077"

# -------------------------------------------------------------
# Multi-Page Navigation Configuration & State
# -------------------------------------------------------------
NAV_PAGES = [
    "📊 Overview",
    "💳 Account Health Guardian",
    "🛡️ AccountShield & ScamBuster",
    "🚚 SmartConnect Moving Concierge",
    "🔍 HomePulse Continuous Safety"
]

if "inpage_nav_selection" not in st.session_state or st.session_state.inpage_nav_selection not in NAV_PAGES:
    st.session_state.inpage_nav_selection = NAV_PAGES[0]

selected_nav = st.session_state.inpage_nav_selection

# Default Copilot Engine state
copilot_backend = "Built-in Smart Copilot (0ms latency, 100% Reliable)"
api_key_input = default_key if default_key else None

# Multi-Threshold & Budget Monitoring Session State
if "alert_mode" not in st.session_state:
    st.session_state.alert_mode = "hybrid"
if "shock_threshold_pct" not in st.session_state:
    st.session_state.shock_threshold_pct = 25.0
if "eval_cycle_day" not in st.session_state:
    st.session_state.eval_cycle_day = 16
if "custom_budget_cap" not in st.session_state:
    st.session_state.custom_budget_cap = 0.0

# -------------------------------------------------------------
# Data Ingestion & Forecasting Pipeline
# -------------------------------------------------------------
with st.spinner("Processing 3-month smart meter (AMI) telemetry & weather correlation..."):
    telemetry = generate_customer_ami_telemetry(customer, scenario_id=scenario_id)
    active_eval_day = int(st.session_state.get("ctrl_eval_day", st.session_state.get("eval_cycle_day", 16)))
    active_shock_thresh = float(st.session_state.get("ctrl_shock_thresh", st.session_state.get("shock_threshold_pct", 25.0)))
    active_budget_cap_raw = float(st.session_state.get("ctrl_budget_cap", st.session_state.get("custom_budget_cap", 0.0)))
    active_budget_cap = active_budget_cap_raw if active_budget_cap_raw > 0 else None
    active_alert_mode = str(st.session_state.get("ctrl_alert_mode", st.session_state.get("alert_mode", "hybrid")))
    
    forecast = calculate_mid_cycle_forecast(
        telemetry,
        eval_day=active_eval_day,
        shock_threshold_pct=active_shock_thresh,
        custom_budget_cap=active_budget_cap,
        alert_mode=active_alert_mode
    )
    eligible_programs = evaluate_assistance_eligibility(customer, forecast)

# Weather Status: Align with active simulation scenario or live feed
comp_meta = OPERATING_TERRITORIES[customer["company"]]
live_w = fetch_live_weather(comp_meta["lat"], comp_meta["lon"])

# Extract evaluation cycle day temperature from active telemetry series (Row 60 = Day 1)
active_eval_idx = min(len(telemetry["daily_df"]) - 1, 60 + active_eval_day - 1)
eval_day_record = telemetry["daily_df"].iloc[active_eval_idx]
sim_avg_temp = eval_day_record["avg_temp"]
sim_high_temp = eval_day_record.get("high_temp", round(sim_avg_temp + 6.0, 1))
sim_low_temp = eval_day_record.get("low_temp", round(sim_avg_temp - 6.0, 1))

if scenario_id == "live_realtime":
    weather_metric_label = f"Live Weather ({customer['city'].split(',')[0]})"
    weather_metric_value = f"{live_w['current_temp']} °F"
    weather_metric_delta = f"Live Feed • Wind: {live_w['wind_speed']} mph"
    weather_delta_color = "normal"
    scenario_badge_text = f"🌦️ Real-Time Sensors Active ({live_w['source']})"
    root_cause_icon = "🌦️"
    root_cause_text = f"Real-time meteorological conditions in {customer['city']} ({live_w['current_temp']}°F, Wind {live_w['wind_speed']} mph)"
elif scenario_id == "summer_heatwave":
    weather_metric_label = "Simulated Temp (Heatwave)"
    weather_metric_value = f"{sim_avg_temp:.1f} °F"
    weather_metric_delta = f"High: {sim_high_temp:.1f}°F • Heat Advisory Active"
    weather_delta_color = "inverse"
    scenario_badge_text = "☀️ Scenario Active: Summer Heatwave Surge (Extreme AC Load)"
    root_cause_icon = "☀️"
    root_cause_text = f"Sustained 95°F+ summer heatwave (peak high of {sim_high_temp:.1f}°F) in {customer['city']} driving air conditioning runtimes up"
elif scenario_id == "mild_baseline":
    weather_metric_label = "Simulated Temp (Mild Season)"
    weather_metric_value = f"{sim_avg_temp:.1f} °F"
    weather_metric_delta = f"Low: {sim_low_temp:.1f}°F • High: {sim_high_temp:.1f}°F (Stable)"
    weather_delta_color = "off"
    scenario_badge_text = "🍂 Scenario Active: Mild Seasonal Normal (Stable Baseline)"
    root_cause_icon = "🍂"
    root_cause_text = f"Temperate seasonal weather with minimal heating/cooling degree days in {customer['city']}"
else:  # polar_vortex
    weather_metric_label = "Simulated Temp (Arctic Freeze)"
    weather_metric_value = f"{sim_avg_temp:.1f} °F"
    weather_metric_delta = f"Low: {sim_low_temp:.1f}°F • High: {sim_high_temp:.1f}°F (Wind Chill: -5°F)"
    weather_delta_color = "inverse"
    scenario_badge_text = "❄️ Scenario Active: Arctic Polar Vortex Freeze (Sub-Zero Cold Snap)"
    root_cause_icon = "❄️"
    root_cause_text = f"Sustained sub-zero arctic freeze (overnight low of {sim_low_temp:.1f}°F) in {customer['city']} driving heating runtimes up"

# -------------------------------------------------------------
# NIPSCO Official Website & Customer Portal Header Structure
# -------------------------------------------------------------
is_nipsco = (customer["company"] == "NIPSCO")
comp_short = "NIPSCO" if is_nipsco else "Columbia Gas"
company_name = comp_meta["company_name"]
parent_tag = "A NiSource Company | Northern Indiana Territory" if is_nipsco else "A NiSource Company | Central & Northern Ohio Territory"
gas_hotline = "1-800-634-3524" if is_nipsco else "1-800-344-4077"
elec_hotline_html = '<span style="color:#64748B;">|</span> <span class="nipsco-hotline">⚡ Power Outage: <strong>1-800-264-7726</strong></span>' if is_nipsco else ''
outage_url = "https://www.nipsco.com/outages" if is_nipsco else "https://www.columbiagasohio.com/outages"
safety_url = "https://www.nipsco.com/safety" if is_nipsco else "https://www.columbiagasohio.com/safety"
logo_img_url = "https://nieus2prodazstg01.blob.core.windows.net/cdr-prod/images/librariesprovider3/design-elements/logos/nipsco-logo.png"

# Meter badges HTML with NIPSCO portal styling
if customer.get("has_dual_meters"):
    meter_badges_html = (
        f'<span class="nac-meter-badge-gas">🔥 Natural Gas Meter: <strong>{customer.get("gas_meter_id")}</strong> ({customer.get("gas_sa_id")})</span> '
        f'<span class="nac-meter-badge-elec">⚡ Electric Smart Meter: <strong>{customer.get("elec_meter_id")}</strong> ({customer.get("elec_sa_id")})</span>'
    )
    service_type_tag = "Residential Dual-Fuel (Gas Heating & Electric Service)"
else:
    meter_badges_html = (
        f'<span class="nac-meter-badge-gas">🔥 Natural Gas Meter: <strong>{customer.get("gas_meter_id")}</strong> ({customer.get("gas_sa_id")})</span>'
    )
    service_type_tag = "Residential Natural Gas Distribution"

# 1. Top Utility Ribbon (Strictly flush-left HTML string to prevent Markdown indented-code-block parsing)
topbar_html = f"""<div class="nipsco-topbar">
<div class="nipsco-topbar-left">
<span class="nipsco-parent-tag">{parent_tag}</span>
<span style="color:#64748B;">|</span>
<span>Residential Customer Portal</span>
</div>
<div class="nipsco-topbar-right">
<span class="nipsco-hotline">🚨 24/7 Gas Emergency: <strong>{gas_hotline}</strong></span>
{elec_hotline_html}
<span style="color:#64748B;">|</span>
<a href="{outage_url}" target="_blank" class="nipsco-top-link">Outage Map</a>
<span style="color:#64748B;">|</span>
<a href="{safety_url}" target="_blank" class="nipsco-top-link">Safety & 811</a>
<span style="color:#64748B;">|</span>
<span class="nipsco-top-link">Español</span>
</div>
</div>"""
st.markdown(topbar_html, unsafe_allow_html=True)

# 2. Main Navigation Bar with Integrated Account Switcher (Header Section)
if is_nipsco:
    logo_brand_html = f'<img src="{logo_img_url}" alt="NIPSCO Logo" style="height:40px; display:block;">'
else:
    logo_brand_html = (
        '<div style="display:flex; align-items:center; gap:10px;">'
        '<svg width="34" height="34" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="20" cy="20" r="18" fill="#005A9C"/>'
        '<path d="M20 7 C21.5 13 27 18 27 24 C27 27.9 23.9 31 20 31 C16.1 31 13 27.9 13 24 C13 18 18.5 13 20 7 Z" fill="#FFFFFF"/>'
        '<path d="M20 15 C21 19 24 21.5 24 24.5 C24 26.7 22.2 28.5 20 28.5 C17.8 28.5 16 26.7 16 24.5 C16 21.5 19 19 20 15 Z" fill="#00A3E0"/>'
        '</svg>'
        '<div>'
        '<div style="font-size:19px; font-weight:800; color:#004B87; line-height:1.1; letter-spacing:-0.4px;">Columbia Gas<span style="font-size:12px; font-weight:600; color:#0072CE; margin-left:5px;">of Ohio</span></div>'
        '<div style="font-size:10px; font-weight:600; color:#64748B; text-transform:uppercase; letter-spacing:0.8px;">A NiSource Company</div>'
        '</div>'
        '</div>'
    )

SYNTHESIS_ACTION_KEY = "__SYNTHESIZE_CUSTOM_PROFILE__"
account_options = [c["id"] for c in roster] + [SYNTHESIS_ACTION_KEY]

def format_account_label(cid):
    if cid == SYNTHESIS_ACTION_KEY:
        return "➕ Synthesize Custom Profile..."
    c = customer_map[cid]
    return f"🟢 {c['name']} | #{c['id']}"

def on_account_change():
    selected = st.session_state.header_account_selector
    if selected == SYNTHESIS_ACTION_KEY:
        st.session_state.show_synthesis_modal = True
        st.session_state.header_account_selector = st.session_state.active_customer_id
    else:
        st.session_state.active_customer_id = selected
        st.session_state.show_synthesis_modal = False

if st.session_state.get("header_account_selector") == SYNTHESIS_ACTION_KEY:
    st.session_state.header_account_selector = st.session_state.active_customer_id

nav_c1, nav_c2 = st.columns([2.9, 1.35], vertical_alignment="center")
with nav_c1:
    st.markdown(f"""
    <div class="nipsco-navbar-left">
        <div class="nipsco-logo-container">
            {logo_brand_html}
        </div>
        <div class="nipsco-nav-menu">
            <span class="nipsco-nav-link nipsco-nav-link-active">My Account</span>
            <span class="nipsco-nav-link">Bills & Payments</span>
            <span class="nipsco-nav-link">Outage Center</span>
            <span class="nipsco-nav-link">Safety & 811</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
with nav_c2:
    st.markdown('<div class="nipsco-popup-dropdown">', unsafe_allow_html=True)
    st.selectbox(
        "Account Profile Switcher",
        options=account_options,
        format_func=format_account_label,
        index=account_options.index(st.session_state.active_customer_id),
        key="header_account_selector",
        on_change=on_account_change,
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)

# Trigger synthesis modal if requested from dropdown list
if st.session_state.get("show_synthesis_modal", False):
    st.session_state.show_synthesis_modal = False
    render_synthesis_modal()

# 3. Clean Full-Width Breadcrumbs Bar
site_domain = "nipsco.com" if is_nipsco else "columbiagasohio.com"
nav_display_title = selected_nav.split(" ", 1)[-1] if " " in selected_nav else selected_nav
st.markdown(f"""
<div class="nipsco-breadcrumbs-container">
    <a href="#">{site_domain}</a> &nbsp;›&nbsp;
    <a href="#">My Account</a> &nbsp;›&nbsp;
    <a href="#">Energy Services Suite</a> &nbsp;›&nbsp;
    <span style="color:#004B87; font-weight:600;">{nav_display_title}</span>
</div>
""", unsafe_allow_html=True)

# Scenario formatting helpers
scenario_keys = list(SCENARIOS.keys())

def format_weather_label(scen_key):
    scen = SCENARIOS[scen_key]
    if scen_key == "polar_vortex":
        return f"❄️ {scen['name']}"
    elif scen_key == "summer_heatwave":
        return f"☀️ {scen['name']}"
    elif scen_key == "mild_baseline":
        return f"🍂 {scen['name']}"
    else:
        return f"🌦️ {scen['name']}"
# =============================================================
# MODULAR SECTION RENDERERS
# =============================================================

def render_overview_subtab_a(customer, forecast, root_cause_icon, root_cause_text):
    """Sub-tab a: Customer Overview and Shock Alert (Concept 3 Mid-Cycle Shock Detection)"""
    st.markdown("### ⚡ Dynamic Multi-Threshold Monitoring & Proactive Bill Shock Detection")
    st.caption("AMI smart meters analyze telemetry continuously throughout the billing cycle to detect surge velocity and personal budget breaches.")

    # 1. Interactive Control Panel for Live Parameter Tuning
    with st.container(border=True):
        st.markdown(
            '<div style="font-size:13.5px; font-weight:700; color:#004B87; display:flex; align-items:center; gap:8px; margin-bottom:8px;">'
            '<span>⚙️ <b>Live Monitoring Architecture & Personal Budget Simulation Controls</b></span>'
            '</div>',
            unsafe_allow_html=True
        )
        c_mode, c_thresh, c_budget, c_day = st.columns([1.3, 1.0, 1.0, 1.1])
        
        mode_options = {
            "hybrid": "Hybrid Staged (Recommended)",
            "dynamic_threshold": "Dynamic Velocity Trigger",
            "mid_cycle": "Statutory Mid-Cycle (Day 16)",
            "custom_budget": "Personal Budget Cap Only"
        }
        
        with c_mode:
            current_mode = st.session_state.get("ctrl_alert_mode", st.session_state.get("alert_mode", "hybrid"))
            mode_keys = list(mode_options.keys())
            mode_idx = mode_keys.index(current_mode) if current_mode in mode_keys else 0
            st.selectbox(
                "Detection Architecture:",
                options=mode_keys,
                format_func=lambda k: mode_options[k],
                index=mode_idx,
                key="ctrl_alert_mode",
                help="Choose between staged dynamic thresholds, velocity crossing, static mid-cycle, or personal budget cap."
            )
            
        with c_thresh:
            current_thresh = float(st.session_state.get("ctrl_shock_thresh", st.session_state.get("shock_threshold_pct", 25.0)))
            st.slider(
                "Shock Threshold (%):",
                min_value=10.0,
                max_value=50.0,
                value=current_thresh,
                step=5.0,
                key="ctrl_shock_thresh",
                help="Percentage surge above baseline required to trigger an automated warning."
            )
            
        with c_budget:
            current_bcap = float(st.session_state.get("ctrl_budget_cap", st.session_state.get("custom_budget_cap", 0.0)))
            st.number_input(
                "Monthly Budget Cap ($):",
                min_value=0.0,
                max_value=800.0,
                value=current_bcap,
                step=10.0,
                key="ctrl_budget_cap",
                help="Set a custom monthly spending cap (e.g., $220.00). Set to 0 to disable."
            )
            
        with c_day:
            current_eday = int(st.session_state.get("ctrl_eval_day", st.session_state.get("eval_cycle_day", 16)))
            st.slider(
                "Simulate Cycle Day:",
                min_value=5,
                max_value=28,
                value=current_eday,
                step=1,
                key="ctrl_eval_day",
                help="Evaluate AMI telemetry at different points in the 30-day billing cycle."
            )

    # 2. Prominent Shock Alert Banner
    headline_text = forecast.get("alert_headline", f"⚠️ {forecast['severity'].upper()}: High Bill Warning Detected")
    trigger_text = forecast.get("alert_trigger_reason", "")
    budget_pill = ""
    if forecast.get("budget_is_alert"):
        budget_pill = (
            f'<span style="background-color:#FEE2E2; color:#B91C1C; padding:3px 8px; border-radius:4px; '
            f'font-size:12px; font-weight:700; border:1px solid #FECACA; margin-left:8px;">'
            f'🎯 Budget Cap Exceeded (+${forecast["budget_breach_amount"]:.2f})</span>'
        )
    elif forecast.get("custom_budget_cap") and forecast.get("custom_budget_cap") > 0:
        budget_pill = (
            f'<span style="background-color:#DCFCE7; color:#15803D; padding:3px 8px; border-radius:4px; '
            f'font-size:12px; font-weight:700; border:1px solid #BBF7D0; margin-left:8px;">'
            f'🎯 Tracking Within ${forecast["custom_budget_cap"]:.2f} Budget Cap</span>'
        )

    if forecast["is_alert"]:
        banner_class = "alert-banner-severe" if forecast["severity"] == "Severe Shock" else "alert-banner-moderate"
        
        # Dual-meter specific explanation in banner
        if customer.get("has_dual_meters"):
            if forecast["primary_shock_meter"] == "gas":
                dual_meter_note = (
                    f"Notice: <b>{forecast['gas_shock_pct']}% of variance is concentrated on your Natural Gas Heating Meter "
                    f"(<code>{customer.get('gas_meter_id')}</code>)</b>, while your Electric Smart Meter (<code>{customer.get('elec_meter_id')}</code>) "
                    f"remained stable (+{forecast['elec_shock_pct']}%)."
                )
            else:
                dual_meter_note = (
                    f"Notice: <b>{forecast['elec_shock_pct']}% of variance is concentrated on your Electric Meter "
                    f"(<code>{customer.get('elec_meter_id')}</code>)</b> due to cooling load, while your Gas Meter remained stable."
                )
        else:
            dual_meter_note = f"Single Meter Account: Natural Gas Smart Meter (<code>{customer.get('gas_meter_id')}</code>)."
            
        alert_html = f"""<div class="{banner_class}">
<h3 style="margin-top:0; color:#991B1B !important; display:flex; align-items:center; flex-wrap:wrap; gap:6px;"><span>{headline_text}</span>{budget_pill}</h3>
<p style="font-size:15px; margin-bottom:8px; color:#1F2937 !important;">Customer <b style="color:#0F172A !important;">{customer['name']}</b> is projected to receive a bill of <b style="color:#0F172A !important;">${forecast['projected_bill']:.2f}</b> (Normal: <b style="color:#0F172A !important;">${forecast['baseline_bill']:.2f}</b>) — an unexpected increase of <b style="color:#DC2626 !important;">+${forecast['shock_dollars']:.2f} (+{forecast['shock_pct']}%)</b>.</p>
<p style="margin-bottom:6px; font-size:13.5px; color:#374151 !important;">{root_cause_icon} <b style="color:#0F172A !important;">Trigger Detail:</b> {trigger_text} Weather attribution accounts for <b style="color:#0F172A !important;">{forecast['weather_attribution_pct']}%</b> (${forecast['weather_dollar_share']:.2f}) of this surge.</p>
<p style="margin-bottom:0; font-size:13px; color:#4B5563 !important;">ℹ️ {dual_meter_note}</p>
</div>"""
        st.markdown(alert_html, unsafe_allow_html=True)
    else:
        normal_html = f"""<div class="alert-banner-normal">
<h3 style="margin-top:0; color:#065F46 !important; display:flex; align-items:center; flex-wrap:wrap; gap:6px;"><span>{headline_text}</span>{budget_pill}</h3>
<p style="margin-bottom:4px; color:#1F2937 !important;">Customer <b style="color:#0F172A !important;">{customer['name']}</b> is tracking within normal seasonal variation. Projected bill is <b style="color:#0F172A !important;">${forecast['projected_bill']:.2f}</b> (Baseline: ${forecast['baseline_bill']:.2f}, {forecast['shock_pct']:+0.1f}%).</p>
<p style="margin-bottom:0; font-size:13px; color:#047857 !important;">ℹ️ {trigger_text}</p>
</div>"""
        st.markdown(normal_html, unsafe_allow_html=True)
        
    # KPI Metric Cards (Independent Meter Cards for Dual-Fuel NIPSCO)
    if customer.get("has_dual_meters"):
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric(
                label=f"🔥 Gas Contract ({customer.get('gas_meter_id')})",
                value=f"${forecast['gas_projected_bill']:.2f}",
                delta=f"{forecast['gas_shock_pct']:+0.1f}% (${forecast['gas_shock_dollars']:+0.2f})",
                delta_color="inverse" if forecast["gas_shock_pct"] > 10 else "normal",
                help="Gas heating charges based on thermal degree-day demand."
            )
        with m2:
            st.metric(
                label=f"⚡ Electric Contract ({customer.get('elec_meter_id')})",
                value=f"${forecast['elec_projected_bill']:.2f}",
                delta=f"{forecast['elec_shock_pct']:+0.1f}% (${forecast['elec_shock_dollars']:+0.2f})",
                delta_color="inverse" if forecast["elec_shock_pct"] > 10 else "normal",
                help="Electric power and transmission charges."
            )
        with m3:
            st.metric(
                label="📑 Consolidated Monthly Bill",
                value=f"${forecast['projected_bill']:.2f}",
                delta=f"{forecast['shock_pct']:+0.1f}% Total",
                delta_color="inverse" if forecast["shock_pct"] > 10 else "normal",
                help="Combined monthly bill across both gas and electric contracts."
            )
        with m4:
            st.metric(
                label="Cycle Status",
                value=f"Day {forecast['cycle_day_current']} of {forecast['cycle_total_days']}",
                delta=f"{forecast['days_remaining']} Days to Mitigate",
                delta_color="off"
            )
    else:
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric(
                label="Baseline Gas Bill",
                value=f"${forecast['gas_baseline_bill']:.2f}",
                help="Average cost of the past two consecutive billing cycles."
            )
        with m2:
            st.metric(
                label=f"Projected Gas Bill ({customer.get('gas_meter_id')})",
                value=f"${forecast['gas_projected_bill']:.2f}",
                delta=f"{forecast['gas_shock_pct']:+0.1f}% (${forecast['gas_shock_dollars']:+0.2f})",
                delta_color="inverse" if forecast["gas_shock_pct"] > 10 else "normal"
            )
        with m3:
            st.metric(
                label="Weather-Driven Increase",
                value=f"${forecast['weather_dollar_share']:.2f}",
                delta=f"{forecast['weather_attribution_pct']}% of Spike",
                delta_color="off"
            )
        with m4:
            st.metric(
                label="Cycle Status",
                value=f"Day {forecast['cycle_day_current']} of {forecast['cycle_total_days']}",
                delta=f"{forecast['days_remaining']} Days to Mitigate",
                delta_color="off"
            )

    # 3. Dynamic 30-Day Cumulative Trajectory Burn Rate Chart
    st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
    st.plotly_chart(
        create_dynamic_burn_rate_chart(forecast, custom_budget_cap=forecast.get("custom_budget_cap")),
        use_container_width=True
    )

    st.markdown("---")
    
    # Multichannel Proactive Alert Simulator
    st.markdown("#### 📲 **Simulated Multichannel Customer Communications**")
    st.write(f"NiSource BillSense triggers compassionate, plain-English notifications ({forecast['days_remaining']} days before statement issuance):")
    
    msg_tab1, msg_tab2, msg_tab3 = st.tabs(["💬 SMS Text Message", "✉️ Proactive Email Alert", "📱 Mobile Push Notification"])
    
    with msg_tab1:
        st.info(f"**SMS Sent to (219) 555-0142:**\n\n`{forecast['notifications']['sms']}`")
    with msg_tab2:
        st.markdown(f"**Subject:** `{forecast['notifications']['email_subject']}`")
        st.text_area("Email Content Preview:", value=forecast['notifications']['email_body'], height=220)
    with msg_tab3:
        st.success(f"**Mobile Lockscreen Banner:**\n\n`{forecast['notifications']['push']}`")

    # Customer Profile Metadata
    with st.expander("📋 View Customer & Account Details"):
        pcol1, pcol2, pcol3 = st.columns(3)
        with pcol1:
            st.write(f"**Customer Name:** {customer['name']}")
            st.write(f"**Service Address:** {customer['city']} {customer['zip']}")
            st.write(f"**Utility:** {customer['company']}")
            if customer.get("has_dual_meters"):
                st.write(f"**Gas Contract:** `{customer.get('gas_sa_id')}`")
                st.write(f"**Electric Contract:** `{customer.get('elec_sa_id')}`")
            else:
                st.write(f"**Gas Contract:** `{customer.get('gas_sa_id')}`")
        with pcol2:
            st.write(f"**Home Size:** {customer['home_sqft']:,} sq ft")
            st.write(f"**Insulation Rating:** {customer['insulation']}")
            st.write(f"**Heating Type:** {customer['heating_type']}")
        with pcol3:
            st.write(f"**Household Size:** {customer['household_size']} occupants")
            st.write(f"**Annual Income:** ${customer['annual_income']:,} ({customer['fpl_pct']}% FPL)")
            st.write(f"**Arrears / Past Due:** ${customer['past_due']:.2f}")


def render_overview_subtab_b(customer, forecast, telemetry):
    """Sub-tab b: Visual Bill Decomp (Charts, Waterfalls, Peer Benchmarking)"""
    st.markdown("### 📊 Interactive Visual Bill Decomposition")
    
    # Meter View Switcher for Dual-Fuel NIPSCO
    if customer.get("has_dual_meters"):
        st.caption("NIPSCO dual-fuel customers have separate physical meters for Natural Gas and Electricity. Select a meter stream to inspect:")
        meter_stream_selection = st.radio(
            "Select Telemetry Stream:",
            options=[
                f"🔥 Natural Gas Meter ({customer.get('gas_meter_id')} - Therms)",
                f"⚡ Electric Smart Meter ({customer.get('elec_meter_id')} - kWh)",
                "📑 Consolidated Energy Cost ($)"
            ],
            index=0,
            horizontal=True
        )
        if "Gas" in meter_stream_selection:
            mode_code = "gas"
        elif "Electric" in meter_stream_selection:
            mode_code = "electric"
        else:
            mode_code = "combined"
    else:
        st.caption(f"Columbia Gas is a gas-only distribution utility. Telemetry represents Natural Gas Meter `{customer.get('gas_meter_id')}` in CCF.")
        mode_code = "gas"
        
    # Dual-Axis Plotly Chart
    fig_dual = create_consumption_temperature_chart(telemetry, forecast, view_mode=mode_code)
    st.plotly_chart(fig_dual, use_container_width=True)
    
    vcol1, vcol2 = st.columns([1, 1])
    with vcol1:
        fig_waterfall = create_bill_decomposition_waterfall(forecast, view_mode=mode_code)
        st.plotly_chart(fig_waterfall, use_container_width=True)
    with vcol2:
        fig_peers = create_peer_comparison_chart(customer, forecast, view_mode=mode_code)
        st.plotly_chart(fig_peers, use_container_width=True)

    # Hourly Telemetry Viewer
    with st.expander("🔍 Deep Dive: Inspect Raw Hourly Smart Meter (AMI) Telemetry (2,160 records)"):
        st.dataframe(
            telemetry["hourly_df"].tail(48),
            use_container_width=True
        )


def render_overview_subtab_c(customer, forecast, eligible_programs, copilot_backend, api_key_input):
    """Sub-tab c: Conversational Bill Copilot (GenAI Q&A with Quick Chips)"""
    st.markdown("### 💬 Conversational GenAI Bill Explainer & Copilot")
    st.write("Ask natural questions about your billing forecast, meter integrity, or energy conservation.")
    
    # Clickable Suggestion Chips (Styled as high-contrast rounded interactive pills)
    st.markdown("**Click a common customer inquiry to ask instantly:**")
    st.markdown('<div class="copilot-chips-container">', unsafe_allow_html=True)
    chip_cols = st.columns(len(SUGGESTED_PROMPTS))
    for i, p_text in enumerate(SUGGESTED_PROMPTS):
        with chip_cols[i]:
            if st.button(p_text, key=f"chip_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": p_text})
                
                # Generate AI response
                backend_code = "ollama" if "Ollama" in copilot_backend else ("openai" if "OpenAI" in copilot_backend else "smart_builtin")
                reply = query_copilot(
                    p_text,
                    customer,
                    forecast,
                    eligible_programs,
                    backend=backend_code,
                    api_key=api_key_input
                )
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    
    # Display Chat History
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").markdown(msg["content"])
            
    # Natural Chat Input Box
    user_query = st.chat_input("Type your question here (e.g. 'Why is my bill higher than my neighbor's?')...")
    if user_query:
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        backend_code = "ollama" if "Ollama" in copilot_backend else ("openai" if "OpenAI" in copilot_backend else "smart_builtin")
        reply = query_copilot(
            user_query,
            customer,
            forecast,
            eligible_programs,
            backend=backend_code,
            api_key=api_key_input
        )
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()


def render_overview_subtab_d(customer, forecast, eligible_programs):
    """Sub-tab d: Assistance and Budget Enrollment (Statutory Programs & Levelized Budgeting)"""
    st.markdown("### 🤝 1-Click Official Energy Assistance & Budgeting")
    st.write("Official statutory programs for NIPSCO (Indiana) and Columbia Gas (Ohio) evaluated in real-time.")
    
    # Active Enrollment Banner if already enrolled
    if st.session_state.active_enrollment:
        enr = st.session_state.active_enrollment
        st.success(f"""
        ### 🎉 Enrollment Verified & Active!
        - **Program:** {enr['program_name']}
        - **Confirmation #:** <span class='program-code-tag'>{enr['confirmation_number']}</span>
        - **New Amount Due:** **${enr['new_due_amount']:.2f}** (Immediate Relief: **${enr['immediate_savings']:.2f}**)
        - **Status:** <span class='program-code-tag'>{enr['protection_status']}</span>
        - **Next Bill Date:** {enr['next_billing_date']}
        """)
        if st.button("Reset / Explore Other Plans"):
            st.session_state.active_enrollment = None
            st.rerun()
            
    st.markdown("#### **Pre-Screened Official Programs for this Household:**")
    
    for prog in eligible_programs:
        with st.container(border=True):
            col_info, col_action = st.columns([3, 1])
            with col_info:
                st.markdown(f"<h4 style='color:#004B87; font-weight:700; margin-top:0;'>{prog['name']} <span class='badge' style='background-color:{prog['badge_color']}; color:white;'>{prog['badge']}</span></h4>", unsafe_allow_html=True)
                st.markdown(f"**Headline:** <span class='program-code-tag'>{prog['headline']}</span>", unsafe_allow_html=True)
                st.markdown(f"<div style='color:#334155; margin:6px 0;'>{prog['description']}</div>", unsafe_allow_html=True)
                if "target_service" in prog:
                    st.markdown(f"📌 **Target Service:** <span class='program-code-tag'>{prog['target_service']}</span>", unsafe_allow_html=True)
                st.caption(f"**Statutory Rule:** {prog['statutory_rule']}")
            with col_action:
                st.markdown(f"<strong style='color:#475569;'>Relief / Savings:</strong>", unsafe_allow_html=True)
                st.markdown(f"<h3 style='color:#10B981; font-size:24px; font-weight:800; margin:2px 0 6px 0;'>${prog['relief_amount']:.2f}</h3>", unsafe_allow_html=True)
                if prog["monthly_commitment"] > 0:
                    st.caption(f"Commitment: ${prog['monthly_commitment']:.2f}/mo")
                    
                if prog["is_eligible"]:
                    if st.button(prog["action_label"], key=f"btn_{prog['id']}", use_container_width=True):
                        st.session_state.active_enrollment = simulate_enrollment(customer, forecast, prog["id"])
                        st.balloons()
                        st.rerun()
                else:
                    st.button("Income Guidelines Exceeded", disabled=True, key=f"btn_dis_{prog['id']}", use_container_width=True)

    # Annual Budget Comparison Chart
    st.markdown("#### 📅 12-Month Cashflow Smoothing: Levelized Budget Plan")
    fig_annual = create_annual_budget_comparison_chart(forecast)
    st.plotly_chart(fig_annual, use_container_width=True)


def render_executive_operations_section(customer, forecast):
    """Executive Operations Hub (Preserved in codebase, hidden from navigation per requirement)"""
    st.markdown("### 🏢 NiSource Executive Operations & CSR Dispatch Hub")
    st.caption("Territory-wide macro analytics demonstrating call center deflection, proactive intervention reach, and ROI.")
    
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric(
            label="Total Active AMI Meters Monitored",
            value="1,420,000",
            delta="NIPSCO + Columbia Gas"
        )
    with kpi2:
        st.metric(
            label="Mid-Cycle Shock Alerts Triggered",
            value="38,450",
            delta="+28% during Freeze",
            delta_color="inverse"
        )
    with kpi3:
        st.metric(
            label="Estimated Inbound Call Deflection",
            value="32.4%",
            delta="12,450 Calls Deflected",
            delta_color="normal"
        )
    with kpi4:
        st.metric(
            label="Season Net Operational Savings",
            value="$435,750",
            delta="$35 / CSR call avoided",
            delta_color="normal"
        )

    st.markdown("---")
    
    op_col1, op_col2 = st.columns([1, 1])
    with op_col1:
        st.markdown("#### 🗺️ **Territory Variance Distribution**")
        df_territory = pd.DataFrame([
            {"Territory": "NIPSCO - Northern Indiana", "Meters Monitored": 850000, "High Shock Flagged": 22400, "Deflection %": "34.1%", "EAP Grants Processed": "$2.8M"},
            {"Territory": "Columbia Gas - Central Ohio", "Meters Monitored": 570000, "High Shock Flagged": 16050, "Deflection %": "30.5%", "PIPP Plus Enrollments": "4,120"}
        ])
        st.dataframe(df_territory, hide_index=True, use_container_width=True)
        
    with op_col2:
        st.markdown("#### 💡 **Business Impact & ROI Summary**")
        st.markdown("""
        - **J.D. Power Customer Satisfaction:** Eliminates high-bill surprise and post-billing complaint cycle.
        - **Operating Efficiency:** Deflects 25–35% of peak-season customer service inquiries via proactive multichannel outreach.
        - **Arrearage Mitigation:** Pre-screens and connects vulnerable customers to LIHEAP/PIPP Plus before disconnect work orders are generated.
        """)


# =============================================================
# IN-PAGE TWO-COLUMN DASHBOARD LAYOUT (Untitled UI Sidebar + Content)
# =============================================================

# Compute customer initials for avatar badge
name_parts = customer["name"].split()
initials = "".join([p[0] for p in name_parts[:2]]).upper() if name_parts else "CU"

layout_nav_col, layout_content_col = st.columns([1.28, 3.72], gap="large")

with layout_nav_col:
    with st.container(key="nav_sidebar_container", border=True):
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:12px; padding-bottom:12px; border-bottom:1px solid #E2E8F0; margin-bottom:12px;">
            <div style="width:38px; height:38px; border-radius:50%; background:linear-gradient(135deg, #004B87 0%, #0072CE 100%); color:#FFFFFF; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:14px; letter-spacing:0.5px; flex-shrink:0;">
                {initials}
            </div>
            <div style="overflow:hidden; line-height:1.25;">
                <div style="font-weight:700; font-size:13.5px; color:#0F172A; white-space:nowrap; text-overflow:ellipsis; overflow:hidden;">{customer['name']}</div>
                <div style="font-size:11.5px; color:#64748B;">Acc #{customer['id']} &bull; <span style="color:#16A34A; font-weight:600;">● Active</span></div>
            </div>
        </div>
        <div style="font-size:11px; font-weight:700; color:#64748B; letter-spacing:0.8px; margin:2px 0 8px 4px; text-transform:uppercase;">
            PORTAL SERVICES
        </div>
        """, unsafe_allow_html=True)

        nav_choice = st.radio(
            "Navigation",
            options=NAV_PAGES,
            index=NAV_PAGES.index(st.session_state.inpage_nav_selection) if st.session_state.inpage_nav_selection in NAV_PAGES else 0,
            key="inpage_nav_selection",
            label_visibility="collapsed"
        )
        selected_nav = nav_choice

        st.markdown('<div style="margin-top:12px; padding-top:10px; border-top:1px solid #E2E8F0;"></div>', unsafe_allow_html=True)

        with st.expander("⚙️ Copilot AI Engine & Controls", expanded=False):
            copilot_backend = st.selectbox(
                "Reasoning Engine:",
                [
                    "Built-in Smart Copilot (0ms latency, 100% Reliable)",
                    "Local Ollama (llama-3.2-3b on port 11434)",
                    "OpenAI / Custom API Proxy"
                ],
                index=0,
                key="sidebar_copilot_backend"
            )
            api_key_input = None
            if "OpenAI" in copilot_backend:
                api_key_input = st.text_input(
                    "API Key:",
                    value=default_key if default_key else "",
                    type="password",
                    key="sidebar_api_key_input"
                )
                custom_base_url = st.text_input("Custom Base URL:", value="", key="sidebar_base_url")

        st.markdown(f"""
        <div style="background-color:#FEF2F2; border:1px solid #FECACA; border-radius:8px; padding:12px 14px; margin-top:14px; margin-bottom:8px;">
            <div style="font-size:11.5px; font-weight:700; color:#991B1B; display:flex; align-items:center; gap:6px;">
                🚨 24/7 Gas Emergency
            </div>
            <div style="font-size:13.5px; font-weight:800; color:#B91C1C; margin:3px 0;">{gas_hotline}</div>
            <div style="font-size:11px; color:#7F1D1D; line-height:1.4;">Call immediately for gas odors or line damage. Always call 811 before digging.</div>
        </div>
        <div style="height:14px;"></div>
        """, unsafe_allow_html=True)

with layout_content_col:
    # Multi-Page Router (Segregated Suites 1-5)
    if "Overview" in selected_nav:
        # 4. Authenticated Customer Account Overview Banner & Temperature Card (Side-by-Side - Overview Specific)
        ac_c1, ac_c2 = st.columns([2.65, 1.35], vertical_alignment="center")
        with ac_c1:
            st.markdown(f"""
            <div class="nipsco-account-card" style="height:100%; margin-bottom:0;">
                <div style="flex: 1;">
                    <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                        <span class="official-nipsco-badge">OFFICIAL {comp_short.upper()} PORTAL</span>
                        <span class="nac-ami-status">● Smart Meter AMI Connected (Hourly Automated Telemetry)</span>
                    </div>
                    <h2 class="nac-title">{comp_short} BillSense™ Proactive Energy Copilot</h2>
                    <div class="nac-sub">
                        Account Holder: <strong>{customer['name']}</strong> &nbsp;|&nbsp;
                        Service Address: <strong>{customer['city']} {customer['zip']}</strong> &nbsp;|&nbsp;
                        Rate Schedule: <strong>{service_type_tag}</strong>
                    </div>
                    <div class="nac-meters-row">
                        {meter_badges_html}
                        <span class="nac-cycle-pill">📅 Cycle 12: Day {forecast['cycle_day_current']} of {forecast['cycle_total_days']} (Mid-Cycle Assessment Window)</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with ac_c2:
            st.markdown(f"""
            <div class="nac-weather-card-container">
                <div>
                    <div class="nac-weather-label">{weather_metric_label}</div>
                    <div class="nac-weather-temp">{weather_metric_value}</div>
                    <div class="nac-weather-desc">{weather_metric_delta}</div>
                </div>
            """, unsafe_allow_html=True)
            
            # Weather Simulation Selector embedded directly into the temperature card (Clickable Popover Pill)
            with st.popover(f"{scenario_badge_text} ▾", use_container_width=True):
                st.markdown("##### 🌦️ Simulate Climate & Weather Scenario")
                st.caption("Select a climate scenario to test AMI consumption surges and statutory relief:")
                for sk in scenario_keys:
                    sc = SCENARIOS[sk]
                    is_active = (sk == scenario_id)
                    active_tag = " ✓ (Active)" if is_active else ""
                    if st.button(f"{format_weather_label(sk)}{active_tag}", key=f"weath_btn_{sk}", use_container_width=True, disabled=is_active):
                        st.session_state.active_scenario_id = sk
                        st.rerun()
                        
            st.markdown('</div>', unsafe_allow_html=True)

        # Subtle separator between header banner and tab content
        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

        ov_tab1, ov_tab2, ov_tab3, ov_tab4 = st.tabs([
            "📊 Customer Overview & Shock Alert",
            "📈 Visual Bill Decomposition",
            "💬 Conversational Bill Copilot",
            "🤝 Assistance & Budget Enrollment"
        ])
        
        with ov_tab1:
            render_overview_subtab_a(customer, forecast, root_cause_icon, root_cause_text)
            
        with ov_tab2:
            render_overview_subtab_b(customer, forecast, telemetry)
            
        with ov_tab3:
            render_overview_subtab_c(customer, forecast, eligible_programs, copilot_backend, api_key_input)
            
        with ov_tab4:
            render_overview_subtab_d(customer, forecast, eligible_programs)

    elif "Account Health" in selected_nav or "AccountHealth" in selected_nav:
        render_account_health_tab(customer, is_nipsco)

    elif "AccountShield" in selected_nav:
        render_account_shield_tab(customer, is_nipsco)

    elif "SmartConnect" in selected_nav:
        render_moving_concierge_tab(customer, is_nipsco)

    elif "HomePulse" in selected_nav:
        render_home_pulse_tab(customer, is_nipsco)

# -------------------------------------------------------------
# NIPSCO Official Portal Footer
# -------------------------------------------------------------
footer_company = "Northern Indiana Public Service Company LLC (NIPSCO)" if is_nipsco else "Columbia Gas of Ohio, Inc."
gas_emergency_phone = "1-800-634-3524" if is_nipsco else "1-800-344-4077"
elec_emergency_phone = "1-800-264-7726 (1-800-2-NIPSCO)" if is_nipsco else "N/A (Gas Distribution Territory)"
service_territory = "Northern Indiana" if is_nipsco else "Central & Northern Ohio"

st.markdown(f"""
<div class="nipsco-portal-footer">
    <div class="npf-grid">
        <div class="npf-col">
            <h4>🚨 24/7 Emergency Hotlines</h4>
            <ul>
                <li><strong class="npf-emergency-gas">Gas Leak (24/7):</strong> <span class="npf-phone-val">{gas_emergency_phone}</span></li>
                <li><strong class="npf-emergency-elec">Electric Outage:</strong> <span class="npf-phone-val">{elec_emergency_phone}</span></li>
                <li><strong class="npf-emergency-dig">Dig Safely:</strong> <span class="npf-phone-val">Call 811</span> (Free utility line locate)</li>
                <li><strong class="npf-emergency-tty">Hearing Impaired (TTY):</strong> <span class="npf-phone-val">711</span> Relay Service</li>
            </ul>
        </div>
        <div class="npf-col">
            <h4>👤 My Account Services</h4>
            <ul>
                <li><a href="#">View & Pay Bill (One-Time / Wallet)</a></li>
                <li><a href="#">AutoPay & Paperless Billing</a></li>
                <li><a href="#">12-Month Levelized Budget Billing</a></li>
                <li><a href="#">Self-Service Payment Arrangements</a></li>
                <li><a href="#">Hourly AMI Smart Meter Usage Insights</a></li>
            </ul>
        </div>
        <div class="npf-col">
            <h4>🤝 Energy Assistance & Grants</h4>
            <ul>
                <li><a href="#">Indiana EAP / LIHEAP Grants ($300-$650)</a></li>
                <li><a href="#">NIPSCO Hardship Fund (Crisis Shutoff Hold)</a></li>
                <li><a href="#">Ohio PIPP Plus (5% Income Capped Gas)</a></li>
                <li><a href="#">Columbia Gas WarmChoice Free Insulation</a></li>
                <li><a href="#">Home Energy Assessment & Weatherization</a></li>
            </ul>
        </div>
        <div class="npf-col">
            <h4>⚖️ Regulatory & Compliance</h4>
            <ul>
                <li><a href="#">Indiana Utility Regulatory Commission (IURC) Filings</a></li>
                <li><a href="#">Official Gas & Electric Tariffs and Riders</a></li>
                <li><a href="#">Privacy Notice & Terms of Use</a></li>
                <li><a href="#">Customer Rights & Disconnection Moratorium</a></li>
                <li><a href="#">NiSource Corporate Sustainability (NYSE: NI)</a></li>
            </ul>
        </div>
    </div>
    <div class="npf-bottom">
        <div>
            © 2026 {footer_company} • A NiSource Company • Serving {service_territory}
        </div>
        <div>
            NiSource BillSense™ Proactive Copilot • Built for NiSource & TCS AI Ideathon
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
