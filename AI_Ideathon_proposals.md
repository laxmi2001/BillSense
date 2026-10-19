# Energy AI Ideathon: Proposal & Prototype Blueprint
**Prepared for:** Energy AI Ideathon  
**Target Operating Companies:** Columbia Gas (Gas Distribution) & Apex Power & Gas (Electric & Gas)  
**Document Version:** 2.0  

---

## Executive Summary

Utility companies operate in a capital-intensive, highly regulated, and safety-critical environment. For an AI Ideathon, winning concepts must balance **tangible business impact** (safety, reliability, operating efficiency, customer affordability, and transparency) with a **compelling, working functional prototype** that can be demonstrated live to judges in 3–5 minutes.

This document details **seven production-viable AI concepts** designed for Apex Energy's operating environment, spanning field operations, pipeline integrity, proactive billing, customer account health, fraud security, moving logistics, and neighborhood safety. Each concept is equipped with business justifications, technical architectures, and step-by-step prototype implementation recipes.

---

## Concept 1: Apex FieldSense – Multimodal Field Operations & Safety Copilot

> **Tagline:** *"Giving every field technician 30 years of utility tribal knowledge and real-time safety compliance in their pocket."*

### 1. Business Problem
* **The "Silver Tsunami":** An estimated 30–40% of utility craft technicians and field engineers are approaching retirement over the next 5–10 years. Decades of tribal knowledge regarding legacy equipment variations, regulator stations, and vintage pipe materials are leaving the workforce.
* **Complex Safety & Compliance Rules:** Technicians must strictly follow OSHA, PHMSA, and Utility-specific Standard Operating Procedures (SOPs). Flipping through 500-page paper binders or complex PDF intranets on laptops while wearing heavy PPE in freezing winter weather leads to procedural errors, delayed job completion, or safety incidents.

### 2. Proposed AI Solution
A mobile-optimized **Multimodal Field Assistant** that combines Computer Vision with Retrieval-Augmented Generation (RAG):
* **Vision-Based Equipment Inspection:** The technician snaps a photo of a gas meter manifold, pressure regulator, or electric transformer. The multimodal AI identifies the make/model, detects visible physical defects (corrosion, improper valve alignments, clearance violations), and verifies installation standards.
* **Context-Aware SOP RAG:** The technician speaks or types questions naturally (e.g., *"What is the minimum clearance distance from this regulator relief vent to an ignition source?"* or *"Walk me through the purge procedure for this service line."*). The AI answers instantly with exact citations and diagrams from utility manuals.
* **Automated Field Work Order Summary:** The AI transcribes the technician's observations and photo evidence, generating a standardized work order completion summary ready to push to IBM Maximo or SAP Work Manager.

### 3. Business Impact & ROI
* **Safety:** Drastically reduces SOP non-compliance and hazardous mistakes on pressurized gas assets.
* **Productivity:** Reduces average job completion time by 15–20 minutes per work order by eliminating manual search time.
* **Workforce Enablement:** Accelerates onboarding and field certification for apprentice technicians by up to 50%.

### 4. Technical Architecture
```
[Technician Photo / Audio Input]
             │
             ▼
   [Streamlit / Web UI]
             │
   ┌─────────┴────────────────────────┐
   ▼                                  ▼
[Vision Analysis]           [Vector Database (Chroma/FAISS)]
(Gemini 1.5 / GPT-4o)        Index of Apex Gas & Electric SOPs
   │                                  │
   └─────────┬────────────────────────┘
             ▼
[Safety Reasoning & Synthesis Agent]
             │
   ┌─────────┴────────────────────────┐
   ▼                                  ▼
[Visual Defect Annotation]  [Cited SOP Steps & Maximo Work Order Summary]
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Camera upload simulator with 3 pre-loaded test images:
  * *Image A:* Compliant gas meter installation.
  * *Image B:* Gas meter with an improper clearance violation (e.g., regulator vent too close to an electric meter/window).
  * *Image C:* Pad-mounted electric transformer with physical damage/corrosion.
* **Screen 2:** Live Multimodal Inspection:
  * When Image B is submitted, the AI highlights the clearance violation, quotes Gas Operating Standards Section 4.2, and alerts the tech.
* **Screen 3:** Audio/Text Q&A:
  * Tech asks: *"What are the mandatory PPE requirements before adjusting this regulator spring?"* AI provides immediate bullet-point guidance.
* **Screen 4:** Export Button:
  * Generates a one-click PDF/JSON inspection report ready for work order closure.

---

## Concept 2: DigSafe AI – 811 Excavation Strike Risk Prediction & Automated Triage

> **Tagline:** *"Predicting and preventing pipeline strikes before the excavator bucket ever touches the ground."*

### 1. Business Problem
* **Third-Party Excavation Damage:** Contractors, municipal crews, and homeowners hitting underground gas distribution lines represent one of the single largest causes of gas leaks, fire hazards, and emergency service disruptions across Columbia Gas service territories (Ohio, Pennsylvania, Virginia, Kentucky, Maryland).
* **Information Overload:** Utilities receive tens of thousands of "811 Call Before You Dig" locate tickets per month. Dispatching human locators or safety inspectors to oversee every single dig is cost-prohibitive, while relying purely on manual ticket reviews risks missing high-consequence excavation hazards.

### 2. Proposed AI Solution
An **Intelligent Damage Prevention & Dispatch Engine**:
* **Predictive Risk Scoring:** An ML + NLP model analyzes incoming 811 ticket text and tabular attributes in real time. It calculates a **Dig Risk Index (0–100)** by cross-referencing excavator profile, pipeline infrastructure GIS data (pressure, material, age), and environmental/spatial factors.
* **Automated Triage & Inspector Routing:** High-risk excavations (score > 75) trigger automated high-priority site visit requests for damage prevention inspectors, while routine low-risk tickets are auto-cleared.

### 3. Business Impact & ROI
* **Public & Pipeline Safety:** Decreases third-party gas line strikes by an estimated 20–30%.
* **Cost Avoidance:** Prevents multimillion-dollar emergency repair operations, commodity loss (unaccounted-for gas), and regulatory penalties.
* **Resource Optimization:** Directs utility locators and safety personnel to the 10% of dig sites that account for 80% of actual strike incidents.

### 4. Technical Architecture
```
[Incoming 811 Ticket Stream (JSON/CSV)]
                 │
                 ▼
     [Feature Engineering & NLP]
 (Parse excavator text, equipment, depth)
                 │
                 ▼
  [Risk Scoring Model (XGBoost / ML)]
        + [GIS Spatial Overlay]
 (Asset pressure, pipe vintage, school proximity)
                 │
                 ▼
    [Interactive Operations Map]
 (Leaflet / Folium Color-Coded Heatmap)
                 │
                 ▼
  [GenAI Inspector Dispatch Assistant]
 (Summarizes key risk drivers & issues contractor alert)
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Executive KPI banner: *"Total 811 Tickets Today: 1,420 | High-Risk Flagged: 38 | Auto-Cleared: 1,180 | Interventions Dispatched: 14"*.
* **Screen 2:** Live Interactive GIS Map (e.g., Columbus, OH or Gary, IN):
  * Pins color-coded: Green (Low Risk), Amber (Medium Risk), Red (Critical Risk).
* **Screen 3:** Deep Dive Drawer (Click on a Red Pin):
  * Shows ticket details: Excavator = "Tri-State Trenching", Activity = "Directional Boring 10ft deep".
  * AI Risk Breakdown: *"Score: 92/100. Critical Factor: Heavy directional drilling planned within 15 feet of an 8-inch high-pressure steel transmission main near an elementary school. Excavator has 2 recorded strike warnings in past 18 months."*
* **Screen 4:** Action Trigger:
  * Button to "Dispatch Priority Locator & Send Automated Safety Warning to Contractor".

---

## Concept 3: Apex BillSense – Proactive Bill Shock & Energy Assistance Copilot

> **Tagline:** *"Transforming the utility-customer relationship from reactive billing complaints into proactive, compassionate energy guidance."*

### 1. Business Problem
* **Seasonal Bill Shock:** Severe polar vortex events in winter or prolonged heatwaves in summer lead to dramatic, unexpected spikes in natural gas heating and electric air conditioning bills.
* **Customer Friction & Call Center Strain:** Customers typically discover high bills 30 days after the fact when opening their statement, resulting in long call center wait times, high customer frustration, and payment defaults.
* **Low Program Adoption:** Many low-to-moderate-income customers qualify for state and federal assistance programs (e.g., LIHEAP, PIPP Plus, weatherization grants) but fail to navigate complex enrollment hurdles.

### 2. Proposed AI Solution
A **Smart Meter (AMI) Intelligence & Proactive Customer Care Agent**:
* **Mid-Cycle Bill Shock Forecaster:** Runs lightweight anomaly detection over hourly smart meter telemetry combined with local weather data (Heating/Cooling Degree Days). When a customer's projected bill exceeds their historical baseline by >25%, it flags the account *before the billing cycle closes*.
* **Proactive Multichannel Alert:** Sends a plain-English notification explaining the weather driver and offering immediate mitigation actions.
* **Conversational Bill Explainer & Aid Navigator:** An interactive GenAI portal where the customer can ask questions like *"Why is my bill higher this month?"* The agent provides an itemized variance breakdown and automatically pre-screens for assistance programs.

### 3. Business Impact & ROI
* **Customer Satisfaction:** Significantly improves J.D. Power Customer Satisfaction ratings by eliminating unexpected billing surprises.
* **Call Deflection:** Deflects up to 25–35% of high-bill inquiry calls, saving tens of thousands of customer support hours during peak weather seasons.
* **Arrearage Reduction:** Improves on-time collection and connects vulnerable customers to energy assistance funds early.

### 4. Technical Architecture
```
[Hourly AMI Smart Meter Data + Weather API]
                    │
                    ▼
      [Time-Series Anomaly Engine]
 (Compares projected cycle cost vs. baseline)
                    │
                    ▼
     [Proactive Notification Trigger]
 (Flags high-bill variance > 25% mid-cycle)
                    │
                    ▼
      [Customer Experience Portal]
  (Plotly Interactive Consumption Graphs)
                    │
                    ▼
   [Generative AI Assistance Copilot]
  (Explains bill drivers & screens for LIHEAP/PIPP)
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Customer Overview:
  * Select customer persona: e.g., "Residential Gas Customer – Gary, Indiana".
  * Shows historical monthly bill trends and an alert banner: *"Projected Bill: $215 (Normal: $135) — ⚠️ 59% Higher Due to Arctic Freeze"*.
* **Screen 2:** Visual Bill Decomposition:
  * Dynamic Plotly chart showing daily consumption overlaid with outdoor temperature, clearly demonstrating that usage spiked precisely during sub-zero days.
* **Screen 3:** Conversational AI Widget:
  * Customer chats: *"Why is my bill so high? Did my meter break?"*
  * AI responds warmly: *"Your meter is operating normally. Over the weekend of Jan 15-18, temperatures dropped to 4°F, causing heating systems across the service region to run 65% longer to maintain indoor comfort..."*
* **Screen 4:** One-Click Assistance Enrollment:
  * AI checks eligibility: *"Based on your household profile, you qualify for Apex Budget Plan and Indiana EAP (Energy Assistance Program). Would you like to spread payments over 12 months with one click?"*

---

## Concept 4: Apex AccountHealth & Financial Guardian

> **Tagline:** *"Transforming delinquent collections into compassionate, self-service financial empowerment and shutoff prevention."*

### 1. Business Problem
* **Fear & Avoidance Around Missed Payments:** When residential customers miss a utility payment, shame and confusion often cause them to avoid contacting customer care until a formal **Notice of Disconnection** arrives.
* **High Operational Collection Costs:** Processing disconnection work orders, sending field techs to disconnect meters at the curb, and handling complex reconnects cost utilities millions annually.
* **Budget Billing True-Up Surprises:** Customers enrolled in equal payment budget plans are frequently blindsided by the annual "settlement month," where an unexpected balance deficit creates immediate financial hardship.

### 2. Proposed AI Solution
A dedicated **Account Health & Payment Recovery Portal**:
* **Real-Time Account Health Score (0–100):** Visual gauge clearly indicating whether the account is *Optimal (85-100)*, *Attention Needed (60-84)*, or *At Risk of Service Action (<60)*.
* **Autonomous "No-Shame" Payment Cure Agent:** When an account is overdue, the AI dynamically evaluates customer payment history and credit rules to offer pre-approved cure options without requiring a human representative:
  * Option 1: Split past-due balance across the next 3 billing cycles.
  * Option 2: Temporary 14-day grace extension with zero late fees.
  * Option 3: Instant switch to Budget Plan to normalize upcoming winter peaks.
* **Budget Billing Drift Predictor:** Continuously calculates cumulative consumption vs. monthly installment amounts, giving proactive mid-year alerts: *"Your annual budget plan is tracking $8/mo lower than actual usage; adjust now to avoid a $96 true-up in May."*

### 3. Business Impact & ROI
* **Shutoff Reduction:** Lowers residential shutoffs by 20–30% through early self-service payment arrangements.
* **Bad Debt Mitigation:** Reduces uncollectible accounts and accelerates recovery of overdue cash flows.
* **Call Center Deflection:** Eliminates up to 40% of collections and payment negotiation inbound calls.

### 4. Technical Architecture
```
[Customer Billing & Ledger DB (SAP/CIS)]
                   │
                   ▼
     [Account Health Engine]
  (Past-due age, payment history, true-up drift)
                   │
                   ▼
  [Customer AccountHealth Dashboard]
   - Health Gauge (0-100)
   - Account Status & Overdue Alerts
                   │
                   ▼
   [Autonomous Financial Copilot]
 (Evaluates utility credit rules & state guidelines)
                   │
                   ▼
 [Instant Self-Cure Action Generator]
 (Split payment, 14-day hold, budget recalibration)
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Account Dashboard with an prominent **Account Health Gauge showing 58/100 (At Risk)**.
  * Red Alert Banner: *"Missed Payment: $148.20 due on Oct 10. Service disruption scheduled in 12 days."*
* **Screen 2:** Interactive "Resolve My Account" Flow:
  * Customer clicks "Find a Solution". The AI displays 3 pre-calculated options based on company guidelines:
    * *Plan A: Pay $50 today, balance split over next 2 bills.*
    * *Plan B: Request 14-Day Payday Extension.*
    * *Plan C: Apply for Low-Income HEAP Emergency Relief.*
* **Screen 3:** Budget Billing Drift Visualizer:
  * Shows actual consumption vs. budget payments, with a 1-click slider to recalibrate monthly installments.
* **Screen 4:** 1-Click Execution:
  * Customer selects Plan A; account health gauge immediately animates from **58 (At Risk)** back to **88 (Good Standing)**, confirming that the disconnect work order has been cancelled.

---

## Concept 5: Apex AccountShield & ScamBuster

> **Tagline:** *"Zero-trust account integrity monitoring and real-time defense against aggressive utility impersonation fraud."*

### 1. Business Problem
* **Account Takeover & Unauthorized Changes:** Cyber fraud targeting utility accounts has surged. Unauthorized actors change direct deposit / ACH banking information, divert paperless billing email notifications, or alter service addresses.
* **Rampant Utility Impersonation Scams:** Scammers routinely call elderly and vulnerable Columbia Gas / Apex Power & Gas customers, claiming: *"Your gas will be shut off in 45 minutes unless you send $250 via Zelle, CashApp, or a prepaid Green Dot card."* Panic-stricken customers inundate call centers with frantic inquiries.

### 2. Proposed AI Solution
A transparent **Account Security Hub & Scam Verification Copilot**:
* **Live Account Activity & Change Feed:** A transparent, chronological audit trail showing every account change (e.g., *"Direct Debit Bank Account updated on Oct 11 from an unfamiliar IP address"*, *"Authorized Contact added: John Doe"*).
* **"Not Me – 1-Click Rollback":** If an unauthorized change is spotted, the customer clicks one button to immediately freeze the account, revert the change to previous settings, and trigger a security verification pin.
* **GenAI "ScamBuster" Verification Agent:** An interactive portal tool where customers can paste suspicious text messages, upload email screenshots, or describe phone calls. The AI cross-checks real Apex Energy billing databases and delivers an instant verdict:
  * *"🚨 FAKE ALERT: Apex Energy never accepts Zelle or prepaid cards. Your actual account balance is $0.00 and your service is in excellent standing."*

### 3. Business Impact & ROI
* **Customer Trust & Brand Protection:** Positions Apex Energy as an industry leader in customer cyber protection and digital trust.
* **Fraud Deflection:** Eliminates costly disputes and ACH bank reversal fees caused by compromised accounts.
* **Reduction in Emergency Call Surges:** Resolves scam verification inquiries via self-service in seconds rather than tying up emergency CSR agents.

### 4. Technical Architecture
```
[Account Audit Log & Security Events]
                  │
                  ▼
      [Change Anomaly Detector]
  (Geo-IP mismatch, rapid credential edits)
                  │
                  ▼
    [AccountShield Timeline UI]
 (Chronological list of updates + "Revert" button)
                  │
  ┌───────────────┴────────────────┐
  ▼                                ▼
[1-Click Rollback Webhook]  [GenAI ScamBuster Agent]
(Locks account & reverts)    (Cross-checks real balance/status)
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Account Activity Timeline:
  * Chronological cards showing: "Autopay Bank Account Changed", "Mailing Address Updated", "Profile Password Reset".
  * An alert badge next to the bank change: *"Changed from unfamiliar location: Dallas, TX"*.
* **Screen 2:** The "Not Me" Action:
  * User clicks "Not Me – Rollback". Modal instantly confirms: *"Bank account reverted to Chase ending in ...4102. Temporary security hold applied."*
* **Screen 3:** ScamBuster Interactive Input:
  * Demo user pastes a common scam text: *"Columbia Gas Urgent: Immediate shutoff scheduled today due to unpaid bill of $189. Call 800-555-0199 or pay via Zelle."*
* **Screen 4:** Instant AI Verification Result:
  * Big red shield: *"Confirmed Scam! Your actual Apex Energy balance is $0.00. No disconnection notice exists for your account. Apex Energy never demands instant payment via third-party transfer apps."*

---

## Concept 6: Apex SmartConnect & Moving Concierge

> **Tagline:** *"Eliminating the friction of moving with automated service transitions and real-time gas relight safety tracking."*

### 1. Business Problem
* **Friction in Moving / Service Transfers:** Moving is one of the highest-friction moments in the customer lifecycle. For natural gas service (Columbia Gas), initiating service often requires an **in-home safety inspection and appliance relighting appointment**.
* **Wasted Truck Rolls & Missed Appointments:** Over 15–20% of gas turn-on appointments fail because the resident wasn't home, an adult 18+ was not present, pets were not secured, or basement access was blocked. Every failed truck roll costs the utility $120–$180.
* **Landlord-Tenant Transition Headaches:** Moving between rented properties leads to confused bill responsibilities, overlapping accounts, and unrecorded meter reads.

### 2. Proposed AI Solution
A dedicated **Move-In / Move-Out Tracking & Safety Concierge**:
* **Visual Service Activation Stepper:** Similar to an order tracker (*Application Submitted ➔ Identity & Credit Verified ➔ Technician Appointment Booked ➔ Day-of-Service Live Tracking ➔ Gas Turned On & Certified*).
* **AI Move-In Readiness Checklist:** The agent guides the customer through customized prep items:
  * *"Columbia Gas Safety Rule: An adult age 18+ must be present inside the home."*
  * *"Basement water heater and furnace access must be clear of moving boxes."*
* **Real-Time Technician ETA & Smart Reschedule:** Provides an accurate 30-minute arrival window on appointment day with a live map. If the moving truck is delayed, the customer can click to swap appointment slots with another neighbor on the technician's route.

### 3. Business Impact & ROI
* **Elimination of "Dry Runs":** Lowers missed technician appointments by up to 40%, saving hundreds of thousands of dollars in wasted field crew hours.
* **Seamless Move-In Experience:** Increases first-contact resolution (FCR) for moving requests to over 90%.
* **Safety Assurance:** Ensures gas appliances are safely inspected and relit without customer attempts at hazardous DIY relighting.

### 4. Technical Architecture
```
[Start/Stop/Transfer Request (Web/Mobile)]
                    │
                    ▼
     [Moving Concierge Logic Engine]
 (Validates address, landlord status, gas meter state)
                    │
                    ▼
  [Field Appointment Optimizer (Click/SAP)]
 (Schedules safety inspection & appliance relight)
                    │
                    ▼
   [SmartConnect Visual Stepper UI]
    - Status tracker (5 milestone stages)
    - Interactive preparation checklist
    - Live technician ETA map & 1-click reschedule
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Move-In Dashboard:
  * Customer persona: "New Resident Moving to 742 Evergreen Terrace, Columbus, OH".
  * Visual stepper showing **Stage 3: Safety Inspection & Relight Scheduled for Friday, 10 AM - 12 PM**.
* **Screen 2:** Interactive Safety Checklist:
  * Interactive checklist showing: "[X] Adult 18+ present", "[X] Pets secured", "[!] Basement access to furnace clear (Upload photo to verify)".
* **Screen 3:** Live Technician Map:
  * Shows technician "Dave (Columbia Gas Service Tech)" 2 stops away with an updated 20-minute arrival ETA.
* **Screen 4:** Dynamic Reschedule Widget:
  * Customer clicks: *"My movers are delayed until 2 PM."* AI immediately finds an open afternoon slot and re-routes the field tech without calling customer service.

---

## Concept 7: Apex HomePulse – Continuous Safety Anomaly & Infrastructure Hub

> **Tagline:** *"Continuous home gas flow monitoring, meter dial self-verification, and neighborhood project transparency."*

### 1. Business Problem
* **Unnoticed Continuous Gas Leaks / Runaway Appliances:** A failing water heater, unlit pilot light, or stuck furnace valve can run continuously for days without the homeowner noticing, creating severe gas explosion risks or massive 4-figure surprise bills.
* **Customer Anxiety Over Neighborhood Utility Work:** When utility crews dig up streets or replace gas mains, customers panic about odor reports, noise, and unexpected road blockages.
* **Estimated Meter Read Disputes:** Customers frequently dispute estimated bills when physical meter readers are blocked by locked gates or dogs.

### 2. Proposed AI Solution
A holistic **Home Safety & Neighborhood Operations Transparency Center**:
* **Continuous Gas Flow Safety Monitor:** Utilizes smart meter (AMI) telemetry to spot non-stop gas flow patterns that deviate from normal cyclic furnace behavior. If continuous flow exceeds 18 hours, it alerts the customer with diagnostic steps (checking water heater overflow or space heaters) and offers an emergency priority safety dispatch.
* **Neighborhood Pipeline Work Transparency Map:** Displays a live map of planned and active Columbia Gas / Apex Power & Gas infrastructure upgrades within a 1-mile radius:
  * *"Active Project: Main modernization on Maple Ave. Your service will not be interrupted."*
* **AI Computer Vision Meter Self-Read:** Customers can snap a photo of their gas or electric meter dials; an on-device OCR model reads the index dials instantly, verifies the reading against utility billing bounds, and eliminates estimated bill holds.

### 3. Business Impact & ROI
* **Life Safety & Incident Prevention:** Detects internal gas leaks or appliance malfunctions days before disaster strikes.
* **Estimated Bill Resolution:** Eliminates estimated billing disputes and truck rolls for meter re-reads.
* **Community Relations:** Reduces panic calls regarding neighborhood excavation and routine pipe replacement work.

### 4. Technical Architecture
```
[Hourly AMI Smart Meter Telemetry]   [Camera Photo of Meter]
                │                               │
                ▼                               ▼
    [Continuous Flow Detector]        [YOLO / OCR Dial Reader]
  (Flags 18+ hours non-cyclic burn)     (Transcribes dial index)
                │                               │
                └───────────────┬───────────────┘
                                ▼
               [HomePulse Customer Safety Hub]
                - Anomaly warning card
                - Meter reading confirmation
                - Neighborhood GIS Project Map (GeoJSON)
```

### 5. Prototype MVP Blueprint (Demo Script)
* **Screen 1:** Home Safety Status:
  * Status: **"⚠️ Warning: Continuous Gas Flow Detected (22 Consecutive Hours)"**.
  * Shows graph comparing normal cycling vs. current flatline consumption.
* **Screen 2:** Guided Diagnostic Assistant:
  * AI prompts: *"Do you smell gas? [Yes / No]. If NO, check if your water heater valve is stuck open. If YES, evacuate immediately and call 911."*
* **Screen 3:** Neighborhood Pipeline Project Radar:
  * Interactive map showing nearby Columbia Gas modernization projects, eliminating curiosity and concern about nearby utility trucks.
* **Screen 4:** Meter Photo Self-Read:
  * User uploads photo of gas meter dials. AI draws bounding boxes over each dial, transcribes reading *"0 4 8 2 1 MCF"*, and validates that the reading aligns with billing cycle parameters.

---

## Master Comparative Evaluation Matrix (All 7 Concepts)

The matrix below evaluates all seven concepts across critical ideathon criteria to guide your team’s final selection.

| # | Concept Name | Primary Business Pillar | Operating Company | Live Demo "Wow" Factor | Prototype Build Effort | Core Tech Stack | Primary Value Metric |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **1** | **FieldSense** | Field Operations & Safety | Columbia Gas & Apex Power & Gas | 🔥 **Exceptional** | 4 – 8 hrs | Streamlit, Vision LLM, RAG | Safety compliance, tribal knowledge retention |
| **2** | **DigSafe AI** | Gas Pipeline Integrity | Columbia Gas | 🗺️ **High** | 4 – 6 hrs | Streamlit, Leaflet/Folium, XGBoost | Third-party strike prevention, capex avoidance |
| **3** | **BillSense** | Customer Experience & Affordability | Columbia Gas & Apex Power & Gas | 💬 **High** | 3 – 5 hrs | Streamlit, Plotly, Time-series ML, LLM | Call center deflection, bill shock mitigation |
| **4** | **AccountHealth Guardian** | Account Management & Collections | Columbia Gas & Apex Power & Gas | 💡 **High** | 3 – 5 hrs | Streamlit, Rules Engine, LLM Chat | Shutoff reduction, self-service payment cures |
| **5** | **AccountShield & ScamBuster** | Cyber Security & Fraud Defense | Columbia Gas & Apex Power & Gas | 🛡️ **High** | 3 – 5 hrs | Streamlit, Event Log, LLM Verifier | Fraud deflection, scam verification |
| **6** | **SmartConnect Moving Concierge** | Customer Onboarding & Field Logistics | Columbia Gas & Apex Power & Gas | 🚚 **Medium-High**| 4 – 6 hrs | Streamlit, Progress Stepper, Scheduler | Reduced missed appointments, seamless move-in |
| **7** | **HomePulse Safety Hub** | Asset Safety & Public Transparency | Columbia Gas & Apex Power & Gas | 🔍 **High** | 4 – 6 hrs | Streamlit, AMI Time-Series, Vision OCR | Leak/anomaly detection, dispute elimination |