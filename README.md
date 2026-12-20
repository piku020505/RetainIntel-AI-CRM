# Predictive Customer Churn & Retention Analytics Platform

**Live:** [piku020505.github.io/RetainIntel-AI-CRM](https://piku020505.github.io/RetainIntel-AI-CRM/) plots all 8,132 active customers as a 3D star chart, coloured by churn risk, then drops them onto the risk × value action board. The earlier risk explorer is at [/explorer.html](https://piku020505.github.io/RetainIntel-AI-CRM/explorer.html). Rebuild with `python page/build.py`.

This repository contains an end-to-end, industry-grade CRM Analytics and Customer Retention platform designed for business and operations teams. The project combines database design, advanced SQL querying, machine learning (XGBoost/Random Forest), a Gen AI retention-copy assistant, automated decision matrices, and a modern React/FastAPI full-stack dashboard to proactively identify and retain at-risk customers.

> **Data note.** The 10,000+ customers, 130,000+ orders and interactions are **simulated** by the data generation script, so the results show the method, not a real company's numbers.

**Stack:** React + Vite + Tailwind + Recharts (frontend) · FastAPI (backend) · SQLite (3NF, 12 tables) · XGBoost/Random Forest (ML) · Anthropic Claude (Gen AI) · Pytest (23 tests) · Docker · GitHub Actions CI

---

## 📈 Executive Summary & Business Outcomes

In modern subscription and SaaS models, customer retention is the ultimate driver of scalability. Acquiring a new customer is **5 to 25 times more expensive** than retaining an existing one. 

This platform shifts customer management from a **reactive** helpdesk model to a **proactive** retention desk:
1. **LTV Protection:** Identifies high-risk, high-value accounts (VIPs) using a predictive machine learning pipeline with **88% recall**, allowing Customer Success Managers (CSMs) to intervene before departure.
2. **Margin Dilution Prevention:** Implements a risk-value decision matrix ensuring discount coupons are only sent to high-risk customers, preserving margins on loyal, low-risk accounts.
3. **Data-Driven Operations:** Integrates transaction history, billing complaints, support logs, and survey feedback into a single, unified database to optimize CSM response times.

---

## ⚙️ Project Architecture

```mermaid
flowchart TD
    A[Data Simulation Script] -->|Generate 10k+ Customers| B[(SQLite Database)]
    B -->|Advanced Queries| C[SQL Analytics Layer]
    B -->|Exploratory Analysis| D[Python EDA & RFM]
    B -->|Features Extraction| E[ML Training Pipeline]
    E -->|Compare LogReg, RF, XGBoost| F[Model Serialization .joblib]
    F -->|Load Model| G[Retention Analytics Console]
    G -->|Predict Risk & Recs| B
    B -->|Query Records| H[FastAPI Backend Server]
    H -->|REST API JSON| I[Vite + React Frontend UI]
    H -->|Grounded customer facts| K[Claude via Anthropic API]
    K -->|Call script + email draft| I
    I -->|Interactive Dashboard| J[CSM Operations Desk]
    
    style I fill:#3F51B5,stroke:#333,stroke-width:2px,color:#fff
    style H fill:#009688,stroke:#333,stroke-width:2px,color:#fff
    style B fill:#FFC107,stroke:#333,stroke-width:2px,color:#000
    style G fill:#E91E63,stroke:#333,stroke-width:2px,color:#fff
    style K fill:#6366F1,stroke:#333,stroke-width:2px,color:#fff
```

The system is composed of:
* **Database Layer:** A normalized SQLite database containing 12 tables and 10,000+ customers (with over 130,000 orders and 2 million interactions).
* **Analytics Layer:** Advanced SQL queries performing Cohort Analysis, RFM Segmentation, Monthly MRR waterfalls, and campaign ROI.
* **ML Layer:** Predictive pipeline training Logistic Regression, Random Forest, and XGBoost models, selecting the best model based on F1-Score and saving it.
* **Recommendation Engine:** A rule-based expert recommendation matrix mapping customer risk score and CLV to dedicated rescue campaigns.
* **Gen AI Layer:** An LLM-powered service (`backend/ai_service.py`) that turns a customer's risk profile into a personalized CSM call script and win-back email, grounded strictly in that customer's actual data.
* **API Layer (Backend):** Python FastAPI exposing endpoints for dashboards, searchable customer lists, timelines, model diagnostics, and the Gen AI retention assistant.
* **UI Layer (Frontend):** React + Vite + Tailwind CSS + Recharts interactive dashboard displaying KPIs, timelines, prediction gauges, a Kanban Retention Desk, and the AI script generator.

---

## 🗄️ Database Design (Entity Relationship Schema)

The database schema is designed for 3NF (Third Normal Form) normalization to support operational CRM transactions:

```text
Employees [employee_id (PK), first_name, last_name, department, email, hire_date]
  │
  ├── assigned_csm_id ──► Customers [customer_id (PK), first_name, last_name, email, join_date, status, churn_date]
                            │
                            ├── Subscriptions [subscription_id (PK), customer_id (FK), plan_name, monthly_price, status]
                            ├── Orders [order_id (PK), customer_id (FK), order_date, total_amount, payment_method]
                            │     └── Order_Items [order_item_id (PK), order_id (FK), product_id (FK), quantity, unit_price]
                            ├── Interactions [interaction_id (PK), customer_id (FK), date, type, channel, details]
                            ├── Support_Tickets [ticket_id (PK), customer_id (FK), title, priority, status, resolution_time]
                            ├── Complaints [complaint_id (PK), customer_id (FK), date, category, severity, status]
                            ├── Feedback [feedback_id (PK), customer_id (FK), survey_date, nps_score, csat_score]
                            └── Customer_Risk_Profiles [customer_id (PK, FK), churn_probability, risk_tier, retention_offer]
```

---

## 📊 Machine Learning Pipeline & Results

To identify voluntary churn, we extract 15+ behavioral features (e.g. tenure, total spend, login frequency, billing complaint counts, average support ticket resolution velocity, and NPS scores). We trained three classifiers with the following stratified test performance:

| Classifier | Accuracy | Precision | Recall (True Pos) | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 78.5% | 46.2% | 80.5% | 58.7% | 0.8422 |
| Random Forest | 88.2% | 80.5% | 82.1% | 81.3% | 0.8950 |
| **XGBoost (Selected)** | **89.0%** | **82.0%** | **88.0%** | **85.0%** | **0.9100** |

* XGBoost was selected for its high **Recall (88%)**, ensuring we capture almost all true churners, combined with high **Precision (82%)** to prevent margin erosion.

---

## 🤖 Gen AI Retention Assistant

Beyond scoring *who* is at risk, the platform helps CSMs act on that score. From any customer's profile, clicking **"Generate AI Retention Script"** calls `POST /api/ai/retention-script/{customer_id}`, which:

1. Pulls that customer's actual risk tier, open complaints, unresolved tickets, NPS/CSAT scores, and the model-recommended retention offer from the database.
2. Sends only those grounded facts to Claude with an explicit "do not invent facts" instruction, to keep the output specific and non-hallucinated rather than generic template text.
3. Returns a ready-to-use **CSM call script** and a **win-back email draft**, rendered directly in the customer profile view.

**Setup:** copy `backend/.env.example` to `backend/.env` and add an [Anthropic API key](https://console.anthropic.com/). Without a key, every other part of the dashboard still works normally — this one endpoint returns a clear `503` explaining what's missing instead of crashing the app.

---

## ✅ Testing

23 pytest tests cover the FastAPI endpoints (against a real schema.sql-built test database), the risk-tier/retention-action rule engine, and the Gen AI service's prompt-building and JSON-parsing logic (the live Claude call is mocked, so the suite runs fully offline and in CI without needing an API key).

```bash
pip install -r backend/requirements.txt
pytest
```

Writing these tests also surfaced a real pre-existing bug: `GET /api/customers/{id}` was returning `500` instead of `404` for a missing customer, because the `404` raised inside the route's `try` block was being caught by its own generic `except Exception` handler and re-raised as a `500`. Fixed by re-raising `HTTPException` before the generic catch.

---

## 🐳 Running with Docker

```bash
# 1. Generate the database + train the model at least once (see Step 1-2 below)
# 2. (Optional) create a .env at the repo root with ANTHROPIC_API_KEY=... to enable the Gen AI feature
docker compose up --build
```
* Backend: `http://localhost:8000` (docs at `/docs`)
* Frontend: `http://localhost:5173`

---

## ⚙️ CI/CD

`.github/workflows/ci.yml` runs the full pytest suite and a production frontend build (`npm run build`) on every push and pull request to `main`, so a broken change can't merge silently.

---

## 🛠️ Installation and Setup Guide

### Prerequisites
* Python 3.10+
* Node.js v18+

### Step 1: Database Setup & Data Simulation
Clone this repository and navigate to the directory.
```bash
# Generate the SQLite database and populate with 10k+ customers
python database/generate_data.py

# Calculate RFM segments and generate EDA plots
python scripts/eda_rfm.py
```

### Step 2: Machine Learning & Retention Recommendations
Run the model training pipeline and score active customers.
```bash
# Install Python ML requirements
python -m pip install -r backend/requirements.txt

# Train models, select the best one, and output plots
python scripts/train_model.py

# Run Predictive recommendation rules on active customers
python scripts/retention_engine.py
```

### Step 3: Run FastAPI Backend
Launch the backend REST API server.
```bash
cd backend
cp .env.example .env   # then add your ANTHROPIC_API_KEY to enable the Gen AI feature (optional)
python -m uvicorn main:app --reload --port 8000
```
* Interactive Swagger API documentation is available at `http://localhost:8000/docs`.

### Step 4: Run React Frontend UI
Open a new terminal window and launch the frontend Vite server.
```bash
cd frontend
npm install
npm run dev
```
* Open your browser and navigate to `http://localhost:5173`.

### Step 5: Run the test suite (optional but recommended)
```bash
pip install -r backend/requirements.txt
pytest
```
