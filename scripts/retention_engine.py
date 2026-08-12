import sqlite3
import pandas as pd
import numpy as np
import os
import joblib

DB_PATH = os.path.join("database", "crm_database.db")
MODEL_PATH = os.path.join("backend", "models", "best_churn_model.joblib")

def load_active_customers_features():
    """Loads feature matrix for active customers who haven't churned yet."""
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}")
        
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Base customer information - filter to Active customers
    df_cust = pd.read_sql_query("""
        SELECT customer_id, first_name || ' ' || last_name AS customer_name, email, age, join_date, gender
        FROM customers 
        WHERE status = 'Active'
    """, conn)
    
    if df_cust.empty:
        conn.close()
        return pd.DataFrame(), None
        
    df_sub = pd.read_sql_query("""
        SELECT customer_id, plan_name, monthly_price, tenure_months 
        FROM subscriptions
        WHERE status = 'Active'
    """, conn)
    df_sub = df_sub.drop_duplicates(subset=['customer_id'], keep='last')
    
    df_orders = pd.read_sql_query("""
        SELECT customer_id, 
               COUNT(order_id) AS total_orders,
               SUM(total_amount) AS total_spend,
               AVG(total_amount) AS avg_order_value
        FROM orders
        WHERE status = 'Completed'
        GROUP BY customer_id
    """, conn)
    
    df_inter = pd.read_sql_query("""
        SELECT customer_id,
               SUM(CASE WHEN interaction_type = 'Website Login' THEN 1 ELSE 0 END) AS login_count,
               SUM(CASE WHEN interaction_type = 'Email Open' THEN 1 ELSE 0 END) AS email_open_count,
               SUM(CASE WHEN interaction_type = 'Email Click' THEN 1 ELSE 0 END) AS email_click_count,
               COUNT(interaction_id) AS total_interactions
        FROM interactions
        GROUP BY customer_id
    """, conn)
    
    df_complaints = pd.read_sql_query("""
        SELECT customer_id, COUNT(complaint_id) AS complaint_count
        FROM complaints
        GROUP BY customer_id
    """, conn)
    
    df_tickets = pd.read_sql_query("""
        SELECT customer_id,
               COUNT(ticket_id) AS ticket_count,
               SUM(CASE WHEN status != 'Resolved' AND status != 'Closed' THEN 1 ELSE 0 END) AS unresolved_tickets,
               AVG(resolution_time_hours) AS avg_resolution_time
        FROM support_tickets
        GROUP BY customer_id
    """, conn)
    
    df_feedback = pd.read_sql_query("""
        SELECT customer_id, AVG(nps_score) AS nps_score, AVG(csat_score) AS csat_score
        FROM feedback
        GROUP BY customer_id
    """, conn)
    
    conn.close()
    
    df = df_cust.merge(df_sub, on='customer_id', how='left')
    df = df.merge(df_orders, on='customer_id', how='left')
    df = df.merge(df_inter, on='customer_id', how='left')
    df = df.merge(df_complaints, on='customer_id', how='left')
    df = df.merge(df_tickets, on='customer_id', how='left')
    df = df.merge(df_feedback, on='customer_id', how='left')
    
    df['total_orders'] = df['total_orders'].fillna(0)
    df['total_spend'] = df['total_spend'].fillna(0.0)
    df['avg_order_value'] = df['avg_order_value'].fillna(0.0)
    df['login_count'] = df['login_count'].fillna(0)
    df['email_open_count'] = df['email_open_count'].fillna(0)
    df['email_click_count'] = df['email_click_count'].fillna(0)
    df['total_interactions'] = df['total_interactions'].fillna(0)
    df['complaint_count'] = df['complaint_count'].fillna(0)
    df['ticket_count'] = df['ticket_count'].fillna(0)
    df['unresolved_tickets'] = df['unresolved_tickets'].fillna(0)
    df['avg_resolution_time'] = df['avg_resolution_time'].fillna(0.0)
    df['nps_score'] = df['nps_score'].fillna(7.0)
    df['csat_score'] = df['csat_score'].fillna(4.0)
    df['interaction_velocity'] = df['total_interactions'] / (df['tenure_months'].replace(0, 1))
    
    df['plan_Basic'] = df['plan_name'].apply(lambda x: 1 if x == 'Basic' else 0)
    df['plan_Pro'] = df['plan_name'].apply(lambda x: 1 if x == 'Pro' else 0)
    df['plan_Enterprise'] = df['plan_name'].apply(lambda x: 1 if x == 'Enterprise' else 0)
    
    df['gender_Male'] = df['gender'].apply(lambda x: 1 if x == 'Male' else 0)
    df['gender_Female'] = df['gender'].apply(lambda x: 1 if x == 'Female' else 0)
    
    return df

def apply_ai_rules(row):
    """
    Maps a customer's predicted churn probability + lifetime value to a
    risk tier and a concrete retention action.

    Pulled out to module level (was previously a closure inside
    generate_recommendations) so it can be unit-tested directly against
    plain dicts/Series without needing a live model or database
    (see tests/test_retention_engine.py).
    """
    prob = row['churn_probability']
    clv = row['total_spend']

    if prob >= 0.70:
        risk_tier = "High"
    elif prob >= 0.35:
        risk_tier = "Medium"
    else:
        risk_tier = "Low"

    if risk_tier == "High":
        if clv >= 1000.0:
            action = "CSM VIP Intervention"
            offer = "Complimentary 3-Month Plan Upgrade + Priority 1-on-1 Consult"
            benefit = "High LTV account save; dedicated support allocation"
        else:
            action = "Automated Win-Back Offer"
            offer = "25% Discount Coupon on next 3 renewals"
            benefit = "Cost-optimized retention coupon"
    elif risk_tier == "Medium":
        if clv >= 1000.0:
            action = "Proactive CSM Check-in"
            offer = "Personalized Support Callback + Invitation to Beta Features"
            benefit = "Early intervention for high-value user"
        else:
            action = "Feature Enablement Campaign"
            offer = "Automated Training Series + 10% Discount on Add-on Services"
            benefit = "Assists onboarding and features adoption"
    else:
        action = "Standard Nurture"
        offer = "Regular product newsletters & feature updates"
        benefit = "None"

    return pd.Series([risk_tier, action, offer, benefit])


def generate_recommendations():
    print("Loading active customers and generating retention recommendations...")
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Please run train_model.py first.")
        
    payload = joblib.load(MODEL_PATH)
    model = payload['model']
    scaler = payload['scaler']
    features_list = payload['features']
    
    df_active = load_active_customers_features()
    if df_active.empty:
        print("No active customers found.")
        return
        
    X = df_active[features_list]
    
    if scaler:
        X_scaled = scaler.transform(X)
        probs = model.predict_proba(X_scaled)[:, 1]
    else:
        probs = model.predict_proba(X)[:, 1]
        
    df_active['churn_probability'] = probs

    df_active[['risk_tier', 'recommended_action', 'retention_offer', 'expected_benefit']] = df_active.apply(apply_ai_rules, axis=1)
    
    print("Saving recommendations to database...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_risk_profiles (
            customer_id INTEGER PRIMARY KEY,
            churn_probability REAL,
            risk_tier TEXT,
            recommended_action TEXT,
            retention_offer TEXT,
            expected_benefit TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)
    conn.commit()
    
    profiles_data = df_active[['customer_id', 'churn_probability', 'risk_tier', 'recommended_action', 'retention_offer', 'expected_benefit']].values.tolist()
    cursor.executemany("""
        INSERT OR REPLACE INTO customer_risk_profiles 
        (customer_id, churn_probability, risk_tier, recommended_action, retention_offer, expected_benefit) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, profiles_data)
    
    conn.commit()
    conn.close()
    print(f"Risk profiles for {len(profiles_data)} active customers generated and stored in customer_risk_profiles table.")

if __name__ == "__main__":
    generate_recommendations()
