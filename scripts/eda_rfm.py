import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

DB_PATH = os.path.join("database", "crm_database.db")
OUTPUT_DIR = os.path.join("documentation", "plots")

def load_data():
    """Connects to SQLite database and pulls down tables into Pandas dataframes."""
    print("Connecting to database and loading data...")
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Please run generate_data.py first.")
        
    conn = sqlite3.connect(DB_PATH)
    
    df_customers = pd.read_sql_query("SELECT * FROM customers", conn)
    df_orders = pd.read_sql_query("SELECT * FROM orders", conn)
    df_subscriptions = pd.read_sql_query("SELECT * FROM subscriptions", conn)
    df_tickets = pd.read_sql_query("SELECT * FROM support_tickets", conn)
    df_complaints = pd.read_sql_query("SELECT * FROM complaints", conn)
    df_feedback = pd.read_sql_query("SELECT * FROM feedback", conn)
    
    conn.close()
    return df_customers, df_orders, df_subscriptions, df_tickets, df_complaints, df_feedback

def perform_rfm_analysis(df_orders):
    """Calculates RFM metrics and assigns segments based on quantiles."""
    print("Performing RFM Analysis...")
    study_date = pd.to_datetime('2026-06-01')
    
    df_orders['order_date'] = pd.to_datetime(df_orders['order_date'])
    
    df_completed = df_orders[df_orders['status'] == 'Completed']
    
    rfm = df_completed.groupby('customer_id').agg({
        'order_date': lambda x: (study_date - x.max()).days, # Recency
        'order_id': 'count', # Frequency
        'total_amount': 'sum' # Monetary
    }).rename(columns={
        'order_date': 'Recency',
        'order_id': 'Frequency',
        'total_amount': 'Monetary'
    })
    
    r_bins = [0, 30, 90, 180, 365, np.inf]
    rfm['R_Score'] = pd.cut(rfm['Recency'], bins=r_bins, labels=[5, 4, 3, 2, 1], right=False).astype(int)
    
    # Frequency: higher frequency is better (gets score 5)
    f_bins = [0, 2, 5, 10, 20, np.inf]
    rfm['F_Score'] = pd.cut(rfm['Frequency'], bins=f_bins, labels=[1, 2, 3, 4, 5], right=False).astype(int)
    
    m_quantiles = rfm['Monetary'].quantile([0.2, 0.4, 0.6, 0.8]).tolist()
    m_bins = [0] + m_quantiles + [np.inf]
    rfm['M_Score'] = pd.cut(rfm['Monetary'], bins=m_bins, labels=[1, 2, 3, 4, 5], right=False).astype(int)
    
    def map_segment(row):
        r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
        if r >= 4 and f >= 4 and m >= 4:
            return "VIP / Champions"
        elif r >= 3 and f >= 3:
            return "Loyal Customer"
        elif r >= 3 and f < 3:
            return "Promising New"
        elif r < 3 and f >= 3:
            return "At-Risk High Value"
        else:
            return "Hibernating / Lost"
            
    rfm['Segment'] = rfm.apply(map_segment, axis=1)
    
    print("RFM Segment distribution:")
    print(rfm['Segment'].value_counts())
    return rfm

def generate_eda_plots(df_customers, df_orders, df_tickets, rfm):
    """Generates charts for reporting and visualization."""
    print("Generating EDA Plots...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    plt.figure(figsize=(10, 6))
    segment_counts = rfm['Segment'].value_counts()
    colors = ['#3F51B5', '#009688', '#FFC107', '#E91E63', '#9E9E9E']
    plt.bar(segment_counts.index, segment_counts.values, color=colors[:len(segment_counts)])
    plt.title('Customer Segments Distribution')
    plt.xlabel('Customer Segment')
    plt.ylabel('Count')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'segment_distribution.png'))
    plt.close()
    
    # Plot 2: Recency vs Frequency vs Monetary Scatter
    plt.figure(figsize=(10, 6))
    for segment in rfm['Segment'].unique():
        subset = rfm[rfm['Segment'] == segment]
        plt.scatter(subset['Recency'], subset['Frequency'], s=subset['Monetary']*0.1, label=segment, alpha=0.6)
    plt.title('Recency vs Frequency (Bubble size = Monetary Value)')
    plt.xlabel('Recency (Days since last order)')
    plt.ylabel('Frequency (Order Count)')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'rfm_bubble_scatter.png'))
    plt.close()
    
    # Plot 3: Churn by Gender & Age
    plt.figure(figsize=(10, 6))
    churn_by_gender = df_customers.groupby(['gender', 'status']).size().unstack()
    churn_by_gender.plot(kind='bar', stacked=True, color=['#009688', '#E91E63'], ax=plt.gca())
    plt.title('Customer Count by Gender & Churn Status')
    plt.xlabel('Gender')
    plt.ylabel('Customer Count')
    plt.legend(['Active', 'Churned'])
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'churn_by_gender.png'))
    plt.close()
    
    # Plot 4: Age Distribution of Churn
    plt.figure(figsize=(10, 6))
    plt.hist(df_customers[df_customers['status'] == 'Active']['age'], bins=20, alpha=0.5, label='Active', color='#009688')
    plt.hist(df_customers[df_customers['status'] == 'Churned']['age'], bins=20, alpha=0.5, label='Churned', color='#E91E63')
    plt.title('Age Distribution by Churn Status')
    plt.xlabel('Age')
    plt.ylabel('Count')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'age_distribution_churn.png'))
    plt.close()
    
    print(f"All EDA visualizations successfully saved to {OUTPUT_DIR}")

def run_pipeline():
    df_customers, df_orders, df_subscriptions, df_tickets, df_complaints, df_feedback = load_data()
    
    print("\n=== SYSTEM OVERVIEW STATS ===")
    print(f"Total customers: {len(df_customers)}")
    print(f"Active customers: {len(df_customers[df_customers['status'] == 'Active'])}")
    print(f"Churned customers: {len(df_customers[df_customers['status'] == 'Churned'])}")
    churn_rate = (len(df_customers[df_customers['status'] == 'Churned']) / len(df_customers)) * 100
    print(f"Overall Churn Rate: {churn_rate:.2f}%")
    
    rfm = perform_rfm_analysis(df_orders)
    generate_eda_plots(df_customers, df_orders, df_tickets, rfm)
    
    # Export RFM summaries to csv for later backend usage if needed
    rfm.to_csv(os.path.join("database", "rfm_segments.csv"))
    print("RFM results saved to database/rfm_segments.csv")

if __name__ == "__main__":
    run_pipeline()
