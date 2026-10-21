# Apex BillSense & 360 Customer Intelligence Platform
### 🎙️ Presenter & Technical Playbook Edition

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.20%2B-3F4F75.svg)](https://plotly.com/)
[![Status](https://img.shields.io/badge/Status-Presenter%20Edition-purple.svg)]()
[![Territory](https://img.shields.io/badge/Territory-Apex%20Power%20%26%20Apex%20Gas-004B87.svg)]()
[![Test Suite](https://img.shields.io/badge/Tests-100%25%20Passing-brightgreen.svg)]()

> 🎙️ **Internal Demonstration & Presenter Reference Edition**  
> This branch contains the full operational prototype **plus** complete backstage demonstration playbooks, timed pitch scripts, presenter cue cards, and deep module architecture guides in [`presenter_notes/`](presenter_notes/).

---

## ⚡ Quick-Access Presenter Tooling

- ⏱️ **Master 5-Minute Live Pitch Script:** [`presenter_notes/5_MINUTE_LIVE_PITCH_GUIDE.md`](presenter_notes/5_MINUTE_LIVE_PITCH_GUIDE.md)
- 📊 **Concept 1 (BillSense) Cue Cards:** [`presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md)
- 💳 **Concept 2 (AccountHealth) Cue Cards:** [`presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md)
- 🛡️ **Concept 3 (AccountShield) Cue Cards:** [`presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md)
- 🚚 **Concept 4 (SmartConnect) Cue Cards:** [`presenter_notes/SMARTCONNECT_PRESENTER_CHEAT_SHEET.md`](presenter_notes/SMARTCONNECT_PRESENTER_CHEAT_SHEET.md)
- 🔍 **Concept 5 (HomePulse) Cue Cards:** [`presenter_notes/HOMEPULSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/HOMEPULSE_PRESENTER_CHEAT_SHEET.md)

---

## 📌 Executive Summary

Historically, utility customers interact with their provider only during friction points: opening a shocking monthly bill 30 days after an extreme freeze, suspecting a billing or meter error, falling into arrears, falling prey to utility imposter scams, enduring moving friction, or worrying about gas odors.

The **Apex 360 Customer Intelligence & Safety Platform** unifies **Concepts 1 through 5** into a single, cohesive, production-grade utility portal. It leverages Smart Meter (AMI) hourly telemetry, thermal physics, live weather data, and proactive Generative AI to deliver continuous reassurance, safety, and financial control:

1. **📊 Concept 1: BillSense™ Proactive Energy Copilot**
   - Dynamic multi-threshold monitoring (Early: >45%, Mid: >25%, Late: >15%) and real-time velocity crossing detection.
   - Customer-configurable monthly spending caps with automated overage alerts.
   - Visual Monthly Spending Tracker progress bar alongside 30-day burn-rate trajectory Plotly charts.
   - Independent commodity decomposition for Apex Power & Gas dual-fuel (Gas Therms vs. Electric kWh) and Apex Gas single-meter (CCF).
   - Interactive Plotly visualizations (dual-axis telemetry, cost waterfall, neighborhood peer benchmarks).
   - Multichannel proactive notifications (SMS, Email, Mobile Push).
   - Conversational AI Copilot with hourly diurnal cycling verification.
   - 1-click statutory assistance enrollment (Indiana EAP, Apex Hardship, Ohio PIPP Plus, HEAP, WarmChoice).
2. **💳 Concept 2: AccountHealth & Financial Guardian**
   - Real-time Account Health Score (0–100) and motivating 3-step Account Recovery Roadmap.
   - Autonomous 3-tier flexible payment relief plans (Plan 1: 3-Month Split, Plan 2: 14-Day Payday Grace, Plan 3: Energy Assistance Hold) with instant status restoration ($58 \rightarrow 88$).
   - Side-by-side settlement comparison cards and 1-click preset budget pills ($143 Balanced, $135 Current, $150 Cushion) preventing annual true-up shocks.
3. **🛡️ Concept 3: AccountShield & ScamBuster**
   - Priority-split security activity log separating unfamiliar banking modifications from verified normal history.
   - "Not Me – 1-Click Rollback" to immediately cancel unauthorized ACH edits and restore verified banking.
   - GenAI ScamBuster verification copilot with 1-click test pills, high-contrast Customer Safety Verdict cards, live account reality checks, and instant fraud network reporting.
4. **🚚 Concept 4: SmartConnect & Moving Concierge**
   - 5-stage visual move activation stepper (Service Selection $\rightarrow$ New Address $\rightarrow$ Safety Checklist $\rightarrow$ Schedule $\rightarrow$ Live Track).
   - Interactive in-home gas relight safety checklist (18+ adult, pets secured, furnace clearance) with photo verification.
   - Live technician GPS ETA map with route slot reschedule and swap capabilities.
5. **🔍 Concept 5: HomePulse Continuous Safety Hub**
   - 22-hour continuous AMI gas flow anomaly detector identifying sub-dial leaks.
   - 3 Plain-English Safety KPI cards (Rest Time, Flow Intensity, Fuel Waste) and 24-hour color-block activity ribbon.
   - Collapsible comparative 24-hr gas flow graph dropdown expander for technical audits.
   - Guided odor vs. non-odor emergency diagnostic protocol with direct 24/7 hotline dispatch.
   - Neighborhood pipeline modernization GIS radar.
   - AI meter dial OCR self-read simulator.

---

## 👥 Customer Accounts & Simulation Profiles

The platform includes **6 calibrated customer archetypes** representing diverse housing vintages, heating systems, income tiers, and dual/single-commodity meters across Apex service territories. Under the default **Polar Vortex** simulation, the accounts are calibrated to provide **4 abnormal bills** (triggering proactive shock alerts) and **2 normal bills** (tracking steadily on budget):

| Account ID | Customer Name | Operating Territory | Fuel Type / Meters | Polar Vortex Status | Projected Shock % | Severity Tier | Key Persona & Demonstration Focus |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`CUST-IN-001`** | **Marcus Vance** | Apex Power & Gas | Dual-Fuel (Gas & Electric) | ⚠️ **Abnormal** | **+32.0%** | Severe Shock | Drafty 1968 home; sharp winter surge; qualifies for EAP & Budget Billing |
| **`CUST-OH-002`** | **Sarah Jenkins** | Apex Gas (Ohio) | Natural Gas Only (CCF) | ⚠️ **Abnormal** | **+49.5%** | Severe Shock | Single mother in Columbus; qualifies for Ohio PIPP Plus (5% income cap) |
| **`CUST-IN-003`** | **David Miller** | Apex Power & Gas | Dual-Fuel (Gas & Electric) | ✅ **Normal** | **+3.9%** | Normal Stability | High-efficiency envelope & furnace; smart setback maintains steady budget |
| **`CUST-OH-004`** | **Elena Rodriguez** | Apex Gas (Ohio) | Natural Gas Only (CCF) | ⚠️ **Abnormal** | **+50.1%** | Severe Shock | Retired senior; 1955 gravity furnace; WarmChoice free insulation candidate |
| **`CUST-IN-005`** | **Robert Chen** | Apex Power & Gas | Dual-Fuel (Gas & Electric) | ✅ **Normal** | **+2.6%** | Normal Stability | 2018 Energy Star home with hybrid heat pump; usage remains on track |
| **`CUST-OH-006`** | **Patricia Washington** | Apex Gas (Ohio) | Natural Gas Only (CCF) | ⚠️ **Abnormal** | **+45.5%** | Severe Shock | Arrears from prior freeze; facing shutoff; emergency HEAP grant candidate |

---

## 🏛️ System Architecture

```
                                [Apex Enterprise Core]
                                            │
               ┌────────────────────────────┼────────────────────────────┐
               ▼                            ▼                            ▼
     [Hourly AMI Telemetry]     [Live Weather & Physics]     [Customer Persona Data]
      (2,160 readings/90 days)    (Gary, IN / Columbus, OH)    (Single & Dual-Fuel Accounts)
               │                            │                            │
               └────────────────────────────┼────────────────────────────┘
                                            ▼
                    [In-Page Untitled UI Navigation Shell]
                (Sticky In-Page Sidebar Card • 1640px Layout)
                                            │
   ┌────────────────────┬───────────────────┼───────────────────┬────────────────────┐
   ▼                    ▼                   ▼                   ▼                    ▼
[Concept 1]          [Concept 2]         [Concept 3]         [Concept 4]          [Concept 5]
BillSense Copilot    AccountHealth       AccountShield       SmartConnect         HomePulse
• Shock Forecaster   • Health Score      • Security Audit    • 5-Stage Stepper    • 22-hr Leak AMI
• Dual Telemetry     • 3-Tier Cures      • 1-Click Rollback  • Safety Checklist   • Activity Ribbon
• Plotly Charts      • Drift Slider      • ScamBuster AI     • Live Tech GPS      • Odor Protocol
• 1-Click Relief     • Ledger Table      • Imposter Defense  • Slot Reschedule    • Dial OCR Vision
```

---

## 🎙️ 5-Minute Live Ideathon Pitch Guide

### Minute 1: Overview & Bill Shock Prevention (Concept 1: BillSense™)
- **Problem:** Customers discover $200–$400 winter bill spikes 30 days after a cold snap when opening their monthly statement.
- **Action:** Open **⚡ BillSense** $\rightarrow$ Sub-Tab 1: **📊 Bill Overview & Early Warning**.
- **Demo:** Show Marcus Vance's **Severe Shock Warning Banner** on Day 16 ($329.99 projected vs. $249.94 baseline, +32.0% shock). Highlight proactive multichannel notifications (SMS, Email, Push) and weather root-cause attribution ($88\%$). Switch to Sub-Tab 3: **🤝 Payment Assistance & Budget Options** and click **Enroll in Budget Plan (1-Click)** to show instant confirmed relief (`NS-NIP-2026-XXXXXX`). Switch to Sarah Jenkins to demonstrate automatic Ohio PIPP Plus income-capped relief.

### Minute 2: Financial Health & Autonomous Cures (Concept 2: AccountHealth Guardian)
- **Problem:** Late payments lead to credit damage, disconnect notices, and costly utility field shutoff dispatches.
- **Action:** Click **💳 Account Health Guardian** in the in-page navigation.
- **Demo:** Point to the **Account Health Score** ($58/100$ - At Risk) and the 3-step Account Recovery Roadmap. Select **Plan 1: 3-Month Split Due Date** or **Plan 2: 14-Day Payday Grace** and click **Activate Cure**. Show the health score dynamically jump to **$88/100$ (Protected / Good Standing)** with instant agreement confirmation. Demonstrate the **Budget Billing True-Up Balancer** comparing Current Plan ($135/mo with $+\$96$ deficit) to Recommended Smart Balance ($143/mo balanced).

### Minute 3: Security Defense & ScamBuster (Concept 3: AccountShield & ScamBuster)
- **Problem:** Vulnerable utility customers are relentlessly targeted by coercive shutoff scams demanding immediate gift cards or Zelle.
- **Action:** Click **🛡️ AccountShield & ScamBuster** in the sidebar.
- **Demo:** Highlight the **Priority Security Audit Feed** flagging an unauthorized bank edit originating from an anomalous IP location. Click **Not Me – 1-Click Rollback** to immediately lock the session, restore verified banking, and apply incident hold `SEC-HOLD-849210`. In the **ScamBuster AI Copilot**, test the sample threat chip: *"Apex Gas Urgent: Disconnect crew dispatched, pay $189 via Zelle in 45 min"* $\rightarrow$ show the immediate **🚨 High-Risk Imposter Scam Verdict** cross-referencing actual zero-arrears account reality.

### Minute 4: Frictionless Moving Concierge (Concept 4: SmartConnect)
- **Problem:** Relocations cause billing overlap, missed gas relights, and technician arrival uncertainty.
- **Action:** Click **🚚 SmartConnect Moving Concierge** in the sidebar.
- **Demo:** Walk through the 5-stage activation stepper (Select Services $\rightarrow$ Address $\rightarrow$ Safety Checklist $\rightarrow$ Schedule $\rightarrow$ Live Track). Complete the **In-Home Gas Relight Safety Checklist** (confirming an adult age 18+ is present and the furnace area is cleared). In the **Live Technician ETA Map**, demonstrate rescheduling the appointment slot with live route optimization and vehicle tracking.

### Minute 5: Continuous Safety & Leak Detection (Concept 5: HomePulse Continuous Safety Hub)
- **Problem:** Sub-dial natural gas leaks inside wall cavities or pilot failures go unnoticed until catastrophic.
- **Action:** Click **🔍 HomePulse Continuous Safety** in the sidebar.
- **Demo:** Point to the 3 safety KPI cards (**Rest Time: 0 hrs**, **Flow Intensity: High**, **Fuel Waste**) and the 24-hour color-block activity ribbon clearly flagging continuous flow. Expand the **📊 View Hourly Gas Flow Graph** to show the side-by-side comparative telemetry. Walk through the **Guided Odor Emergency Protocol** showing how customer safety questions immediately route to the 24/7 gas emergency hotline (`1-800-634-3524`). Conclude with the **AI Meter Dial OCR Reader** smartphone self-read simulator.

---

## 📑 Master Evaluation Dossiers & Presenter Guides

| Concept / Innovation | 🏛️ Executive Evaluation Dossier (Tracked in `docs/`) | 🎙️ Presenter Notes & Cue Cards (`presenter_notes/`) | 📘 Master Architecture & Module Guide (`presenter_notes/`) |
| :--- | :--- | :--- | :--- |
| **Concept 1: BillSense™ Copilot** | [`docs/BILLSENSE_JUDGES_DOSSIER.md`](docs/BILLSENSE_JUDGES_DOSSIER.md) | [`presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/BILLSENSE_MODULE_GUIDE.md`](presenter_notes/BILLSENSE_MODULE_GUIDE.md) |
| **Concept 2: AccountHealth Guardian** | [`docs/ACCOUNTHEALTH_JUDGES_DOSSIER.md`](docs/ACCOUNTHEALTH_JUDGES_DOSSIER.md) | [`presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/ACCOUNTHEALTH_MODULE_GUIDE.md`](presenter_notes/ACCOUNTHEALTH_MODULE_GUIDE.md) |
| **Concept 3: AccountShield & ScamBuster** | [`docs/ACCOUNTSHIELD_JUDGES_DOSSIER.md`](docs/ACCOUNTSHIELD_JUDGES_DOSSIER.md) | [`presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/ACCOUNTSHIELD_MODULE_GUIDE.md`](presenter_notes/ACCOUNTSHIELD_MODULE_GUIDE.md) |
| **Concept 4: SmartConnect Moving Concierge** | [`docs/SMARTCONNECT_JUDGES_DOSSIER.md`](docs/SMARTCONNECT_JUDGES_DOSSIER.md) | [`presenter_notes/SMARTCONNECT_PRESENTER_CHEAT_SHEET.md`](presenter_notes/SMARTCONNECT_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/SMARTCONNECT_MODULE_GUIDE.md`](presenter_notes/SMARTCONNECT_MODULE_GUIDE.md) |
| **Concept 5: HomePulse Continuous Safety Hub** | [`docs/HOMEPULSE_JUDGES_DOSSIER.md`](docs/HOMEPULSE_JUDGES_DOSSIER.md) | [`presenter_notes/HOMEPULSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/HOMEPULSE_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/HOMEPULSE_MODULE_GUIDE.md`](presenter_notes/HOMEPULSE_MODULE_GUIDE.md) |

---

## 📂 Project Directory Structure (Presenter Edition)

```
BillSense/
├── app.py                             # Master application integrating Concepts 1–5 with Untitled UI sidebar
├── app_concept3_pure.py               # Standalone runner for pure Concept 1 baseline
├── energy_suite.py                    # Multi-concept executive runner
├── requirements.txt                   # Production dependency manifest
├── README.md                          # Master documentation & presenter playbook guide
├── PROGRESS_TRACKER.md                # Real-time implementation and verification log
├── INTEGRATION_ROADMAP.md             # Multi-concept architectural specification
├── AI_Ideathon_proposals.md           # Original ideathon proposals and problem taxonomy
├── Keys.txt                           # Optional API key storage
├── docs/                              # Judges' Executive Evaluation Dossiers (Public & Tracked in Git)
│   ├── BILLSENSE_JUDGES_DOSSIER.md
│   ├── ACCOUNTHEALTH_JUDGES_DOSSIER.md
│   ├── ACCOUNTSHIELD_JUDGES_DOSSIER.md
│   ├── SMARTCONNECT_JUDGES_DOSSIER.md
│   └── HOMEPULSE_JUDGES_DOSSIER.md
├── presenter_notes/                   # Presenter Notes, Cue Cards & Timed Pitch Scripts (Tracked on this branch)
│   ├── 5_MINUTE_LIVE_PITCH_GUIDE.md   # Complete 5-minute timed live demonstration walkthrough
│   ├── BILLSENSE_PRESENTER_CHEAT_SHEET.md
│   ├── BILLSENSE_MODULE_GUIDE.md
│   ├── ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md
│   ├── ACCOUNTHEALTH_MODULE_GUIDE.md
│   ├── ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md
│   ├── ACCOUNTSHIELD_MODULE_GUIDE.md
│   ├── SMARTCONNECT_PRESENTER_CHEAT_SHEET.md
│   ├── SMARTCONNECT_MODULE_GUIDE.md
│   ├── HOMEPULSE_PRESENTER_CHEAT_SHEET.md
│   └── HOMEPULSE_MODULE_GUIDE.md
├── tests/
│   └── test_all_concepts.py           # Automated test harness for Concepts 1 through 5
└── src/
    ├── __init__.py                    # Module namespace package
    ├── config.py                      # Apex Energy brand colors, rate tariffs, FPL & SMI data
    ├── weather_service.py             # Open-Meteo live API + scenario temperature generator
    ├── data_generator.py              # Customer roster, building thermal model & AMI telemetry
    ├── forecaster.py                  # Mid-cycle bill shock projection & proactive alert payloads
    ├── assistance_engine.py           # Statutory assistance screener & 1-click enrollment engine
    ├── copilot.py                     # Multi-backend conversational AI copilot
    ├── ui_components.py               # Plotly dual-axis, waterfall, and budget charts
    ├── suite_shared.py                # Shared state, customer ledgers, and telemetry generators
    ├── account_health.py              # Concept 2: AccountHealth & Financial Guardian
    ├── account_shield.py              # Concept 3: AccountShield & ScamBuster
    ├── moving_concierge.py            # Concept 4: SmartConnect Moving Concierge
    └── home_pulse.py                  # Concept 5: HomePulse Continuous Safety Hub
```

---

## 💻 Setup & Installation Guide

### 1. Prerequisites
- **Python:** Python 3.10, 3.11, or 3.12. Verify with:
  ```bash
  python --version
  ```
- **Git:** Installed to clone the repository.

---

### 2. Create & Activate a Virtual Environment

#### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### On Windows (Command Prompt):
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

#### On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### 3. Install Dependencies
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

### 4. Run the Automated Master Verification Suite
Before launching the server, verify the integrity of all 5 concepts:
```bash
python tests/test_all_concepts.py
```
*Expected output: `ALL TESTS PASSED! 100% HEALTHY ACROSS ALL CONCEPTS & TERRITORIES`*

---

### 5. Launch the Application

Run the master Streamlit application:
```bash
python -m streamlit run app.py
```

To run on a specific port or in headless mode:
```bash
python -m streamlit run app.py --server.port 8501 --server.headless true
```

Open your browser and navigate to:
```
http://localhost:8501
```

---

## 📝 Changelog & Release History

| Version | Target Components | Description of Updates |
| :---: | :--- | :--- |
| **v1.0.0** | `src/`, `app.py` | Complete base implementation of Concept 1: BillSense (3-month AMI generation, Day 16 forecaster, assistance screener, Smart Built-in Copilot). |
| **v1.1.0** | `src/data_generator.py`, `src/forecaster.py` | Dual-Meter Architecture Integration: Distinct Gas (`GMTR-IN-...`) and Electric (`EMTR-IN-...`) smart meters for Apex Power & Gas. |
| **v1.4.0** | `app.py` | Apex Official Portal Layout: 24/7 hotline ribbon, branded navbar, breadcrumb trail, and 4-column corporate footer. |
| **v1.5.0** | `app.py` | Integrated header account switcher, modal customer profile synthesis, and embedded weather popover. |
| **v2.0.0** | `src/`, `tests/` | **Multi-Concept Expansion (Concepts 2–5):** Built AccountHealth Guardian, AccountShield & ScamBuster, SmartConnect Moving Concierge, HomePulse Continuous Safety Hub, and master verification suite. |
| **v2.1.0** | `app.py` | **Untitled UI Modern In-Page Sticky Sidebar:** Replaced collapsible drawer with permanent in-page sticky navigation card (`st.columns`), eliminating disappearing sidebar glitches. |
| **v2.2.0** | `app.py`, `src/` | **Layout Polish & Column Exception Resolution:** Fluid `clamp()` responsive scaling, segregation of AccountShield into 2 clean sections, and full 1640px ultra-wide container support. |
| **v2.3.0** | `src/`, `app.py`, `README.md` | **Customer Simulation & Branding Standardization:** Calibrated 6 customer archetypes to 4 abnormal bills and 2 normal bills; standardized uniform Apex branding across Dual-Fuel and Natural Gas operating divisions; upgraded HomePulse with 3 safety KPI cards, 24-hr activity ribbon, and collapsible flow chart; renumbered concepts to 1–5; and packaged presenter playbooks on dedicated branch. |
