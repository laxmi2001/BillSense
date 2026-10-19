# Apex BillSense & 360 Customer Intelligence Platform

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.20%2B-3F4F75.svg)](https://plotly.com/)
[![Status](https://img.shields.io/badge/Status-Production--Ready%20Demo-success.svg)]()
[![Territory](https://img.shields.io/badge/Territory-Apex%20%26%20Columbia%20Gas-004B87.svg)]()
[![Test Suite](https://img.shields.io/badge/Tests-100%25%20Passing-brightgreen.svg)]()

> **Energy AI Ideathon Master Prototype**  
> *"Transforming utility customer operations from reactive billing complaints and emergency calls into proactive, compassionate, and AI-guided energy intelligence."*

> 📑 **Ideathon Presentation & Evaluation Documentation:**  
> - 🏛️ **Judges' Executive Evaluation Dossiers (Tracked in `docs/` for Judges):**  
>   - [`docs/BILLSENSE_JUDGES_DOSSIER.md`](docs/BILLSENSE_JUDGES_DOSSIER.md) *(Concept 3: Proactive Energy & Assistance Copilot)*  
>   - [`docs/ACCOUNTHEALTH_JUDGES_DOSSIER.md`](docs/ACCOUNTHEALTH_JUDGES_DOSSIER.md) *(Concept 4: AccountHealth Guardian & True-Up Recalibration)*  
>   - [`docs/ACCOUNTSHIELD_JUDGES_DOSSIER.md`](docs/ACCOUNTSHIELD_JUDGES_DOSSIER.md) *(Concept 5: AccountShield & ScamBuster Imposter Defense)*  
> - 🎙️ **Presenter Notes & Playbooks (Private in `presenter_notes/`):**  
>   - [`presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md)  
>   - [`presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md)  
>   - [`presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md)  

---

## 📌 Executive Summary

Historically, utility customers interact with their provider only during friction points: opening a shocking monthly bill 30 days after an extreme freeze, suspecting a billing or meter error, falling into arrears, falling prey to utility imposter scams, enduring moving friction, or worrying about gas odors.

The **Apex 360 Customer Intelligence & Safety Platform** unifies **Concepts 3, 4, 5, 6, and 7** from the Energy AI Ideathon into a single, cohesive, production-grade utility portal. It leverages Smart Meter (AMI) hourly telemetry, thermal physics, live weather data, and proactive Generative AI to deliver continuous reassurance, safety, and financial control:

1. **📊 Concept 3: BillSense™ Proactive Energy Copilot (Overview)**
   - Dynamic multi-threshold monitoring (Early: >45%, Mid: >25%, Late: >15%) and real-time velocity crossing detection.
   - Customer-configurable monthly spending caps with automated overage alerts.
   - 30-day cumulative spend burn-rate trajectory Plotly chart with baseline and budget limit overlays.
   - Independent commodity decomposition for Apex dual-fuel (Gas Therms vs. Electric kWh) and Columbia Gas single-meter (CCF).
   - Interactive Plotly visualizations (dual-axis telemetry, cost waterfall, neighborhood peer benchmarks).
   - Multichannel proactive notifications (SMS, Email, Mobile Push).
   - Conversational AI Copilot with hourly diurnal leak verification.
   - 1-click statutory assistance enrollment (Indiana EAP, Apex Hardship, Ohio PIPP Plus, HEAP, WarmChoice).
2. **💳 Concept 4: AccountHealth & Financial Guardian**
   - Real-time Account Health Score (0–100) and motivating 3-step Account Recovery Roadmap.
   - Autonomous 3-tier flexible payment relief plans (Plan 1: 3-Month Split, Plan 2: 14-Day Payday Grace, Plan 3: Energy Assistance Hold) with instant status restoration ($58 \rightarrow 88$).
   - Side-by-side settlement comparison cards and 1-click preset budget pills ($143 Balanced, $135 Current, $150 Cushion) preventing annual true-up shocks.
3. **🛡️ Concept 5: AccountShield & ScamBuster**
   - Priority-split security activity log separating unfamiliar banking modifications from verified normal history.
   - "Not Me – 1-Click Rollback" to immediately cancel unauthorized ACH edits and restore verified banking.
   - GenAI ScamBuster verification copilot with 1-click test pills, high-contrast Customer Safety Verdict cards, live account reality checks, and instant fraud network reporting.
4. **🚚 Concept 6: SmartConnect & Moving Concierge**
   - 5-stage visual move activation stepper (Service Selection $\rightarrow$ New Address $\rightarrow$ Safety Checklist $\rightarrow$ Schedule $\rightarrow$ Live Track).
   - Interactive in-home gas relight safety checklist (18+ adult, pets secured, furnace clearance) with photo verification.
   - Live technician GPS ETA map with route slot reschedule and swap capabilities.
5. **🔍 Concept 7: HomePulse Continuous Safety Hub**
   - 22-hour continuous AMI gas flow anomaly detector identifying sub-dial leaks.
   - Guided odor vs. non-odor emergency diagnostic protocol with direct 24/7 hotline dispatch.
   - Neighborhood pipeline modernization GIS radar.
   - AI meter dial OCR self-read simulator.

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
[Concept 3]          [Concept 4]         [Concept 5]         [Concept 6]          [Concept 7]
Overview &           AccountHealth       AccountShield       SmartConnect         HomePulse
BillSense Copilot    Financial Guardian  & ScamBuster        Moving Concierge     Continuous Safety
• Shock Forecaster   • Health Score      • Security Audit    • 5-Stage Stepper    • 22-hr Leak AMI
• Dual Telemetry     • 3-Tier Cures      • 1-Click Rollback  • Safety Checklist   • Odor Protocol
• Plotly Charts      • Drift Slider      • ScamBuster AI     • Live Tech GPS      • GIS Pipeline
• 1-Click Relief     • Ledger Table      • Imposter Defense  • Slot Reschedule    • Dial OCR Vision
```

---

## ✨ Comprehensive Concept Capabilities

### 📊 Concept 3: BillSense™ Proactive Copilot (`src/forecaster.py`, `src/copilot.py`, `src/assistance_engine.py`)
- **Dynamic Multi-Threshold & Velocity Crossing Engine:** Evaluates daily AMI burn rate with staged thresholds (Early Cycle Days 1–9: $>45\%$, Mid-Cycle Days 10–20: $>25\%$, Late-Cycle Days 21–28: $>15\%$) to trigger alerts the moment surges occur rather than waiting for Day 16.
- **Personal Monthly Budget Cap Setting:** Allows customers/operators to configure a custom monthly spending limit (e.g. $\$220.00$) with real-time breach detection and proactive mitigation pathways.
- **30-Day Cumulative Trajectory Burn-Rate Chart:** Interactive Plotly visualization showing actual spend to date, projected month-end bill, historical baseline pace, personal budget cap line, and breach day callouts.
- **Dual-Commodity Disaggregation:** Demonstrates independent gas heating surges vs. electric baseload for Apex Power & Gas, or gas distribution for Columbia Gas.
- **Interactive Plotly Visualizations:**
  - Dual-axis consumption vs. ambient temperature with spline interpolation and danger bands ($<32^\circ\text{F}$ freeze, $>85^\circ\text{F}$ cooling).
  - Cost driver waterfall decomposition (Baseline $\rightarrow$ Weather Surge $\rightarrow$ Baseload Variance $\rightarrow$ Projected Statement).
- **Pluggable Multi-Model Copilot Engine with Live Model Visibility:**
  - *Built-in Smart Assistant:* Zero-latency (0ms) deterministic rule & telemetry engine embedding diurnal cycling math and Indiana/Ohio statutory relief programs without external dependencies.
  - *Local Ollama Daemon:* Seamless integration with local `llama3.2:3b` on port 11434 with dynamic model tag auto-discovery and graceful zero-downtime fallback.
  - *OpenAI / Custom API Proxy:* Direct integration with `gpt-4o-mini` and custom enterprise endpoints with API key security.
  - *Live Active Engine Status Pill:* Real-time badge above the chat box displaying active engine connectivity and port health (`Connected & Ready ●`).
  - *Per-Message Model Signature Tags:* Every assistant response displays the exact model that generated it (e.g. `🦙 Generated by Local Ollama (llama3.2:3b)` or `⚡ Generated by Built-in Smart Assistant`).
- **1-Click Official Assistance:** Pre-screens eligibility for Indiana (EAP, Apex Hardship) and Ohio (PIPP Plus, HEAP, WarmChoice) with instant confirmation certificates and disconnection moratorium holds.

### 💳 Concept 4: AccountHealth Guardian (`src/account_health.py`)
- **Real-Time Health Scoring (0–100):** Visual circular score meter evaluating on-time history, seasonal bill variance, and baseload trends.
- **Interactive 3-Step Account Recovery Roadmap:** Dynamic, encouraging checklist guiding customers through reviewing account standing, selecting a relief plan, and aligning monthly budget installments.
- **Empathetic Autonomous Payment Relief Plans:**
  1. *Plan 1: Flexible 3-Month Split Arrangement* (50% upfront, remaining divided across subsequent cycles).
  2. *Plan 2: 14-Day Payday Grace Extension* (Immediate freeze on late fees and shutoff actions until payday).
  3. *Plan 3: Energy Assistance Hold* (60-day protective hold while state grants are evaluated).
- **Dynamic Status Recovery:** Applying any relief plan restores account standing from At-Risk ($58/100$) to Protected ($88/100$) with instant agreement confirmation (`ARR-NI-2026-8819`).
- **Intuitive Budget Billing Balancer:** Side-by-side settlement comparison cards showing Current Plan ($135/mo with $+\$96.00$ deficit) vs. Recommended Smart Balance ($143/mo with $\$0.00$ balanced true-up) with 1-click quick-adjustment pills ($143 Balanced, $135 Current, $150 Cushion).
- **Advanced Telemetry Expander:** Collapsible 5-trace Plotly drift chart preserved for technical evaluators and regulatory review.
- **6-Month Payment Ledger:** Itemized historical ledger with on-time badges, payment methods, and cycle descriptions.

### 🛡️ Concept 5: AccountShield & ScamBuster (`src/account_shield.py`)
- **Priority-Split Security Activity Log:** Separates high-priority unfamiliar banking changes from routine verified activity, instantly drawing focus to anomalous events (e.g. ACH edit from Dallas, TX).
- **"Not Me – 1-Click Rollback":** Immediate automated kill-switch that cancels unauthorized bank account modifications, restores verified Chase Bank accounts, applies incident hold `SEC-HOLD-849210`, and dispatches security verification PINs.
- **Tap-Friendly Scam Scenario Pills:** 1-click test pills (`🚨 1. Shutoff Threat (Zelle)`, `🎣 2. Fake Refund Link`, `✅ 3. Official Notice`) with zero text wrapping.
- **Plain-English Customer Safety Verdict Card:** High-contrast threat banner, plain-language red flag explanations (peer-to-peer app bans, 14-day statutory written notice rules), and live account reality checks confirming zero disconnection orders on the customer's actual account.
- **Instant Fraud Network Reporting:** 1-click reporting that logs incident confirmation (`#FRD-2026-9041`) directly into the regional utility fraud blocklist.

### 🚚 Concept 6: SmartConnect Moving Concierge (`src/moving_concierge.py`)
- **5-Stage Visual Move Activation Stepper:** Guides customers step-by-step through Service Selection $\rightarrow$ Address Validation $\rightarrow$ Safety Checklist $\rightarrow$ Appointment Scheduling $\rightarrow$ Live Tracking.
- **In-Home Gas Relight Safety Checklist:** Interactive compliance verification (adult 18+ present, pets secured, unobstructed furnace and water heater path) with photo upload verification.
- **Live Technician ETA Map:** Real-time route tracking with vehicle location, assigned technician credentials, 2-hour arrival windows, and instant reschedule/swap tools.

### 🔍 Concept 7: HomePulse Continuous Safety Hub (`src/home_pulse.py`)
- **22-Hour Continuous AMI Gas Flow Anomaly Detector:** Identifies micro-meter rotations during overnight low-use periods (1 AM–5 AM) to distinguish true heating cycling from dangerous continuous leaks.
- **Guided Odor Emergency Protocol:** Interactive decision tree distinguishing sulfur/rotten-egg odors from whistling sounds or carbon monoxide symptoms, immediately surfacing direct 24/7 dispatch hotlines.
- **Neighborhood Pipeline Modernization GIS Radar:** Interactive mapping of active cast iron / bare steel main replacements, scheduled contractor work, and meter upgrade projects.
- **AI Meter Dial OCR Reader:** Smartphone camera self-read simulator converting analog clockwork meter dials into validated numerical index readings.

---

## 🎨 Modern In-Page Sticky Sidebar Design

To guarantee an authentic enterprise dashboard experience and prevent common off-canvas drawer collapse issues:
- **Embedded In-Page Sidebar Card:** Navigation lives within a permanent layout column (`st.columns([1.28, 3.72], gap="large")`) with a sticky position (`top: 16px`). It **never collapses away** and requires **zero page refreshes**.
- **Untitled UI Active Pills:** Styled radio items featuring `#EFF6FF` background with `#004B87` brand text and subtle border highlights.
- **Profile Avatar Header:** User initials badge, account number, and live service status indicator.
- **Overview-Scoped Header:** The BillSense customer account overview card and climate scenario selector are scoped exclusively to the Overview section, keeping the other 4 service views clean.
- **Ultra-Wide Screen Support:** Container max-width expanded to **`1640px`**, eliminating awkward empty margins on modern high-resolution displays.

---

## 💻 Setup & Installation Guide

### 1. Prerequisites
- **Python:** Python 3.10, 3.11, or 3.12. Verify with:
  ```bash
  python --version
  ```
- **Git:** Installed to clone the repository.

---

### 2. Clone the Repository
```bash
git clone https://github.com/laxmi2001/BillSense.git
cd BillSense
```

---

### 3. Create & Activate a Virtual Environment

#### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell restricts execution, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`)*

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

### 4. Install Dependencies
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

### 5. Run the Automated Master Verification Suite
Before launching the server, verify the integrity of all 5 concepts:
```bash
python tests/test_all_concepts.py
```
*Expected output: `ALL TESTS PASSED! 100% HEALTHY ACROSS ALL CONCEPTS & TERRITORIES`*

---

### 6. Launch the Application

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

### 7. (Optional) Run Local AI Engine with Ollama

BillSense includes an out-of-the-box **Built-in Smart Assistant** that requires **zero setup, zero API keys, and zero external downloads**.

To optionally power the Copilot with an offline, privacy-first local Large Language Model via Ollama:

1. Download and install [Ollama](https://ollama.com/).
2. Pull and start the recommended model:
   ```bash
   ollama run llama3.2:3b
   ```
3. In BillSense, open the sidebar under **AI Copilot Settings** and select:
   `Local Ollama (llama3.2:3b on port 11434)`
4. The live engine status badge will automatically turn to green:
   `🦙 Connected & Ready ● (llama3.2:3b on port 11434)`

*(Note: If Ollama is closed or offline, BillSense automatically and gracefully falls back to the Built-in engine with transparent status badges, preventing any crashes or downtime.)*

---

## 📂 Project Directory Structure

```
BillSense/
├── app.py                             # Master application integrating Concepts 3–7 with Untitled UI sidebar
├── app_concept3_pure.py               # Pristine standalone runner for Concept 3 baseline
├── energy_suite.py                  # Multi-concept executive runner
├── requirements.txt                   # Production dependency manifest
├── README.md                          # Master documentation, architecture & pitch guide
├── PROGRESS_TRACKER.md                # Real-time implementation and verification log
├── INTEGRATION_ROADMAP.md             # Multi-concept architectural specification
├── AI_Ideathon_proposals.md  # Original 7-concept ideathon proposal document
├── Keys.txt                           # Optional API key storage
├── docs/                             # Judges' Executive Evaluation Dossiers (Public & Tracked in Git)
│   ├── BILLSENSE_JUDGES_DOSSIER.md
│   ├── ACCOUNTHEALTH_JUDGES_DOSSIER.md
│   ├── ACCOUNTSHIELD_JUDGES_DOSSIER.md
│   ├── SMARTCONNECT_JUDGES_DOSSIER.md
│   └── HOMEPULSE_JUDGES_DOSSIER.md
├── presenter_notes/                  # Presenter Notes & Deep Technical Guides (Private / Gitignored)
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
│   └── test_all_concepts.py           # Automated test harness for Concepts 3, 4, 5, 6, and 7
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
    ├── account_health.py              # Concept 4: AccountHealth & Financial Guardian
    ├── account_shield.py              # Concept 5: AccountShield & ScamBuster
    ├── moving_concierge.py            # Concept 6: SmartConnect Moving Concierge
    └── home_pulse.py                  # Concept 7: HomePulse Continuous Safety Hub
```

---

## 📑 Formal Evaluation Dossiers & Presenter Guides

| Concept / Innovation | 🏛️ Judges' Executive Evaluation Dossier (Tracked in `docs/`) | 🎙️ Presenter Notes & Cue Cards (`presenter_notes/` - Gitignored) | 📘 Master Architecture & Module Guide (`presenter_notes/` - Gitignored) |
| :--- | :--- | :--- | :--- |
| **Concept 3: BillSense™ Copilot** | [`docs/BILLSENSE_JUDGES_DOSSIER.md`](docs/BILLSENSE_JUDGES_DOSSIER.md) | [`presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/BILLSENSE_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/BILLSENSE_MODULE_GUIDE.md`](presenter_notes/BILLSENSE_MODULE_GUIDE.md) |
| **Concept 4: AccountHealth Guardian** | [`docs/ACCOUNTHEALTH_JUDGES_DOSSIER.md`](docs/ACCOUNTHEALTH_JUDGES_DOSSIER.md) | [`presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTHEALTH_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/ACCOUNTHEALTH_MODULE_GUIDE.md`](presenter_notes/ACCOUNTHEALTH_MODULE_GUIDE.md) |
| **Concept 5: AccountShield & ScamBuster** | [`docs/ACCOUNTSHIELD_JUDGES_DOSSIER.md`](docs/ACCOUNTSHIELD_JUDGES_DOSSIER.md) | [`presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md`](presenter_notes/ACCOUNTSHIELD_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/ACCOUNTSHIELD_MODULE_GUIDE.md`](presenter_notes/ACCOUNTSHIELD_MODULE_GUIDE.md) |
| **Concept 6: SmartConnect Moving Concierge** | [`docs/SMARTCONNECT_JUDGES_DOSSIER.md`](docs/SMARTCONNECT_JUDGES_DOSSIER.md) | [`presenter_notes/SMARTCONNECT_PRESENTER_CHEAT_SHEET.md`](presenter_notes/SMARTCONNECT_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/SMARTCONNECT_MODULE_GUIDE.md`](presenter_notes/SMARTCONNECT_MODULE_GUIDE.md) |
| **Concept 7: HomePulse Continuous Safety** | [`docs/HOMEPULSE_JUDGES_DOSSIER.md`](docs/HOMEPULSE_JUDGES_DOSSIER.md) | [`presenter_notes/HOMEPULSE_PRESENTER_CHEAT_SHEET.md`](presenter_notes/HOMEPULSE_PRESENTER_CHEAT_SHEET.md) | [`presenter_notes/HOMEPULSE_MODULE_GUIDE.md`](presenter_notes/HOMEPULSE_MODULE_GUIDE.md) |

---

## 🎙️ 5-Minute Live Ideathon Pitch Guide

### Minute 1: The Overview & Bill Shock Prevention (Concept 3)
- **Problem:** Customers discover $200–$400 bill spikes 30 days after the freeze when opening their monthly statement.
- **Action:** Open **📊 Overview** $\rightarrow$ Sub-Tab 1: **Customer Overview & Shock Alert**.
- **Demo:** Show Marcus Vance's **Severe Shock Warning Banner** on Day 16 ($329.99 vs. $249 baseline). Highlight proactive multichannel notifications (SMS, Email, Push) and weather root-cause attribution ($88\%$). Switch to Sub-Tab 4: **Assistance & Budget Enrollment** and click **Enroll in Budget Plan (1-Click)** to show instant confirmed relief (`NS-NIP-2026-XXXXXX`).

### Minute 2: Financial Health & Autonomous Cures (Concept 4)
- **Problem:** Late payments lead to credit damage, disconnect notices, and costly field disconnect work orders.
- **Action:** Click **💳 Account Health Guardian** in the in-page sidebar.
- **Demo:** Show the **Account Health Score** ($58/100$ - At Risk). Select **Split Due Date Plan** and click **Activate Cure**. Show the score dynamically jump to **$88/100$ (Good Standing)** with official confirmation. Demonstrate the **Budget Billing Drift Recalibration Slider** adjusting monthly rates to prevent true-up debt.

### Minute 3: Security Defense & ScamBuster (Concept 5)
- **Problem:** Seniors and vulnerable residents are targeted by utility disconnection scams and credential theft.
- **Action:** Click **🛡️ AccountShield & ScamBuster** in the sidebar.
- **Demo:** Highlight the **Live Security Audit Timeline** flagging a Geo-IP anomaly from Ashburn, VA. Click **Not Me – 1-Click Rollback** to immediately lock the session and restore settings. In the **ScamBuster AI Copilot**, test the sample threat: *"Apex Power & Gas shutoff in 30 minutes, pay via Zelle"* $\rightarrow$ show the immediate **🚨 High-Risk Imposter Scam Verdict**.

### Minute 4: Frictionless Moving Concierge (Concept 6)
- **Problem:** Relocations cause billing overlap, missed gas relights, and technician arrival uncertainty.
- **Action:** Click **🚚 SmartConnect Moving Concierge** in the sidebar.
- **Demo:** Walk through the 5-stage stepper. Complete the **In-Home Gas Relight Safety Checklist** (confirming an adult is present and the furnace area is cleared). In the **Live Technician ETA Map**, demonstrate rescheduling the appointment slot with live route optimization.

### Minute 5: Continuous Safety & Leak Detection (Concept 7)
- **Problem:** Sub-dial natural gas leaks inside walls or pilot failures can go unnoticed until catastrophic.
- **Action:** Click **🔍 HomePulse Continuous Safety** in the sidebar.
- **Demo:** Show the **22-Hour Continuous AMI Gas Flow Anomaly Detector** charting overnight non-zero flow. Walk through the **Guided Odor Emergency Protocol** showing how customer safety questions immediately route to the 24/7 gas emergency hotline (`1-800-634-3524`). Conclude with the **AI Meter Dial OCR Reader**.

---

## 📝 Changelog & Release History

| Version | Target Components | Description of Updates |
| :---: | :--- | :--- |
| **v1.0.0** | `src/`, `app.py` | Complete base implementation of Concept 3 (3-month AMI generation, Day 16 forecaster, assistance screener, Smart Built-in Copilot). |
| **v1.1.0** | `src/data_generator.py`, `src/forecaster.py` | Dual-Meter Architecture Integration: Distinct Gas (`GMTR-IN-...`) and Electric (`EMTR-IN-...`) smart meters for Apex Power & Gas. |
| **v1.4.0** | `app.py` | Apex Power & Gas Official Portal Layout: 24/7 hotline ribbon, branded navbar, breadcrumb trail, and 4-column corporate footer. |
| **v1.5.0** | `app.py` | Integrated header account switcher, modal customer profile synthesis, and embedded weather popover. |
| **v2.0.0** | `src/`, `tests/` | **Multi-Concept Expansion (Concepts 4–7):** Built AccountHealth Guardian, AccountShield & ScamBuster, SmartConnect Moving Concierge, HomePulse Continuous Safety Hub, and master verification suite. |
| **v2.1.0** | `app.py` | **Untitled UI Modern In-Page Sticky Sidebar:** Replaced collapsible drawer with permanent in-page sticky navigation card (`st.columns`), eliminating disappearing sidebar glitches. Segregated Concept 3 into 4 sub-tabs under Overview. |
| **v2.2.0** | `app.py`, `README.md` | **Display & Layout Polish:** Expanded page max-width to `1640px` for wide screens; increased sidebar width ratio to `[1.28, 3.72]` and extended lower sidebar padding with spacer below the emergency bar; scoped Account Overview & Climate Simulation header exclusively to Overview. Master test suite verified at 100% pass rate. |

---

## 📄 License & Attribution
Developed for the **Energy AI Ideathon**. Designed specifically for Apex Energy operating companies (**Columbia Gas of Ohio** and **Apex Power & Gas**). All rights reserved.
