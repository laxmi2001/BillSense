# NiSource BillSense – Proactive Bill Shock & Energy Assistance Copilot
**NiSource & TCS AI Ideathon Blueprint (Concept 3)**  
**Operating Companies:** Columbia Gas (Ohio) & NIPSCO (Northern Indiana)

> *"Transforming the utility-customer relationship from reactive billing complaints into proactive, compassionate energy guidance."*

---

## 📌 Executive Summary

Utility customers typically discover severe seasonal bill spikes 30 days after the fact when opening their utility statement. This seasonal "bill shock" leads to high call center wait times, customer frustration, payment defaults, and avoidable field disconnection orders.

**NiSource BillSense** utilizes Smart Meter (AMI) hourly telemetry combined with live weather data and thermal building modeling to:
1. **Detect Bill Shock Mid-Cycle (Day 16 of 30):** Flags accounts tracking >25% above baseline before the cycle closes.
2. **Deliver Proactive Multichannel Alerts:** Reassures customers via plain-English SMS, email, and mobile push notifications with exact weather root-cause attribution.
3. **Visually Decompose Bills:** Empowers customers with interactive dual-axis consumption charts, cost waterfall breakdowns, and neighborhood peer benchmarking.
4. **Explain with Conversational GenAI:** Answers natural inquiries (*"Did my meter break?"*, *"Why is my bill so high?"*) with compassionate, fact-based answers.
5. **Enable 1-Click Assistance Enrollment:** Evaluates official statutory assistance programs (**NIPSCO Budget Plan**, **Indiana EAP / LIHEAP**, **Ohio PIPP Plus**, **Ohio HEAP**, and **WarmChoice**) and allows instant 1-click enrollment.

---

## 🏛️ System Architecture

```
[3-Month Hourly AMI Telemetry]     [Live Open-Meteo Weather API]
     (2,160 readings)              (Gary, IN / Columbus, OH)
            │                                  │
            └─────────────────┬────────────────┘
                              ▼
             [Mid-Cycle Anomaly Forecaster]
         (Evaluates Day 16: Shock Variance > 25%)
                              │
            ┌─────────────────┼────────────────┐
            ▼                 ▼                ▼
   [Proactive Alerts]   [Plotly Decomposition]  [Assistance Engine]
  (SMS, Email, Push)  (Dual-Axis, Waterfall)  (EAP, PIPP, Budget)
            │                 │                │
            └─────────────────┼────────────────┘
                              ▼
              [Multi-Model AI Copilot Portal]
            (Smart Built-in / Ollama / OpenAI)
```

---

## 🚀 Quickstart & Setup

### 1. Requirements
Ensure Python 3.10+ is installed. All dependencies are specified in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 2. Launch the Application
Run the Streamlit application from the project root:
```bash
streamlit run app.py
```
Open your browser to `http://localhost:8501`.

---

## 🎙️ 3-Minute Live Ideathon Pitch Script (For Judges)

### Minute 1: The Problem & Mid-Cycle Shock Alert
- *"Good afternoon judges. Last winter during sub-zero polar vortex events, NiSource call centers received hundreds of thousands of frantic calls from customers blindsided by $200–$300 heating bills. The core problem is latency: customers only find out 30 days later."*
- **Show Tab 1:** *"With BillSense, our AI examines hourly AMI smart meter telemetry at Day 16 of the billing cycle. Look at Marcus Vance in Gary, Indiana: his projected bill is $329.99—a 32% shock over his $249 normal baseline. BillSense flags this mid-cycle and triggers an automatic, compassionate SMS and email notification before the bill ever closes."*

### Minute 2: Visual Transparency & Conversational Copilot
- **Show Tab 2:** *"Customers often fear their meter is broken or there's a leak. Tab 2 shows our dual-axis Plotly chart. The customer can see that their gas usage spiked exclusively during the days when outside temperatures plummeted to 4°F. Our waterfall breakdown proves that 88% of the dollar increase was pure weather degree-days."*
- **Show Tab 3:** *"Next, the customer chats with our BillSense Copilot. Clicking 'Did my meter break or is there a leak?', the AI verifies hourly diurnal cycles: overnight consumption dropped to baseload, eliminating leak concerns and reassuring the customer."*

### Minute 3: 1-Click Official Assistance & Macro Business ROI
- **Show Tab 4:** *"Here is where BillSense delivers true social and financial impact. Rather than forcing low-income customers through confusing state bureaucracy, BillSense pre-screens their household income against official utility programs. For Marcus Vance in Indiana, he qualifies for the Indiana EAP grant ($450) and the NIPSCO Budget Plan ($138/month). With one click, he enrolls, receiving an instant confirmation certificate and freezing all shutoff actions."*
- **Show Tab 5:** *"Finally, for NiSource executives in Tab 5, BillSense deflects over 32% of high-bill inbound calls, saving over $435,000 in call center labor this season while reducing residential bad debt. BillSense turns billing friction into trust."*

---

## 📂 Project Directory Structure

```
c:\Users\GenAIKOCVISUSR7\Documents\BillSense\
├── app.py                     # Main Streamlit application with 5 interactive screens
├── requirements.txt           # Dependencies
├── README.md                  # System overview and 3-minute pitch script
├── PROGRESS_TRACKER.md        # Detailed module progress & resumption log
└── src/
    ├── __init__.py
    ├── config.py              # NiSource brand colors, rate structures, FPL thresholds
    ├── weather_service.py     # Live Open-Meteo API + Polar Vortex scenario generator
    ├── data_generator.py      # Dynamic customer generator + 3-month hourly AMI telemetry
    ├── forecaster.py          # Day-16 bill shock projection & proactive alert payloads
    ├── assistance_engine.py   # Official NIPSCO & Columbia Gas assistance calculators
    ├── copilot.py             # Multi-backend conversational AI copilot (Smart/Ollama/API)
    └── ui_components.py       # Plotly dual-axis, waterfall, and budget charts
```
