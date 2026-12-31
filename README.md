# Predictive Customer Churn & Retention Analytics Platform

[![Don't GO, with a dog's suitcase as the O](images/cover-2027.jpg)](https://piku020505.github.io/RetainIntel-AI-CRM/)

**Live:** [piku020505.github.io/RetainIntel-AI-CRM](https://piku020505.github.io/RetainIntel-AI-CRM/) shows who is likely to leave, what they are worth and who to call first. The earlier version is at [/previous.html](https://piku020505.github.io/RetainIntel-AI-CRM/previous.html). The earlier risk explorer is at [/explorer.html](https://piku020505.github.io/RetainIntel-AI-CRM/explorer.html).

This repository contains an end-to-end CRM analytics and customer retention project. The project combines database design, advanced SQL querying, machine learning (Logistic Regression, Random Forest, XGBoost), a Gen AI retention-copy assistant, automated decision matrices, and a modern React/FastAPI full-stack dashboard to proactively identify and retain at-risk customers.

> **Data note.** The 10,000+ customers, 130,000+ orders and interactions are **simulated** by the data generation script, so the results show the method, not a real company's numbers.

**Stack:** React + Vite + Tailwind + Recharts (frontend) · FastAPI (backend) · SQLite (3NF, 12 tables) · scikit-learn + XGBoost (ML) · Anthropic Claude (Gen AI) · Pytest (23 tests) · Docker

---

## 📈 What it is for

In modern subscription and SaaS models, customer retention is the ultimate driver of scalability. Acquiring a new customer is **5 to 25 times more expensive** than retaining an existing one. 

The project shows how a team could move from a **reactive** helpdesk to a **proactive** retention desk:
1. **Risk scoring:** Scores every active customer for churn risk, so Customer Success Managers (CSMs) know who to call first.
2. **Margin Dilution Prevention:** Implements a risk-value decision matrix so discount coupons go to high-risk customers and not to people who would have stayed anyway.
3. **Data-Driven Operations:** Integrates transaction history, billing complaints, support logs, and survey feedback into one database.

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

The pipeline extracts 22 features per customer (tenure, spend, logins, complaints, ticket resolution time, NPS and so on), trains three classifiers and keeps the one with the best F1 score, which is Logistic Regression.

**With every feature, all three models score 100% on the test set. That is a flaw in the simulated data, not a good model.** `database/generate_data.py` decides who churns first, then gives each of those customers complaints, slow tickets and low survey scores. The complaint count alone separates churners perfectly.

Leaving out the six complaint, ticket and survey columns gives a more useful comparison:

| Classifier | Accuracy | Precision | Recall | F1 | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 83.6% | 61.7% | 80.8% | 70.0% | 0.910 |
| Random Forest | 85.0% | 67.1% | 71.1% | 69.1% | 0.899 |
| XGBoost | 83.1% | 60.6% | 80.6% | 69.2% | 0.911 |

These still describe simulated customers. The generator also cuts logins in a churner's last month, so expect lower scores on real data. The next step would be to use only what was known before a cut-off date and predict churn after it. Both sets of results are saved in `backend/models/model_metrics.json` by `scripts/train_model.py`.

An earlier version of this README listed XGBoost at 88% recall and 82% precision. The code doesn't reproduce those numbers, so they were removed.

---

## 🤖 Gen AI Retention Assistant

Beyond scoring *who* is at risk, the platform helps CSMs act on that score. From any customer's profile, clicking **"Generate AI Retention Script"** calls `POST /api/ai/retention-script/{customer_id}`, which:

1. Pulls that customer's actual risk tier, open complaints, unresolved tickets, NPS/CSAT scores, and the model-recommended retention offer from the database.
2. Sends only those grounded facts to Claude with an explicit "do not invent facts" instruction, to keep the output specific and non-hallucinated rather than generic template text.
3. Returns a ready-to-use **CSM call script** and a **win-back email draft**, rendered directly in the customer profile view.

**Setup:** copy `backend/.env.example` to `backend/.env` and add an [Anthropic API key](https://console.anthropic.com/). Without a key, every other part of the dashboard still works normally — this one endpoint returns a clear `503` explaining what's missing instead of crashing the app.

---

## ✅ Testing

23 pytest tests cover the FastAPI endpoints (against a real schema.sql-built test database), the risk-tier/retention-action rule engine, and the Gen AI service's prompt-building and JSON-parsing logic (the live Claude call is mocked, so the suite runs offline without an API key).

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
