from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import json
import sqlite3
import os
import joblib
import pandas as pd
from typing import Optional, List, Dict
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()  # loads ANTHROPIC_API_KEY (and anything else) from backend/.env if present

from ai_service import generate_retention_script, AIServiceUnavailable

app = FastAPI(title="CRM Retention Intelligence Platform API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.path.join("database", "crm_database.db")
MODEL_PATH = os.path.join("models", "best_churn_model.joblib")

# In case backend is run from root workspace directory CRM/
if not os.path.exists(DB_PATH) and os.path.exists(os.path.join("..", DB_PATH)):
    DB_PATH = os.path.join("..", DB_PATH)
if not os.path.exists(MODEL_PATH) and os.path.exists(os.path.join("models", "best_churn_model.joblib")):
    MODEL_PATH = os.path.join("models", "best_churn_model.joblib")
elif not os.path.exists(MODEL_PATH) and os.path.exists(os.path.join("..", "backend", MODEL_PATH)):
    MODEL_PATH = os.path.join("..", "backend", MODEL_PATH)

def get_db_connection():
    if not os.path.exists(DB_PATH):
        raise HTTPException(status_code=500, detail="Database file not found. Ensure generate_data.py has run.")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def load_churn_model():
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception as e:
            print(f"Error loading ML Model: {e}")
            return None
    return None

@app.get("/")
def read_root():
    return {"message": "CRM Analytics Platform API is running. Visit /docs for documentation."}

@app.get("/api/kpis")
def get_kpis():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) FROM customers")
        total_customers = cursor.fetchone()[0]
        
        # Churn Rate
        cursor.execute("SELECT COUNT(*) FROM customers WHERE status = 'Churned'")
        churned_count = cursor.fetchone()[0]
        churn_rate = round((churned_count / total_customers * 100), 2) if total_customers > 0 else 0.0
        
        # Monthly Recurring Revenue (MRR) - Active subscriptions
        cursor.execute("SELECT SUM(monthly_price) FROM subscriptions WHERE status = 'Active'")
        mrr = cursor.fetchone()[0] or 0.0
        mrr = round(mrr, 2)
        
        cursor.execute("SELECT COUNT(*) FROM support_tickets WHERE status != 'Resolved' AND status != 'Closed'")
        active_tickets = cursor.fetchone()[0]
        
        return {
            "total_customers": total_customers,
            "churn_rate_pct": churn_rate,
            "monthly_recurring_revenue": mrr,
            "active_tickets": active_tickets
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/customers")
def get_customers(
    page: int = 1,
    limit: int = 15,
    search: Optional[str] = None,
    risk_tier: Optional[str] = None,
    plan: Optional[str] = None
):
    offset = (page - 1) * limit
    conn = get_db_connection()
    
    query = """
        SELECT c.customer_id, c.first_name, c.last_name, c.email, c.status, c.join_date,
               s.plan_name, s.monthly_price,
               r.churn_probability, r.risk_tier
        FROM customers c
        LEFT JOIN subscriptions s ON c.customer_id = s.customer_id
        LEFT JOIN customer_risk_profiles r ON c.customer_id = r.customer_id
        WHERE 1=1
    """
    params = []
    
    if search:
        query += " AND (c.first_name LIKE ? OR c.last_name LIKE ? OR c.email LIKE ?)"
        search_param = f"%{search}%"
        params.extend([search_param, search_param, search_param])
        
    if risk_tier:
        query += " AND r.risk_tier = ?"
        params.append(risk_tier)
        
    if plan:
        query += " AND s.plan_name = ?"
        params.append(plan)
        
    count_query = f"SELECT COUNT(*) FROM ({query})"
    
    query += " ORDER BY r.churn_probability DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    try:
        cursor = conn.cursor()
        cursor.execute(count_query, params[:-2])
        total_records = cursor.fetchone()[0]
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        customers = []
        for row in rows:
            customers.append({
                "customer_id": row["customer_id"],
                "name": f"{row['first_name']} {row['last_name']}",
                "email": row["email"],
                "status": row["status"],
                "join_date": row["join_date"],
                "plan_name": row["plan_name"],
                "monthly_price": row["monthly_price"],
                "churn_probability": round(row["churn_probability"] * 100, 1) if row["churn_probability"] is not None else 0.0,
                "risk_tier": row["risk_tier"] or "Low"
            })
            
        return {
            "total": total_records,
            "page": page,
            "limit": limit,
            "pages": (total_records + limit - 1) // limit,
            "data": customers
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/customers/{customer_id}")
def get_customer_profile(customer_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT c.*, r.churn_probability, r.risk_tier, r.recommended_action, r.retention_offer, r.expected_benefit,
                   e.first_name || ' ' || e.last_name AS csm_name
            FROM customers c
            LEFT JOIN customer_risk_profiles r ON c.customer_id = r.customer_id
            LEFT JOIN employees e ON c.assigned_csm_id = e.employee_id
            WHERE c.customer_id = ?
        """, (customer_id,))
        profile_row = cursor.fetchone()
        
        if not profile_row:
            raise HTTPException(status_code=404, detail="Customer not found")
            
        cursor.execute("SELECT * FROM subscriptions WHERE customer_id = ?", (customer_id,))
        sub_row = cursor.fetchone()
        
        cursor.execute("SELECT * FROM support_tickets WHERE customer_id = ? ORDER BY created_date DESC", (customer_id,))
        tickets = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("SELECT * FROM complaints WHERE customer_id = ? ORDER BY complaint_date DESC", (customer_id,))
        complaints = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("SELECT * FROM interactions WHERE customer_id = ? ORDER BY interaction_date DESC LIMIT 15", (customer_id,))
        interactions = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("SELECT * FROM feedback WHERE customer_id = ?", (customer_id,))
        feedback = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("SELECT SUM(total_amount) FROM orders WHERE customer_id = ? AND status = 'Completed'", (customer_id,))
        total_spend = cursor.fetchone()[0] or 0.0
        
        profile = dict(profile_row)
        profile["name"] = f"{profile['first_name']} {profile['last_name']}"
        profile["total_spend"] = round(total_spend, 2)
        profile["churn_probability"] = round(profile["churn_probability"] * 100, 1) if profile["churn_probability"] is not None else 0.0
        
        return {
            "profile": profile,
            "subscription": dict(sub_row) if sub_row else None,
            "tickets": tickets,
            "complaints": complaints,
            "interactions": interactions,
            "feedback": feedback
        }
    except HTTPException:
        # Without this, the 404 raised above for a missing customer gets
        # caught by the generic Exception handler below and re-raised as
        # a 500 — masking a legitimate "not found" as a server error.
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/retention/desk")
def get_retention_desk():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT c.customer_id, c.first_name || ' ' || c.last_name AS name, c.email,
                   s.plan_name, s.monthly_price,
                   r.churn_probability, r.risk_tier, r.recommended_action, r.retention_offer,
                   (SELECT SUM(total_amount) FROM orders WHERE customer_id = c.customer_id AND status = 'Completed') AS ltv
            FROM customers c
            JOIN subscriptions s ON c.customer_id = s.customer_id
            JOIN customer_risk_profiles r ON c.customer_id = r.customer_id
            WHERE c.status = 'Active' AND r.risk_tier IN ('High', 'Medium')
            ORDER BY r.churn_probability DESC
            LIMIT 50
        """)
        rows = cursor.fetchall()
        
        high_risk = []
        medium_risk = []
        
        for row in rows:
            cust = {
                "customer_id": row["customer_id"],
                "name": row["name"],
                "email": row["email"],
                "plan_name": row["plan_name"],
                "monthly_price": row["monthly_price"],
                "churn_probability": round(row["churn_probability"] * 100, 1),
                "recommended_action": row["recommended_action"],
                "retention_offer": row["retention_offer"],
                "ltv": round(row["ltv"] or 0.0, 2)
            }
            if row["risk_tier"] == "High":
                high_risk.append(cust)
            else:
                medium_risk.append(cust)
                
        return {
            "high_risk_queue": high_risk,
            "medium_risk_queue": medium_risk
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/analytics/revenue")
def get_revenue_chart():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT strftime('%Y-%m', order_date) AS month, SUM(total_amount) AS revenue 
            FROM orders 
            WHERE status = 'Completed'
            GROUP BY month 
            ORDER BY month
        """)
        rows = cursor.fetchall()
        return [{"month": row["month"], "revenue": round(row["revenue"], 2)} for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/analytics/segments")
def get_segments_chart():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT risk_tier, COUNT(*) AS count FROM customer_risk_profiles GROUP BY risk_tier")
        rows = cursor.fetchall()
        return [{"segment": row["risk_tier"] or "Low", "count": row["count"]} for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/analytics/cohorts")
def get_cohort_analytics():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            WITH cohort_sizes AS (
                SELECT strftime('%Y-%m', join_date) AS cohort_month, COUNT(customer_id) AS size
                FROM customers GROUP BY cohort_month
            ),
            customer_orders_month AS (
                SELECT DISTINCT c.customer_id, strftime('%Y-%m', c.join_date) AS cohort_month,
                       ((strftime('%Y', o.order_date) - strftime('%Y', c.join_date)) * 12) +
                       (strftime('%m', o.order_date) - strftime('%m', c.join_date)) AS month_number
                FROM customers c
                JOIN orders o ON c.customer_id = o.customer_id
                WHERE o.status = 'Completed'
            )
            SELECT com.cohort_month, cs.size AS cohort_size, com.month_number, COUNT(DISTINCT com.customer_id) AS active_count
            FROM customer_orders_month com
            JOIN cohort_sizes cs ON com.cohort_month = cs.cohort_month
            WHERE com.month_number <= 12
            GROUP BY com.cohort_month, com.month_number
            ORDER BY com.cohort_month, com.month_number
        """)
        rows = cursor.fetchall()
        
        cohorts = {}
        for row in rows:
            month = row["cohort_month"]
            if month not in cohorts:
                cohorts[month] = {"cohort": month, "size": row["cohort_size"], "retention": {}}
            pct = round((row["active_count"] / row["cohort_size"]) * 100, 1)
            cohorts[month]["retention"][f"Month {row['month_number']}"] = pct
            
        return list(cohorts.values())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

# 6. Admin Panel Endpoint (Machine Learning Diagnostics)
@app.get("/api/admin/model")
def get_model_diagnostics():
    model_payload = load_churn_model()
    if not model_payload:
        return {
            "model_loaded": False,
            "warning": "No ML model joblib file found at backend/models/best_churn_model.joblib. Please train the model."
        }
        
    features_imp = []
    imp_csv_path = os.path.join("models", "feature_importances.csv")
    if not os.path.exists(imp_csv_path) and os.path.exists(os.path.join("..", "backend", imp_csv_path)):
        imp_csv_path = os.path.join("..", "backend", imp_csv_path)
        
    if os.path.exists(imp_csv_path):
        try:
            df_imp = pd.read_csv(imp_csv_path)
            features_imp = df_imp.to_dict(orient="records")
        except Exception as e:
            print(f"Error reading feature importances csv: {e}")

    # Written by scripts/train_model.py. Metrics without the complaint, ticket and survey columns are the ones shown,
    # because the simulated data gives those columns the answer.
    metrics = None
    metrics_path = os.path.join(os.path.dirname(MODEL_PATH), "model_metrics.json")
    if os.path.exists(metrics_path):
        with open(metrics_path) as f:
            metrics = json.load(f)["without_service_features"].get(model_payload["model_name"])
            
    return {
        "model_loaded": True,
        "model_algorithm": model_payload["model_name"],
        "features_used": model_payload["features"],
        "feature_importances": features_imp[:10], # Top 10
        "performance_metrics": metrics or {
            "accuracy": 0, "precision": 0, "recall": 0, "f1_score": 0, "roc_auc": 0
        }
    }

# 7. Gen AI Retention Assistant
@app.post("/api/ai/retention-script/{customer_id}")
def get_ai_retention_script(customer_id: int):
    """
    Generates a personalized CSM call script + win-back email for a
    single customer using Claude, grounded in that customer's actual
    risk tier, complaints, tickets, and retention offer on file.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT c.*, r.churn_probability, r.risk_tier, r.recommended_action, r.retention_offer, r.expected_benefit,
                   e.first_name || ' ' || e.last_name AS csm_name
            FROM customers c
            LEFT JOIN customer_risk_profiles r ON c.customer_id = r.customer_id
            LEFT JOIN employees e ON c.assigned_csm_id = e.employee_id
            WHERE c.customer_id = ?
        """, (customer_id,))
        profile_row = cursor.fetchone()
        if not profile_row:
            raise HTTPException(status_code=404, detail="Customer not found")

        cursor.execute("SELECT * FROM subscriptions WHERE customer_id = ?", (customer_id,))
        sub_row = cursor.fetchone()

        cursor.execute("SELECT * FROM support_tickets WHERE customer_id = ? ORDER BY created_date DESC", (customer_id,))
        tickets = [dict(row) for row in cursor.fetchall()]

        cursor.execute("SELECT * FROM complaints WHERE customer_id = ? ORDER BY complaint_date DESC", (customer_id,))
        complaints = [dict(row) for row in cursor.fetchall()]

        cursor.execute("SELECT * FROM interactions WHERE customer_id = ? ORDER BY interaction_date DESC LIMIT 15", (customer_id,))
        interactions = [dict(row) for row in cursor.fetchall()]

        cursor.execute("SELECT * FROM feedback WHERE customer_id = ?", (customer_id,))
        feedback = [dict(row) for row in cursor.fetchall()]

        cursor.execute("SELECT SUM(total_amount) FROM orders WHERE customer_id = ? AND status = 'Completed'", (customer_id,))
        total_spend = cursor.fetchone()[0] or 0.0

        profile = dict(profile_row)
        profile["name"] = f"{profile['first_name']} {profile['last_name']}"
        profile["total_spend"] = round(total_spend, 2)
        profile["churn_probability"] = round(profile["churn_probability"] * 100, 1) if profile["churn_probability"] is not None else 0.0

        try:
            result = generate_retention_script(
                profile=profile,
                subscription=dict(sub_row) if sub_row else None,
                tickets=tickets,
                complaints=complaints,
                interactions=interactions,
                feedback=feedback,
            )
        except AIServiceUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc))
        except ValueError as exc:
            raise HTTPException(status_code=502, detail=f"AI response error: {exc}")

        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()
