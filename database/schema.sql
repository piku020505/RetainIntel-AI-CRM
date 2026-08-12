-- CRM Database Schema Definition (SQLite compatible)

-- 1. Employees Table (CSM Agents, support reps)
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    department TEXT NOT NULL,
    hire_date DATE NOT NULL,
    status TEXT DEFAULT 'Active'
);

-- 2. Customers Table
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    gender TEXT,
    age INTEGER,
    city TEXT,
    country TEXT DEFAULT 'India',
    join_date DATE NOT NULL,
    status TEXT DEFAULT 'Active', -- 'Active', 'Churned'
    churn_date DATE,
    assigned_csm_id INTEGER,
    FOREIGN KEY (assigned_csm_id) REFERENCES employees(employee_id)
);

-- 3. Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    sku TEXT UNIQUE NOT NULL,
    price REAL NOT NULL,
    cost REAL NOT NULL
);

-- 4. Subscriptions Table (SaaS / Recurring plans)
CREATE TABLE IF NOT EXISTS subscriptions (
    subscription_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    plan_name TEXT NOT NULL, -- 'Basic', 'Pro', 'Enterprise'
    status TEXT NOT NULL,    -- 'Active', 'Cancelled', 'Paused'
    monthly_price REAL NOT NULL,
    billing_cycle TEXT DEFAULT 'Monthly',
    start_date DATE NOT NULL,
    end_date DATE,
    tenure_months INTEGER DEFAULT 0,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 5. Orders Table
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    order_date DATE NOT NULL,
    total_amount REAL NOT NULL,
    status TEXT DEFAULT 'Completed', -- 'Completed', 'Cancelled', 'Refunded'
    payment_method TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 6. Order Items Table
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    total_price REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 7. Interactions Table (Touchpoints)
CREATE TABLE IF NOT EXISTS interactions (
    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    interaction_date DATETIME NOT NULL,
    interaction_type TEXT NOT NULL, -- 'Website Login', 'Email Open', 'Email Click', 'Call', 'Chat'
    channel TEXT NOT NULL,           -- 'Web', 'Email', 'Phone', 'Chat'
    details TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 8. Campaigns Table (Marketing outreach)
CREATE TABLE IF NOT EXISTS campaigns (
    campaign_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_name TEXT NOT NULL,
    channel TEXT NOT NULL, -- 'Email', 'SMS', 'Google Ads', 'LinkedIn Ads'
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    budget REAL NOT NULL,
    status TEXT DEFAULT 'Completed'
);

-- 9. Campaign Members (Outreach recipient tracking)
CREATE TABLE IF NOT EXISTS campaign_members (
    campaign_member_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    sent_date DATE NOT NULL,
    response_status TEXT NOT NULL, -- 'Sent', 'Opened', 'Clicked', 'Converted', 'Bounced'
    revenue_generated REAL DEFAULT 0.0,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(campaign_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 10. Support Tickets (Help Desk)
CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    assigned_employee_id INTEGER,
    ticket_title TEXT NOT NULL,
    priority TEXT NOT NULL, -- 'Low', 'Medium', 'High', 'Urgent'
    status TEXT DEFAULT 'Open', -- 'Open', 'In Progress', 'Resolved', 'Closed'
    created_date DATETIME NOT NULL,
    resolved_date DATETIME,
    resolution_time_hours REAL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (assigned_employee_id) REFERENCES employees(employee_id)
);

-- 11. Complaints Table (Official complaints)
CREATE TABLE IF NOT EXISTS complaints (
    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    complaint_date DATE NOT NULL,
    category TEXT NOT NULL, -- 'Billing', 'Service Outage', 'Product Bug', 'Customer Support', 'Feature Request'
    severity TEXT NOT NULL, -- 'Low', 'Medium', 'High'
    status TEXT DEFAULT 'Open', -- 'Open', 'Resolved'
    details TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 12. Feedback Table (Surveys)
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    survey_date DATE NOT NULL,
    nps_score INTEGER,  -- 0 to 10
    csat_score INTEGER, -- 1 to 5
    comments TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
