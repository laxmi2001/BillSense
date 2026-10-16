# NiSource BillSense – Proactive Bill Shock & Energy Assistance Copilot

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.20%2B-3F4F75.svg)](https://plotly.com/)
[![Status](https://img.shields.io/badge/Status-Production--Ready%20Demo-success.svg)]()
[![Territory](https://img.shields.io/badge/Territory-NIPSCO%20%26%20Columbia%20Gas-004B87.svg)]()

> **NiSource & TCS AI Ideathon Blueprint (Concept 3)**  
> *"Transforming the utility-customer relationship from reactive billing complaints into proactive, compassionate energy guidance."*

---

## 📌 Executive Summary

Utility customers historically discover severe seasonal bill spikes 30 days after the fact when opening their monthly utility statement. This seasonal **"bill shock"**—triggered by sub-zero polar vortex freezes or high-humidity summer heat domes—leads to peak call center congestion, high customer frustration, payment defaults, and avoidable field disconnection orders.

**NiSource BillSense** combines Smart Meter (AMI) hourly telemetry with live meteorological APIs and thermal building modeling to:
1. **Detect Bill Shock Mid-Cycle (Day 16 of 30):** Flags accounts tracking $>25\%$ above their baseline before the billing cycle ever closes.
2. **Deliver Proactive Multichannel Notifications:** Reassures customers via plain-English SMS, email, and mobile push notifications with exact weather root-cause attribution.
3. **Visually Decompose Bills:** Empowers customers with interactive dual-axis consumption charts, cost driver waterfall breakdowns, and neighborhood peer benchmarking.
4. **Explain with Conversational GenAI:** Answers natural inquiries (*"Why is my bill high?"*, *"Did my meter break or is there a leak?"*) using hourly diurnal telemetry validation.
5. **Enable 1-Click Statutory Assistance Enrollment:** Pre-screens households against official programs (**NIPSCO Budget Plan**, **Indiana EAP / LIHEAP**, **NIPSCO Hardship**, **Columbia Gas Budget Plan**, **Ohio PIPP Plus**, **Ohio HEAP**, and **WarmChoice**) and generates instant verified enrollment certificates.
6. **Provide Executive Macro Analytics:** Demonstrates measurable business ROI, including **32.4% call deflection** and hundreds of thousands of dollars in call center labor savings.

---

## 🏛️ System Architecture

```
[3-Month Hourly AMI Telemetry]         [Live Open-Meteo Weather API]
     (2,160 readings)                  (Gary, IN / Columbus, OH / Coordinates)
            │                                      │
            └──────────────────┬───────────────────┘
                               ▼
                 [Mid-Cycle Anomaly Forecaster]
             (Evaluates Day 16: Shock Variance > 25%)
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
   [Proactive Alerts]   [Plotly Decomposition]  [Assistance Engine]
  (SMS, Email, Push)    (Dual-Axis, Waterfall)  (EAP, PIPP, Budget)
            │                  │                  │
            └──────────────────┼──────────────────┘
                               ▼
               [Multi-Model AI Copilot Portal]
            (Smart Built-in / Ollama / OpenAI)
                               │
                               ▼
            [Streamlit Utility Experience Portal]
             (Customer Portal & Executive Hub)
```

---

## ✨ Comprehensive Feature Matrix

### 1. Mid-Cycle Bill Shock Forecaster (`src/forecaster.py`)
- **Halfway Assessment (Day 16 of 30):** Analyzes the first 16 days of actual smart meter consumption and projects the closing 14 days based on degree-day weather models.
- **Dynamic Thresholding:** Automatically categorizes variance into **Normal Stability** ($<10\%$), **Moderate Variance** ($10\%\text{--}25\%$), **High Shock** ($25\%\text{--}45\%$), and **Severe Shock** ($>45\%$).
- **Weather Root-Cause Attribution:** Quantifies the exact dollar amount and percentage of the bill increase driven purely by outside Heating Degree Days (HDD) or Cooling Degree Days (CDD).

### 2. Dual-Meter vs. Single-Meter Multi-Commodity Architecture (`src/data_generator.py`)
- **NIPSCO (Northern Indiana):** Models true dual-fuel households with distinct physical meters:
  - **Natural Gas Meter:** `GMTR-IN-XXXXXX` (billed in Therms with Gas Cost Recovery `GCR` riders).
  - **Electric Smart Meter:** `EMTR-IN-XXXXXX` (billed in kWh with Fuel Adjustment Clause `FAC` riders).
  - Isolates which meter drove the variance (e.g., proving gas heating jumped $+65\%$ while electric baseload remained flat).
- **Columbia Gas (Central Ohio):** Models pure natural gas distribution with single gas meters (`GMTR-OH-XXXXXX`) billed in CCF with Standard Choice Offer (`SCO`) tariffs.

### 3. High-Resolution Weather & Thermal Building Engine (`src/weather_service.py`)
- **Real-Time Open-Meteo API:** Fetches live temperature, humidity, and wind speed for any operating territory latitude/longitude with graceful local fallback.
- **Scenario Simulation Profiles:**
  - ❄️ **Arctic Polar Vortex:** Consecutive days of $2^\circ\text{F}$ to $-8^\circ\text{F}$ freezing conditions.
  - ☀️ **Summer Heatwave Surge:** $96^\circ\text{F}\text{--}102^\circ\text{F}$ heat dome triggering continuous electric AC runtimes.
  - 🍂 **Mild Seasonal Normal:** Temperate shoulder baseline.
  - 🌦️ **Live Sensor Feed:** Synchronized with actual real-time weather stations.
- **Thermal Envelope Physics:** Dynamically models building heat loss/gain based on home square footage and insulation grade (Vintage 1968 drafty, Standard 1994, or Modern Energy Star).

### 4. Interactive Plotly Visualizations (`src/ui_components.py`)
- **Dual-Axis Telemetry Chart:** Real-time overlay of daily consumption vs. outdoor temperature.
  - Includes interactive **Meter Stream Switcher** (Gas Therms/CCF vs. Electric kWh vs. Consolidated Cost).
  - Visual **$32^\circ\text{F}$ Freezing Line** and **$85^\circ\text{F}$ Cooling Line** to prove weather correlation.
- **Cost Driver Waterfall Breakdown:** Decomposes the monthly variance from Normal Baseline $\rightarrow$ Weather Surge $\rightarrow$ Baseload Variance $\rightarrow$ Projected Statement.
- **Neighborhood Peer Benchmark:** Contextualizes consumption against Energy Star peers and neighborhood averages in the same ZIP code.
- **12-Month Levelized Cashflow Smoothing:** Visualizes volatile seasonal spikes against steady, budget-levelized monthly billing.

### 5. Multi-Model Conversational Copilot (`src/copilot.py`)
- **Built-in Smart Engine:** 0ms latency, 100% deterministic, context-rich reasoning ideal for fast, reliable judge presentations without API keys or internet requirements.
- **Local Ollama Integration:** Ready to connect to local open-source LLMs (e.g. `llama-3.2-3b-it`) running on port `11434`.
- **OpenAI / Custom API Proxy:** Seamless support for cloud LLMs configured via `Keys.txt` or UI input.
- **Proactive Leak & Safety Verification:** Evaluates hourly diurnal telemetry (1 AM–5 AM overnight baseload) to rule out continuous pipe leaks or broken meters and reassures the customer.

### 6. Official Statutory Assistance Relief Engine (`src/assistance_engine.py`)
- **Indiana Programs (NIPSCO):**
  - **NIPSCO Equal Payment Budget Plan:** Universal pre-approved 12-month levelized billing.
  - **Indiana EAP / LIHEAP:** IHCDA state grant pre-screening ($\le 60\%$ State Median Income / $200\%$ FPL, providing $\$300\text{--}\$650$ direct credits).
  - **NIPSCO Hardship Fund:** Crisis grant relief (up to $\$400$) with immediate 30-day shutoff holds.
  - **Flexible Payment Agreements:** 3-to-6 month self-service installment plans with waived late fees.
- **Ohio Programs (Columbia Gas):**
  - **Columbia Gas Budget Payment Plan:** 12-month levelized billing with annual August true-up.
  - **Ohio PIPP Plus (PUCO Regulated):** Statutory income-capped plan ($\le 175\%$ FPL) capping gas bills at strictly **5% of gross monthly income**, featuring $1/24\text{th}$ debt forgiveness for every on-time payment.
  - **Ohio HEAP & Winter Crisis:** Direct heating relief credits ($\$175\text{--}\$450$).
  - **WarmChoice® Weatherization:** 100% free home energy audit, attic/wall insulation, and high-efficiency furnace tune-ups ($\le 200\%$ FPL).
- **1-Click Simulated Enrollment:** Generates an official confirmation number (`NS-NIP-2026-XXXXXX` / `NS-COL-2026-XXXXXX`), calculates immediate cash savings, and locks in disconnection protection.

### 7. Executive Operations & Call Deflection Hub (`app.py` Tab 5)
- Macro operational analytics across **1,420,000 active AMI meters**.
- Tracks **38,450 mid-cycle shock alerts** generated and an estimated **32.4% call deflection rate** ($12,450$ inbound calls deflected).
- Quantifies seasonal net operational savings of **$\$435,750$** based on $\$35$ avoided cost per CSR call.

### 8. Dynamic Persona Synthesizer
- Allows judges and users to create any custom customer on the fly (selecting company, home size, insulation, income tier, and arrears) and instantly inspect the generated telemetry and assistance eligibility.

---

## 💻 Setup & Installation Guide (For Any New System)

Follow these steps to set up and run BillSense on any clean machine (Windows, macOS, or Linux).

### 1. Prerequisites
- **Python:** Python 3.10, 3.11, or 3.12 installed. Verify with:
  ```bash
  python --version
  ```
- **Git:** Installed to clone the repository.

---

### 2. Clone the Repository
```bash
git clone https://github.com/<your-org>/BillSense.git
cd BillSense
```

---

### 3. Create & Activate a Virtual Environment

#### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell restricts script execution, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`)*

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
Install all required libraries specified in [`requirements.txt`](requirements.txt):
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

#### Package Manifest:
- `streamlit>=1.35.0`: Utility web application framework
- `plotly>=5.20.0`: Interactive charts (dual-axis, waterfall, budget)
- `pandas>=2.0.0`: AMI time-series manipulation
- `numpy>=1.24.0`: Hourly diurnal telemetry synthesis & thermal calculations
- `requests>=2.31.0`: Open-Meteo meteorological API calls
- `scipy>=1.10.0`: Mathematical and distribution modeling
- `pydantic>=2.0.0`: Data schema validation
- `python-dotenv>=1.0.0`: Environment variable management

---

### 5. Launch the Application

Run the Streamlit application using `python -m streamlit` (recommended across all platforms to avoid PATH alias issues):

```bash
python -m streamlit run app.py
```

To run in headless mode or bind to a specific port:
```bash
python -m streamlit run app.py --server.port 8501 --server.headless true
```

Open your browser and navigate to:
```
http://localhost:8501
```

---

## 🔑 LLM Backend Configuration (Optional)

BillSense is designed to run **out-of-the-box with zero configuration** using the **Smart Built-in Copilot Engine**. If you wish to enable external LLM backends:

1. **Smart Built-in (Default - Recommended for live demos):**
   - Requires no API key, no external server, and operates with zero latency.
2. **Local Ollama:**
   - Install [Ollama](https://ollama.ai/) and pull a lightweight model:
     ```bash
     ollama run llama3.2:3b
     ```
   - In the BillSense sidebar, switch the Reasoning Engine to **Local Ollama (port 11434)**.
3. **OpenAI / Custom API Proxy:**
   - Place your API key in a file named `Keys.txt` in the project root directory, or enter it directly in the sidebar password field during runtime.

---

## 📂 Project Directory Structure

```
BillSense/
├── app.py                             # Main Streamlit application with 5 interactive tabs
├── requirements.txt                   # Dependency definitions
├── README.md                          # Master documentation, setup guide & feature catalog
├── PROGRESS_TRACKER.md                # Component verification & status log
├── Keys.txt                           # Optional API key storage (ignored by Git)
├── NiSource_AI_Ideathon_proposals.md  # Original 7-concept ideathon proposal document
└── src/
    ├── __init__.py                    # Module namespace definition
    ├── config.py                      # NiSource brand colors, rate tariffs, FPL & SMI data
    ├── weather_service.py             # Open-Meteo live API + scenario temperature generator
    ├── data_generator.py              # Customer roster, building thermal model & AMI telemetry
    ├── forecaster.py                  # Mid-cycle bill shock projection & proactive alert payloads
    ├── assistance_engine.py           # Statutory assistance screener & 1-click enrollment engine
    ├── copilot.py                     # Multi-backend conversational AI copilot
    └── ui_components.py               # Plotly dual-axis, waterfall, and budget charts
```

---

## 🎙️ 3-Minute Live Ideathon Pitch Script (For Judges)

### Minute 1: The Problem & Mid-Cycle Shock Alert
- *"Judges, during severe winter cold snaps or summer heatwaves, utility customers typically discover shocking $200–$400 bills 30 days after the fact when their statement arrives. This latency causes frantic call center surges, high customer frustration, and avoidable shutoffs."*
- **Action:** Open **Tab 1: Customer Overview & Shock Alert**.
- **Demonstration:** Select **Marcus Vance in Gary, Indiana**. Point out the **Severe Shock Warning Banner**: projected bill is **$329.99 (+32% over $249 normal baseline)** at **Day 16 of 30**. Show how BillSense automatically triggered proactive SMS, Email, and Push alerts 14 days before the cycle closes, attributing 88% of the spike to sub-zero temperatures.

### Minute 2: Visual Transparency & Diurnal Leak Check
- **Action:** Switch to **Tab 2: Visual Bill Decomposition**.
- **Demonstration:** Show the dual-axis Plotly chart. Toggle the **Meter Stream Switcher** between Natural Gas and Electric. Point out how gas consumption spikes identically with the red temperature line dropping below $32^\circ\text{F}$.
- **Action:** Switch to **Tab 3: Conversational Copilot**. Click the chip: *"Did my meter break or is there a gas leak?"*
- **Demonstration:** Show how BillSense verifies hourly diurnal telemetry: overnight consumption drops to baseload (0.02 therms/hr), disproving a leak and reassuring the customer with verified facts.

### Minute 3: 1-Click Statutory Relief & Executive ROI
- **Action:** Switch to **Tab 4: Assistance & Budget Enrollment**.
- **Demonstration:** Point out the pre-screened statutory programs. Marcus Vance automatically qualifies for the **Indiana EAP grant ($450)** and the **NIPSCO Budget Plan ($138/mo)**. Click **Enroll in Budget Plan (1-Click)** $\rightarrow$ confetti and instant verified confirmation certificate (`NS-NIP-2026-XXXXXX`) with active shutoff hold.
- **Action:** Switch to **Tab 5: Executive Operations Hub**.
- **Demonstration:** Conclude with the enterprise impact: *"Across 1.42 million meters, BillSense deflects over 32% of high-bill calls, saving NiSource more than $435,000 in seasonal call center costs while transforming customer anxiety into trust."*

---

## 📝 Application Evolution & Changelog Tracker

This section serves as the single source of truth for tracking updates, new features, and technical enhancements as the application evolves.

| Version | Date | Target Components | Description of Updates |
| :---: | :---: | :--- | :--- |
| **v1.0.0** | Initial Release | `src/`, `app.py` | Complete base implementation: 3-month AMI generation, Day 16 forecaster, assistance screener, Smart Built-in Copilot, and 5-tab Streamlit UI. |
| **v1.1.0** | Core Enhancement | `src/data_generator.py`, `src/forecaster.py`, `app.py` | **Dual-Meter Architecture Integration:** Added distinct Gas (`GMTR-IN-...`) and Electric (`EMTR-IN-...`) physical meters and separate service agreements for NIPSCO; single-meter for Columbia Gas. |
| **v1.2.0** | Visualization | `src/ui_components.py` | **Interactive Meter Stream Switcher:** Pure Gas Therms/CCF vs. Temp with $32^\circ\text{F}$ freeze threshold, pure Electric kWh vs. Temp with $85^\circ\text{F}$ line, and stacked cost view. |
| **v1.3.0** | Setup & Portability | `requirements.txt`, `README.md` | **Cross-Platform Compatibility:** Added complete setup and deployment documentation; verified headless execution via `python -m streamlit run app.py`. |
| **v1.4.0** | UI / Brand Alignment | `app.py` | **NIPSCO Official Portal Layout Integration:** Implemented official NIPSCO web portal design including top utility emergency hotline bar, branded navigation header with official Azure logo, breadcrumb trail, authenticated customer summary banner, tab styling, and official 4-column corporate footer. |
| **v1.4.1** | UI Polish & Theme Lock | `app.py` | **Tab Indicator Refinement & Dark Mode Contrast Lock:** Removed Streamlit default orange highlight bar across all main and simulated communication tabs (leaving only the clean NIPSCO blue indicator line); locked text colors against dark-mode inverting so dynamic customer figures, metrics, and cards remain crisp and readable in all themes. |
| **v1.4.2** | UI / Theme Lock & Contrast Fix | `.streamlit/config.toml`, `app.py`, `README.md` | **Strict Light Theme Enforcement & High-Contrast Visibility Fix:** Permanently locked the application to Light Theme by configuring `.streamlit/config.toml` (`base="light"`) and hiding the Streamlit hamburger menu (`#MainMenu`), settings theme switcher, and toolbar. Resolved visibility issues: replaced overly broad markdown typography overrides with scoped rules, added dedicated `.official-nipsco-badge` (crisp white text on NIPSCO blue), and overhauled `.nipsco-portal-footer` with high-contrast text, yellow/blue emergency hotline badges, and sky-blue links. |
| **v1.5.0** | Page Integration & UX | `app.py`, `README.md` | **Integrated Header Account Switcher, Modal Synthesis Dialog & Discrete Weather Switcher:** Integrated customer profile switching directly into the official portal header navigation bar matching the user account pill. Added `"➕ Synthesize Custom Profile..."` directly into the dropdown list, which opens a native modal dialog popup (`@st.dialog`) to synthesize bespoke customer profiles. Embedded a discrete weather simulation popover into the breadcrumbs bar for quick switching between Arctic Freeze, Heatwave, Mild Baseline, and Live Weather Feed. Defaulted sidebar to collapsed state for an immersive, authentic utility portal experience. |
| **v1.5.1** | UI Contrast & Visual Upgrades | `app.py`, `src/ui_components.py`, `README.md` | **High-Contrast Input Boxes, Stacked "Pop-Up" Dropdowns & Executive Plotly Visual Enhancements:**<br>1. **Input Box & Text Contrast Lock:** Fixed text visibility in Tab 3 (Conversational Copilot) and Tab 4 (Assistance Programs) by explicitly styling `stChatInput`, textareas, inputs, disabled buttons, and `.program-code-tag` spans with high-contrast `#0F172A` / `#004B87` on `#FFFFFF` / `#EFF6FF`.<br>2. **Stacked Dropdowns with Elevated "Pop-Up" Styling:** Relocated the Weather Simulation dropdown directly beneath the Customer Profile dropdown in matching right-hand columns, styled with 3D drop-shadows, 22px pill geometry, `#0072CE` accent borders, and subtle hover lift.<br>3. **Plotly Visual Overhaul:** Enhanced all charts with smooth spline curve interpolation for outdoor temperature, shaded sub-freezing ($<32^\circ\text{F}$) and cooling alert ($>85^\circ\text{F}$) horizontal danger bands, mid-cycle day 16 horizon divider lines, bold percentage variance badges on the waterfall decomposition, area benchmark reference lines with neighbor deltas, and sleek modern dark floating hover cards. |
| **v1.5.2** | Bug Fixes & UX Polish | `app.py`, `README.md` | **Columbia Gas Topbar & Logo Fix, Embedded Temperature Weather Selector, Rounded Copilot Chips & Elevated Chat Box:**<br>1. **Button & Chip Text Contrast Fix:** Resolved button inner-paragraph CSS inheritance bug by forcing white text on navy action buttons; converted Copilot prompt suggestions into high-contrast ice-blue interactive pills with bold navy text and upward hover lift.<br>2. **Modern Elevated Chat Input Box:** Redesigned `stChatInput` with 28px rounded pill borders, glowing focus ring, crisp placeholder, and a circular navy send button with bright white vector icon.<br>3. **Weather Simulation Relocated into Temperature Box:** Embedded the climate scenario selector directly inside the Temperature metric card as a clickable popover badge (`❄️ Scenario Active... ▾`), matching utility design and cleaning up the breadcrumbs trail.<br>4. **Columbia Gas Top Ribbon & Logo Fix:** Resolved the HTML code block rendering bug on Columbia Gas accounts caused by Markdown indentation; added official vector SVG flame branding and localized emergency links for Ohio territory.<br>5. **Header Navigation Streamlining:** Pruned `Usage & AMI Meters` and `Assistance & Rebates` from the top header navigation, ensuring all 4 core links fit cleanly on a single row without wrapping. |

*(When adding new features or modifying application behavior, please append new entries to the table above.)*

---

## 📄 License & Attribution
Developed for the **NiSource & TCS AI Ideathon**. Designed specifically for NiSource operating companies (**Columbia Gas of Ohio** and **NIPSCO**). All rights reserved.
