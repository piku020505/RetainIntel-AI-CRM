import sqlite3
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve, f1_score
from xgboost import XGBClassifier

DB_PATH = os.path.join("database", "crm_database.db")
MODEL_DIR = os.path.join("backend", "models")
PLOT_DIR = os.path.join("documentation", "plots")

def build_feature_matrix():
    """Extracts raw data from SQLite and constructs a clean feature matrix for ML."""
    print("Building feature matrix from database...")
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Please run generate_data.py first.")
        
    conn = sqlite3.connect(DB_PATH)
    
    df_cust = pd.read_sql_query("""
        SELECT customer_id, join_date, age, gender, status, churn_date 
        FROM customers
    """, conn)
    # Exclude customers who joined in the last 60 days of the simulation
    # since their churn status is not yet mature (causes target leakage/overfitting)
    df_cust = df_cust[df_cust['join_date'] <= '2026-04-02'].copy()
    df_cust['status'] = df_cust['status'].apply(lambda x: 1 if x == 'Churned' else 0)
    
    df_sub = pd.read_sql_query("""
        SELECT customer_id, plan_name, monthly_price, tenure_months 
        FROM subscriptions
    """, conn)
    # Deduplicate subscription plans, take the latest subscription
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
    
    # 4. Interaction history (logins, email opens, clicks in last 90 days vs before)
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
    df['avg_resolution_time'] = df['avg_resolution_time'].fillna(0.0) # Fill no resolution time with 0 (or large number? Let's use 0 indicating no friction)
    df['nps_score'] = df['nps_score'].fillna(7.0) # Neutral NPS default
    df['csat_score'] = df['csat_score'].fillna(4.0) # Standard satisfied default
    
    # Feature engineering: Login drop probability, login velocity
    # (Since this is simulated, we will derive interaction density relative to tenure)
    df['interaction_velocity'] = df['total_interactions'] / (df['tenure_months'].replace(0, 1))
    
    df = pd.get_dummies(df, columns=['plan_name'], prefix='plan', drop_first=False)
    
    for p in ['plan_Basic', 'plan_Pro', 'plan_Enterprise']:
        if p not in df.columns:
            df[p] = 0
            
    df['gender_Male'] = df['gender'].apply(lambda x: 1 if x == 'Male' else 0)
    df['gender_Female'] = df['gender'].apply(lambda x: 1 if x == 'Female' else 0)
    
    drop_cols = ['customer_id', 'join_date', 'gender', 'churn_date']
    feature_cols = [c for c in df.columns if c not in drop_cols and c != 'status']
    
    X = df[feature_cols]
    y = df['status']
    
    print(f"Features created: {list(X.columns)}")
    print(f"Dataset shapes - X: {X.shape}, y: {y.shape}")
    return X, y, feature_cols

def train_and_evaluate():
    X, y, feature_cols = build_feature_matrix()
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    print("\nTraining Logistic Regression...")
    lr = LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42)
    lr.fit(X_train_scaled, y_train)
    lr_preds = lr.predict(X_test_scaled)
    lr_probs = lr.predict_proba(X_test_scaled)[:, 1]
    
    print("Logistic Regression Metrics:")
    print(classification_report(y_test, lr_preds))
    print(f"ROC-AUC: {roc_auc_score(y_test, lr_probs):.4f}")
    
    print("\nTraining Random Forest...")
    rf = RandomForestClassifier(class_weight='balanced', n_estimators=200, random_state=42)
    rf.fit(X_train, y_train)
    rf_preds = rf.predict(X_test)
    rf_probs = rf.predict_proba(X_test)[:, 1]
    
    print("Random Forest Metrics:")
    print(classification_report(y_test, rf_preds))
    print(f"ROC-AUC: {roc_auc_score(y_test, rf_probs):.4f}")
    
    print("\nTraining XGBoost...")
    # Calculate scale_pos_weight for imbalance
    neg_count = sum(y_train == 0)
    pos_count = sum(y_train == 1)
    scale_pos_weight = neg_count / pos_count
    
    xgb = XGBClassifier(scale_pos_weight=scale_pos_weight, n_estimators=150, max_depth=5, learning_rate=0.08, random_state=42)
    xgb.fit(X_train, y_train)
    xgb_preds = xgb.predict(X_test)
    xgb_probs = xgb.predict_proba(X_test)[:, 1]
    
    print("XGBoost Metrics:")
    print(classification_report(y_test, xgb_preds))
    print(f"ROC-AUC: {roc_auc_score(y_test, xgb_probs):.4f}")
    
    # Select the best model based on F1 score on Churned (1) class
    lr_f1 = f1_score(y_test, lr_preds)
    rf_f1 = f1_score(y_test, rf_preds)
    xgb_f1 = f1_score(y_test, xgb_preds)
    
    models = {'Logistic Regression': (lr, lr_f1), 'Random Forest': (rf, rf_f1), 'XGBoost': (xgb, xgb_f1)}
    best_name = max(models, key=lambda k: models[k][1])
    best_model, best_f1 = models[best_name]
    print(f"\nBest model selected: {best_name} (F1 Score: {best_f1:.4f})")
    
    os.makedirs(MODEL_DIR, exist_ok=True)
    model_save_path = os.path.join(MODEL_DIR, "best_churn_model.joblib")
    
    model_payload = {
        'model_name': best_name,
        'model': best_model,
        'scaler': scaler if best_name == 'Logistic Regression' else None,
        'features': feature_cols
    }
    
    joblib.dump(model_payload, model_save_path)
    print(f"Model payload saved to {model_save_path}")
    
    os.makedirs(PLOT_DIR, exist_ok=True)
    
    plt.figure(figsize=(10, 6))
    if best_name == 'Logistic Regression':
        importances = np.abs(best_model.coef_[0])
    elif best_name == 'Random Forest':
        importances = best_model.feature_importances_
    else: # XGBoost
        importances = best_model.feature_importances_
        
    indices = np.argsort(importances)[::-1]
    sorted_features = [feature_cols[i] for i in indices]
    sorted_importances = importances[indices]
    
    plt.barh(sorted_features[:10][::-1], sorted_importances[:10][::-1], color='#3F51B5')
    plt.title('Top 10 Feature Importances in Churn Prediction')
    plt.xlabel('Importance Score')
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, 'feature_importance.png'))
    plt.close()
    
    feature_imp_df = pd.DataFrame({
        'Feature': feature_cols,
        'Importance': importances
    }).sort_values(by='Importance', ascending=False)
    feature_imp_df.to_csv(os.path.join(MODEL_DIR, 'feature_importances.csv'), index=False)
    print("Feature importances saved to backend/models/feature_importances.csv")

if __name__ == "__main__":
    train_and_evaluate()
