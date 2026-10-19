# Apex Customer Intelligence Suite – Multi-Concept Integration Roadmap

**Target Event:** Energy AI Ideathon  
**Operating Companies:** Apex Power & Gas (Dual-Fuel) & Columbia Gas (Central/Northern Ohio)  
**Document Status:** Active Implementation Blueprint  
**Architecture Principle:** Strict Non-Invasive Extensibility (Zero Modification to Concept 3 Code)

---

## 1. Executive Vision & Strategic Alignment

Having successfully built and verified **Concept 3: Apex BillSense™** (Proactive Bill Shock & Energy Assistance Copilot), the platform is expanding to encompass **Concepts 4, 5, 6, and 7** from `AI_Ideathon_proposals.md`. 

These five concepts naturally coalesce into a unified **Apex 360 Customer Intelligence & Safety Platform**:

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│              Apex 360 Customer Intelligence & Safety Platform               │
├─────────────────┬──────────────────┬─────────────────┬───────────────┬──────────┤
│    Concept 3    │    Concept 4     │    Concept 5    │   Concept 6   │Concept 7 │
│    BillSense    │  AccountHealth   │  AccountShield  │ SmartConnect  │HomePulse │
│ (Proactive Bill │ (Delinquency &   │ (Cyber Security │(Moving Safety │ (Continuous│
│ Shock & Relief) │  Payment Cures)  │ & ScamBuster)   │ & Field Tech) │Flow & OCR│
└─────────────────┴──────────────────┴─────────────────┴───────────────┴──────────┘
```

### Core Architecture Guarantee: Non-Invasive Zero Modification
1. **Preservation of Concept 3:** Existing files (`app.py`, `src/assistance_engine.py`, `src/config.py`, `src/copilot.py`, `src/data_generator.py`, `src/forecaster.py`, `src/ui_components.py`, `src/weather_service.py`) will **remain 100% untouched**.
2. **Independent Execution:** Running `streamlit run app.py` will continue to run the standalone Concept 3 application at all times without deviation.
3. **Modular Subsystems:** Concepts 4–7 will be built as independent modules within `src/`, exposing clean rendering and calculation hooks.
4. **Unified Platform Suite (`energy_suite.py`):** A master portal application that wraps all concepts into an authentic Apex Power & Gas/Columbia Gas enterprise header with shared persona state, responsive sub-navigation, and live theme locking.

---

## 2. Scope & Technical Specifications for Concepts 4 – 7

### Concept 4: Apex AccountHealth & Financial Guardian
* **Business Pillar:** Collections, Delinquency Mitigation, Bad Debt Reduction & Shutoff Prevention.
* **Target Personas:** Marcus Vance (Apex Power & Gas – past due $148.20, disconnect risk), Elena Rodriguez (Columbia Gas – past due $89.50).
* **Deliverable Module:** `src/account_health.py`
* **Functional Scope:**
  - **Account Health Score Engine (0–100):** Weighted multi-factor algorithm factoring arrears balance, past-due aging, payment reliability history, and budget billing drift balance.
  - **Visual Status Gauge:** Responsive Plotly/SVG radial gauge segmented into:
    - *Optimal* (85–100, Green)
    - *Attention Needed* (60–84, Amber)
    - *At Risk of Service Disruption* (<60, Red)
  - **Autonomous "No-Shame" Payment Cure Agent:** Dynamic generator presenting 3 pre-approved self-cure solutions:
    - *Plan A (Installment Spread):* Pay initial down payment (e.g. $50), distribute remaining balance over the next 3 billing cycles.
    - *Plan B (Grace Period):* Automated 14-day payday extension with 100% late fee waiver.
    - *Plan C (Emergency Moratorium/Relief):* Direct statutory hold linked to Indiana/Ohio low-income relief (PIPP/EAP) with 30-day disconnect hold.
  - **Interactive State Animation:** Executing a plan dynamically animates the gauge from 58 (At Risk) $\rightarrow$ 88 (Good Standing), generating a downloadable Disconnection Notice Cancellation Certificate.
  - **Budget Billing Drift Predictor:** Dual-line visualizer showing actual consumption vs. budget payments, with a 1-click slider to recalibrate monthly installments before annual settlement month shock.

---

### Concept 5: Apex AccountShield & ScamBuster
* **Business Pillar:** Cyber Security, Zero-Trust Identity & Utility Impersonation Defense.
* **Target Personas:** Sarah Jenkins (Columbia Gas), Marcus Vance (Apex Power & Gas), and simulated vulnerable elderly customer archetypes.
* **Deliverable Module:** `src/account_shield.py`
* **Functional Scope:**
  - **Live Account Activity & Audit Feed:** Chronological security timeline detailing account modifications (e.g., ACH direct debit banking changes, paperless email redirection, authorized contact edits, password resets).
  - **Geo-IP Anomaly Tagging:** Visual alert badges identifying abnormal IP locations (e.g., *"Direct debit bank changed from Dallas, TX – unrecognized IP 198.51.100.44"*).
  - **"Not Me – 1-Click Rollback":** Instant security webhook simulation that freezes unauthorized modifications, rolls banking credentials back to verified defaults (e.g., Chase ending in ...4102), and issues a one-time verification security PIN.
  - **GenAI ScamBuster Verification Copilot:** An interactive portal where customers paste suspicious SMS messages, upload email body text, or describe high-pressure calls:
    - Pre-seeded test chips: Urgent 45-min Zelle shutoff threat, overpayment refund phishing link, legitimate Apex Energy service reminder.
    - Multi-factor verification engine checking:
      1. Legitimate Apex Energy balance records (customer actually owes $0.00 or is current).
      2. Regulatory compliance rules (Apex Energy NEVER demands Zelle, Venmo, CashApp, or GreenDot prepaid cards).
      3. Official disconnect protocol timing rules (statutory 14-day notice required by law).
    - Big Red Shield vs. Green Shield verdict report with instant call-center report button.

---

### Concept 6: Apex SmartConnect & Moving Concierge
* **Business Pillar:** Customer Onboarding, Turn-On Safety, Field Logistics & Truck Roll Efficiency.
* **Target Personas:** New Resident Moving to Columbus, OH (Columbia Gas) or Gary, IN (Apex Power & Gas).
* **Deliverable Module:** `src/moving_concierge.py`
* **Functional Scope:**
  - **5-Stage Visual Service Activation Stepper:**
    $$\text{Stage 1: Submitted} \longrightarrow \text{Stage 2: ID Verified} \longrightarrow \mathbf{\text{Stage 3: Inspection Scheduled (Active)}} \longrightarrow \text{Stage 4: Tech En-Route} \longrightarrow \text{Stage 5: Gas Certified}$$
  - **Interactive In-Home Gas Relight Safety Checklist:** Enforces mandatory utility safety prerequisites to prevent wasted truck rolls ($150 dry runs):
    - [x] Adult age 18+ present inside home during the service window.
    - [x] Domestic pets secured in a closed room.
    - [!] Clear 3-foot unobstructed path to basement furnace and water heater.
    - Simulated photo verification of furnace access with AI clearance confirmation.
    - Visual readiness progress bar: "85% Ready for Technician".
  - **Live Technician Tracking & Dynamic Route Reschedule:**
    - Simulated territory map showing "Dave (Columbia Gas Service Technician)" 2 stops away with an updated 20-minute arrival ETA.
    - Dynamic slot swap: If customer's moving truck is delayed, 1-click option to swap afternoon slots with a nearby neighbor on the technician's route without calling customer service.

---

### Concept 7: Apex HomePulse – Continuous Safety Anomaly & Infrastructure Hub
* **Business Pillar:** Asset Safety, Life Safety Leak Detection & Neighborhood Infrastructure Transparency.
* **Target Personas:** All residential smart-meter accounts across Apex Power & Gas and Columbia Gas.
* **Deliverable Module:** `src/home_pulse.py`
* **Functional Scope:**
  - **Continuous Gas Flow Safety Anomaly Detector:**
    - Ingests hourly AMI telemetry to flag abnormal continuous burn (e.g., 22 consecutive hours of non-zero flow without normal cyclical furnace shutoff, indicating a stuck water heater relief valve or interior piping micro-leak).
    - Comparative Plotly telemetry visualization: Normal cyclic diurnal pulse vs. continuous abnormal flatline flow.
  - **Guided Emergency Safety Diagnostic Flow:**
    - High-urgency triage: *"Do you smell natural gas (sulfur / rotten egg odor)?"*
    - **IF YES (Emergency Protocol):** Full-screen red evacuation alert, guidance not to operate light switches or phones inside, direct 1-tap call to 24/7 gas emergency hotlines (1-800-634-3524 / 1-800-344-4077), and automatic priority field dispatch.
    - **IF NO (Appliance Malfunction Protocol):** Step-by-step diagnostic checklist for runaway space heaters or leaking water heater tanks with 1-click priority technician dispatch.
  - **Neighborhood Pipeline Work Transparency Radar:**
    - Interactive map showing active and planned Columbia Gas / Apex Power & Gas gas main replacement and modernization projects within a 1-mile radius.
    - Details: Project scope, contractor, schedule, and confirmation of zero customer service interruption to reduce community panic calls.
  - **AI Computer Vision Meter Dial OCR Self-Read:**
    - Simulated meter dial photo upload/selector with 4-dial and 5-dial index displays.
    - Synthetic computer vision transcription of dial positions (e.g., `0 4 8 2 1 MCF`).
    - Validation engine verifying that customer reading falls within expected cycle consumption bounds to instantly release estimated billing holds.

---

## 3. Technical Architecture & Integration Design

```mermaid
flowchart TD
    subgraph DataLayer["Data & Configuration Layer (Read-Only / Extended)"]
        CG["src/config.py (Territories & Colors)"]
        DG["src/data_generator.py (AMI Telemetry & Archetypes)"]
        WS["src/weather_service.py (Meteorological Scenarios)"]
        SS["src/suite_shared.py (New Shared State & Mock Feeds)"]
    end

    subgraph Concept3["Concept 3: Apex BillSense (Existing Code - UNTOUCHED)"]
        C3_Forecaster["src/forecaster.py"]
        C3_Assistance["src/assistance_engine.py"]
        C3_Copilot["src/copilot.py"]
        C3_UI["src/ui_components.py"]
        C3_App["app.py (Standalone Concept 3 Runner)"]
    end

    subgraph NewConcepts["Concepts 4 - 7 (Modular Extension Modules)"]
        C4["src/account_health.py (Concept 4: AccountHealth)"]
        C5["src/account_shield.py (Concept 5: AccountShield)"]
        C6["src/moving_concierge.py (Concept 6: SmartConnect)"]
        C7["src/home_pulse.py (Concept 7: HomePulse Safety)"]
    end

    subgraph UnifiedRunner["Unified Platform Entrypoint"]
        Suite["energy_suite.py (Master Apex 360 Customer Suite)"]
    end

    DataLayer --> Concept3
    DataLayer --> NewConcepts
    Concept3 -.->|Pure Import or Standalone| C3_App
    Concept3 -->|Render Delegate| Suite
    NewConcepts -->|Render Delegate| Suite
```

### Shared State & Persona Synchronization (`src/suite_shared.py`)
To ensure seamless multi-concept coherence:
- When a customer profile (e.g., Marcus Vance) is selected in the global navbar, all concepts dynamically sync to that customer:
  - **Concept 3:** Forecasts his Arctic polar vortex bill shock ($215 vs. $135).
  - **Concept 4:** Evaluates his $148.20 past-due balance, triggering Health Score 58 (At Risk) and cure plans.
  - **Concept 5:** Populates his authentic security log (bank account and contact history).
  - **Concept 6:** Pre-configures his service territory moving parameters.
  - **Concept 7:** Runs continuous flow diagnostics over his hourly smart meter feed.

---

## 4. Phased Implementation Roadmap

### Phase 1: Shared State & Foundation Layer
- [x] Create `src/suite_shared.py` providing shared data feeds, mock event logs, moving milestones, and leak telemetry.
- [x] Ensure full backwards compatibility; verify `streamlit run app.py` continues to execute with zero warnings.
- [x] Verified unit imports & data generators across Apex Power & Gas and Columbia Gas archetypes.

### Phase 2: Concept 4 – AccountHealth & Financial Guardian
- [x] Build `src/account_health.py`:
  - [x] Implement Account Health Scoring algorithm (0–100).
  - [x] Render Account Health Radial Gauge using Plotly.
  - [x] Implement Autonomous Payment Cure Generator (Plans A, B, C).
  - [x] Implement 1-click cure execution with animated score recovery ($58 \rightarrow 88$).
  - [x] Build Budget Billing Drift Visualizer with interactive recalibration slider.
- [x] Test with Marcus Vance ($148.20 past due) and Sarah Jenkins ($0.00 past due) – Verified via unit tests.

### Phase 3: Concept 5 – AccountShield & ScamBuster
- [x] Build `src/account_shield.py`:
  - [x] Implement Real-Time Account Security Timeline with Geo-IP detection tags.
  - [x] Implement "Not Me – 1-Click Rollback" action with modal security hold confirmation.
  - [x] Build GenAI ScamBuster verification engine with pre-seeded demo prompt chips.
  - [x] Render High-Contrast Confirmed Scam Shield vs. Legitimate Utility Notice UI.
- [x] Test with simulated scam text and authentic billing query – Verified via scratch/test_phase3.py.
- [x] Integrated into main application portal `app.py` as Tab 6.

### Phase 4: Concept 6 – SmartConnect & Moving Concierge
- [x] Build `src/moving_concierge.py`:
  - [x] Implement 5-Stage Service Activation Visual Stepper.
  - [x] Implement Interactive In-Home Gas Relight Safety Checklist (18+ adult, pets, furnace clearance).
  - [x] Add simulated photo inspection uploader for furnace clearance.
  - [x] Render Live Technician ETA Tracking Map with dynamic route slot reschedule/swap.
- [x] Test move-in flow for Columbus, OH and Gary, IN territories – Verified via scratch/test_phase4.py.
- [x] Integrated into main application portal `app.py` as Tab 7.

### Phase 5: Concept 7 – HomePulse Continuous Safety Hub
- [x] Build `src/home_pulse.py`:
  - [x] Implement Continuous Gas Flow Detection Engine over hourly AMI data (22-hr anomaly).
  - [x] Render comparative Plotly chart: Normal Diurnal Pulse vs. Continuous Flatline Leak.
  - [x] Build Guided Emergency Safety Diagnostic Flow (Gas odor vs. Appliance check).
  - [x] Implement Neighborhood Pipeline Work Transparency Radar map.
  - [x] Build AI Computer Vision Meter Dial OCR Self-Read simulator with index validation.
- [x] Test emergency dispatch escalation and dial OCR bounds verification – Verified via tests/test_all_concepts.py.
- [x] Integrated into main application portal `app.py` as Tab 8.

### Phase 6: Unified Platform Suite & Final Validation
- [x] Build `energy_suite.py` unifying Concepts 3, 4, 5, 6, and 7:
  - [x] Unified executive header with Apex Energy / Apex Power & Gas / Columbia Gas branding.
  - [x] Global customer account switcher and weather scenario synchronization.
  - [x] Clean multi-concept navigation bar with instant responsiveness.
  - [x] Strict light theme lock, WCAG contrast compliance, and mobile responsive containers.
  - [x] Executive 360 platform summary and master ideathon ROI matrix.
- [x] Created automated integration test script (`tests/test_all_concepts.py`) with 5/5 concept stages passing.
- [x] Updated `PROGRESS_TRACKER.md` to reflect full 5-concept completion status.

---

## 5. Verification & Testing Protocol

| Verification Stage | Scope | Success Criteria |
| :--- | :--- | :--- |
| **Concept 3 Regression Check** | `app.py` & existing `src/` modules | Zero syntax errors, zero regressions, all 10 base modules from `PROGRESS_TRACKER.md` pass 100%. |
| **Module Compilation** | All new `src/*.py` modules | Clean compilation via `python -m compileall .` (Exit Code 0). |
| **Persona State Uniformity** | Cross-concept state switching | Switching to Marcus Vance updates all 5 concept views consistently. |
| **Interactive Event Triggers** | Buttons, sliders, modals, forms | 1-Click Payment Cure, 1-Click Rollback, Reschedule Swap, and Emergency Dispatch update session state cleanly. |
| **Dual-Server Operational Test** | Both entrypoints | Both `streamlit run app.py` and `streamlit run energy_suite.py` run concurrently without port or resource contention. |

---

*(This document serves as the master tracking specification for the multi-concept integration. It will be updated iteratively as phases are completed.)*
