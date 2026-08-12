import sqlite3
import random
from datetime import datetime, timedelta
import os
import math

# Set random seed for reproducibility
random.seed(42)

DB_PATH = os.path.join("database", "crm_database.db")
SCHEMA_PATH = os.path.join("database", "schema.sql")

def init_db():
    """Reads schema.sql and initializes the database."""
    print("Initializing Database...")
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    with open(SCHEMA_PATH, "r") as f:
        schema_sql = f.read()
    
    cursor.executescript(schema_sql)
    conn.commit()
    conn.close()
    print("Database tables created successfully.")

def generate_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("Generating Employees...")
    depts = ["Customer Success", "Technical Support", "Billing & Finance", "Operations"]
    first_names = ["Rajesh", "Priya", "Vikram", "Neha", "Arvind", "Anjali", "Suresh", "Kirti", "Amit", "Deepa",
                   "Ramesh", "Pooja", "Sunil", "Aarati", "Anil", "Meena", "Sanjay", "Shalini", "Vijay", "Ritu",
                   "Harish", "Kavitha", "Dinesh", "Jyothi", "Manoj", "Swati", "Kishore", "Divya", "Pradeep", "Rekha"]
    last_names = ["Sharma", "Patel", "Kumar", "Singh", "Gupta", "Verma", "Mehta", "Malhotra", "Reddy", "Joshi",
                  "Iyer", "Nair", "Rao", "Choudhury", "Das", "Banerjee", "Chatterjee", "Sen", "Bose", "Mishra",
                  "Pandey", "Trivedi", "Pathak", "Dubey", "Shukla", "Deshmukh", "Kulkarni", "Patil", "Bhat", "Shah"]
    
    employees = []
    for i in range(30):
        fn = first_names[i]
        ln = last_names[i]
        email = f"{fn.lower()}.{ln.lower()}@crmplatform.com"
        dept = random.choice(depts)
        hire_date = (datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
        employees.append((fn, ln, email, dept, hire_date, "Active"))
        
    cursor.executemany(
        "INSERT INTO employees (first_name, last_name, email, department, hire_date, status) VALUES (?, ?, ?, ?, ?, ?)",
        employees
    )
    
    print("Generating Products...")
    products = [
        ("Basic Plan", "Subscription", "SUB-BASIC-001", 29.00, 10.00),
        ("Pro Plan", "Subscription", "SUB-PRO-001", 79.00, 25.00),
        ("Enterprise Plan", "Subscription", "SUB-ENT-001", 299.00, 90.00),
        ("Premium Support Add-on", "Add-on", "ADD-SUPPORT-002", 49.00, 15.00),
        ("Custom API Access Add-on", "Add-on", "ADD-API-003", 99.00, 20.00),
        ("Advanced Security Pack", "Add-on", "ADD-SEC-004", 39.00, 8.00)
    ]
    cursor.executemany(
        "INSERT INTO products (product_name, category, sku, price, cost) VALUES (?, ?, ?, ?, ?)",
        products
    )
    
    print("Generating Campaigns...")
    campaign_data = [
        ("Q3 Growth Email Newsletter", "Email", "2024-07-01", "2024-07-31", 1200.00),
        ("Black Friday Double discount", "SMS", "2024-11-20", "2024-11-30", 3500.00),
        ("Google Ads Search Retention Campaign", "Google Ads", "2025-01-10", "2025-02-28", 8000.00),
        ("LinkedIn Enterprise Expansion outreach", "LinkedIn Ads", "2025-03-01", "2025-04-30", 15000.00),
        ("Summer Re-engagement SMS blast", "SMS", "2025-05-15", "2025-05-30", 2500.00),
        ("Q1 Reactivation Email series", "Email", "2026-01-15", "2026-02-15", 1500.00)
    ]
    cursor.executemany(
        "INSERT INTO campaigns (campaign_name, channel, start_date, end_date, budget, status) VALUES (?, ?, ?, ?, ?, 'Completed')",
        campaign_data
    )
    
    print("Generating 10,000+ Customers & Transactions...")
    cities = [
        ("Mumbai", "India"), ("Delhi", "India"), ("Bengaluru", "India"), ("Hyderabad", "India"), ("Ahmedabad", "India"),
        ("Chennai", "India"), ("Kolkata", "India"), ("Pune", "India"), ("Jaipur", "India"), ("Surat", "India"),
        ("Lucknow", "India"), ("Kanpur", "India"), ("Nagpur", "India"), ("Indore", "India"), ("Thane", "India")
    ]
    
    # Pool of realistic names for generating 10,200 customers
    first_name_pool = ["Aarav", "Aditya", "Advait", "Amit", "Ananya", "Arjun", "Akash", "Aisha", "Aayush", "Anjali",
                       "Bhavya", "Dev", "Dhruv", "Divya", "Gaurav", "Harsh", "Ishaan", "Isha", "Kabir", "Karan",
                       "Kavya", "Madhav", "Manish", "Meera", "Neha", "Nikhil", "Parth", "Pranav", "Pooja", "Rahul",
                       "Riya", "Rohan", "Rohit", "Sanjay", "Shreya", "Siddharth", "Sneha", "Tanvi", "Uday", "Varun",
                       "Vihaan", "Vijay", "Vikram", "Yash", "Yuvraj", "Deepak", "Sunita", "Rajesh", "Kiran", "Suresh"]
    
    last_name_pool = ["Sharma", "Patel", "Kumar", "Singh", "Gupta", "Verma", "Mehta", "Malhotra", "Reddy", "Joshi",
                      "Iyer", "Nair", "Rao", "Choudhury", "Das", "Banerjee", "Chatterjee", "Sen", "Bose", "Mishra",
                      "Pandey", "Trivedi", "Pathak", "Dubey", "Shukla", "Deshmukh", "Kulkarni", "Patil", "Bhat", "Shah",
                      "Gale", "Shetty", "Pillai", "Menon", "Kapoor", "Khan", "Naik", "Roy", "Sinha", "Saxena",
                      "Soni", "Bansal", "Goel", "Garg", "Jain", "Bhatia", "Anand", "Gill", "Dhillon", "Saini"]
    
    csm_ids = [r[0] for r in cursor.execute("SELECT employee_id FROM employees WHERE department = 'Customer Success'").fetchall()]
    
    customers = []
    subscriptions = []
    orders = []
    order_items = []
    interactions = []
    complaints = []
    support_tickets = []
    campaign_members_list = []
    feedbacks = []
    
    start_timeline = datetime(2024, 6, 1)
    end_timeline = datetime(2026, 6, 1) # 2-year simulation period
    
    total_customers_to_generate = 10500
    
    c_id = 1
    sub_id = 1
    o_id = 1
    oi_id = 1
    int_id = 1
    comp_id = 1
    t_id = 1
    cm_id = 1
    fb_id = 1
    
    for i in range(total_customers_to_generate):
        fn = random.choice(first_name_pool)
        ln = random.choice(last_name_pool)
        # Append unique number to guarantee email uniqueness
        email = f"{fn.lower()}.{ln.lower()}{i+1000}@example.com"
        phone = f"+91-{random.randint(7000,9999)}-{random.randint(100000,999999)}"
        gender = random.choice(["Male", "Female", "Non-Binary"])
        age = random.randint(18, 70)
        city, country = random.choice(cities)
        
        join_days = random.randint(0, 700)
        join_date = start_timeline + timedelta(days=join_days)
        
        plan_choice = random.choices(["Basic", "Pro", "Enterprise"], weights=[0.5, 0.4, 0.1])[0]
        if plan_choice == "Basic":
            plan_price = 29.00
            prod_id = 1
        elif plan_choice == "Pro":
            plan_price = 79.00
            prod_id = 2
        else:
            plan_price = 299.00
            prod_id = 3
            
        csm = random.choice(csm_ids)
        
        # Determine features that drive Churn Probability
        # Higher churn probability metrics:
        # Let's assign an inherent churn risk modifier for this customer
        # We will use this to generate their interaction and ticket history, and if they do churn, we set status='Churned'
        churn_trigger_score = random.random() # 0 to 1
        # Certain demographics have higher churn (e.g. Basic plan has higher baseline churn)
        baseline_churn_prob = 0.12 if plan_choice == "Basic" else (0.07 if plan_choice == "Pro" else 0.04)
        
        complaint_count = 0
        avg_res_time = 12.0
        nps_val = random.choices([10, 9, 8, 7, 5, 3], weights=[0.4, 0.3, 0.15, 0.08, 0.04, 0.03])[0]
        
        # Churn risk increases with trigger score
        is_churner = False
        if churn_trigger_score < (baseline_churn_prob * 2.5):
            is_churner = True
            complaint_count = random.randint(1, 4)
            avg_res_time = random.uniform(30.0, 72.0) # long ticket resolutions
            nps_val = random.choice([2, 3, 4, 5, 6]) # detractors
            
        status = "Active"
        churn_date_str = None
        tenure_days = (end_timeline - join_date).days
        
        if is_churner and tenure_days > 60:
            status = "Churned"
            # Churned date happens somewhere after registration but before end of timeline
            churn_days_after_join = random.randint(30, min(tenure_days, 600))
            churn_date = join_date + timedelta(days=churn_days_after_join)
            churn_date_str = churn_date.strftime("%Y-%m-%d")
            active_limit_date = churn_date
            tenure_months_val = max(1, int(churn_days_after_join / 30.0))
        else:
            status = "Active"
            active_limit_date = end_timeline
            tenure_months_val = max(1, int(tenure_days / 30.0))
            
        customers.append((c_id, fn, ln, email, phone, gender, age, city, country, join_date.strftime("%Y-%m-%d"), status, churn_date_str, csm))
        
        subscriptions.append((c_id, plan_choice, "Cancelled" if status == "Churned" else "Active", plan_price, "Monthly", join_date.strftime("%Y-%m-%d"), churn_date_str, tenure_months_val))
        
        for m in range(tenure_months_val):
            order_d = join_date + timedelta(days=m*30)
            if order_d > active_limit_date:
                break
            
            orders.append((o_id, c_id, order_d.strftime("%Y-%m-%d"), plan_price, "Completed", random.choice(["Credit Card", "PayPal", "Bank Transfer"])))
            order_items.append((o_id, prod_id, 1, plan_price, plan_price))
            o_id += 1
            
            if random.random() < 0.15:
                aux_choice = random.choice([4, 5, 6]) # add-ons
                aux_price = products[aux_choice-1][3]
                orders.append((o_id, c_id, order_d.strftime("%Y-%m-%d"), aux_price, "Completed", random.choice(["Credit Card", "PayPal", "Bank Transfer"])))
                order_items.append((o_id, aux_choice, 1, aux_price, aux_price))
                o_id += 1
                
        # Churners drop login frequency in their final month.
        for m in range(tenure_months_val):
            month_start = join_date + timedelta(days=m*30)
            if month_start > active_limit_date:
                break
                
            # Compute frequency based on status and distance from churn
            logins_count = random.randint(8, 22)
            if status == "Churned" and m == (tenure_months_val - 1):
                # final month before churn - steep drop
                logins_count = random.randint(0, 3)
                
            for _ in range(logins_count):
                int_date = month_start + timedelta(days=random.randint(0, 28), hours=random.randint(8, 20))
                if int_date > active_limit_date:
                    continue
                interactions.append((c_id, int_date.strftime("%Y-%m-%d %H:%M:%S"), "Website Login", "Web", "User successfully authenticated"))
                
            emails_sent = random.randint(2, 6)
            for _ in range(emails_sent):
                int_date = month_start + timedelta(days=random.randint(0, 28))
                if int_date > active_limit_date:
                    continue
                
                # Churner opens less
                open_prob = 0.2 if (status == "Churned" and m == (tenure_months_val - 1)) else 0.6
                if random.random() < open_prob:
                    interactions.append((c_id, int_date.strftime("%Y-%m-%d %H:%M:%S"), "Email Open", "Email", "Campaign newsletter opened"))
                    if random.random() < 0.3:
                        interactions.append((c_id, (int_date + timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S"), "Email Click", "Email", "Link clicked in newsletter"))
                        
        # Churners have high complaint rate and support tickets
        if complaint_count > 0:
            for c_idx in range(complaint_count):
                comp_d = join_date + timedelta(days=random.randint(15, tenure_days if status == "Active" else churn_days_after_join))
                if comp_d > active_limit_date:
                    comp_d = active_limit_date - timedelta(days=1)
                
                cat = random.choice(["Billing", "Service Outage", "Product Bug", "Customer Support"])
                sev = "High" if is_churner else random.choice(["Low", "Medium"])
                comp_status = "Resolved" if (not is_churner or random.random() < 0.4) else "Open"
                
                complaints.append((c_id, comp_d.strftime("%Y-%m-%d"), cat, sev, comp_status, f"Customer filed complaint regarding {cat}"))
                
                support_agents = [r[0] for r in cursor.execute("SELECT employee_id FROM employees WHERE department = 'Technical Support'").fetchall()]
                agent = random.choice(support_agents)
                
                res_hours = avg_res_time + random.uniform(-10.0, 10.0)
                res_date_str = None
                ticket_status = "Open"
                if comp_status == "Resolved":
                    ticket_status = "Resolved"
                    res_date = comp_d + timedelta(hours=res_hours)
                    res_date_str = res_date.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    res_hours = None
                    
                support_tickets.append((c_id, agent, f"Issue: {cat} complaint", "High" if sev == "High" else "Medium", ticket_status, comp_d.strftime("%Y-%m-%d %H:%M:%S"), res_date_str, res_hours))
                
        # Satisfied customer occasional normal support tickets
        if not is_churner and random.random() < 0.15:
            ticket_d = join_date + timedelta(days=random.randint(10, max(11, tenure_days)))
            support_agents = [r[0] for r in cursor.execute("SELECT employee_id FROM employees WHERE department = 'Technical Support'").fetchall()]
            agent = random.choice(support_agents)
            res_hours = random.uniform(2.0, 15.0)
            res_date = ticket_d + timedelta(hours=res_hours)
            
            support_tickets.append((c_id, agent, "General product usage inquiry", "Low", "Resolved", ticket_d.strftime("%Y-%m-%d %H:%M:%S"), res_date.strftime("%Y-%m-%d %H:%M:%S"), res_hours))

        for camp_id_val in range(1, 7):
            camp_start = datetime.strptime(campaign_data[camp_id_val-1][2], "%Y-%m-%d")
            if join_date < camp_start + timedelta(days=30):
                if random.random() < 0.35:
                    sent_d = camp_start + timedelta(days=random.randint(1, 10))
                    if sent_d > active_limit_date:
                        continue
                    
                    resp = "Sent"
                    rev = 0.0
                    rand = random.random()
                    if is_churner:
                        if rand < 0.1:
                            resp = "Opened"
                    else:
                        if rand < 0.15:
                            resp = "Converted"
                            rev = plan_price * 0.15 # small expansion value
                        elif rand < 0.4:
                            resp = "Clicked"
                        elif rand < 0.8:
                            resp = "Opened"
                            
                    campaign_members_list.append((camp_id_val, c_id, sent_d.strftime("%Y-%m-%d"), resp, rev))
                    
        # Standard customer survey once a year or after a ticket
        if tenure_days > 180:
            survey_d = join_date + timedelta(days=random.randint(90, min(tenure_days, 500)))
            if survey_d <= active_limit_date:
                feedbacks.append((c_id, survey_d.strftime("%Y-%m-%d"), nps_val, 4 if nps_val >= 8 else (3 if nps_val >= 7 else 2), "No comment" if nps_val > 7 else "Difficult experience with setup and support"))
                
        c_id += 1
        
    print(f"Inserting {len(customers)} Customers...")
    cursor.executemany(
        "INSERT INTO customers (customer_id, first_name, last_name, email, phone, gender, age, city, country, join_date, status, churn_date, assigned_csm_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        customers
    )
    
    print(f"Inserting {len(subscriptions)} Subscriptions...")
    cursor.executemany(
        "INSERT INTO subscriptions (customer_id, plan_name, status, monthly_price, billing_cycle, start_date, end_date, tenure_months) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        subscriptions
    )
    
    print(f"Inserting {len(orders)} Orders...")
    cursor.executemany(
        "INSERT INTO orders (order_id, customer_id, order_date, total_amount, status, payment_method) VALUES (?, ?, ?, ?, ?, ?)",
        orders
    )
    
    print(f"Inserting {len(order_items)} Order Items...")
    cursor.executemany(
        "INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price) VALUES (?, ?, ?, ?, ?)",
        order_items
    )
    
    print(f"Inserting {len(interactions)} Interactions...")
    cursor.executemany(
        "INSERT INTO interactions (customer_id, interaction_date, interaction_type, channel, details) VALUES (?, ?, ?, ?, ?)",
        interactions
    )
    
    print(f"Inserting {len(complaints)} Complaints...")
    cursor.executemany(
        "INSERT INTO complaints (customer_id, complaint_date, category, severity, status, details) VALUES (?, ?, ?, ?, ?, ?)",
        complaints
    )
    
    print(f"Inserting {len(support_tickets)} Support Tickets...")
    cursor.executemany(
        "INSERT INTO support_tickets (customer_id, assigned_employee_id, ticket_title, priority, status, created_date, resolved_date, resolution_time_hours) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        support_tickets
    )
    
    print(f"Inserting {len(campaign_members_list)} Campaign Members...")
    cursor.executemany(
        "INSERT INTO campaign_members (campaign_id, customer_id, sent_date, response_status, revenue_generated) VALUES (?, ?, ?, ?, ?)",
        campaign_members_list
    )
    
    print(f"Inserting {len(feedbacks)} Feedbacks...")
    cursor.executemany(
        "INSERT INTO feedback (customer_id, survey_date, nps_score, csat_score, comments) VALUES (?, ?, ?, ?, ?)",
        feedbacks
    )
    
    conn.commit()
    conn.close()
    print("Database generation completed successfully!")

if __name__ == "__main__":
    init_db()
    generate_data()
