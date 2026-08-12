-- Advanced SQL Analytics Queries for CRM Dashboard
-- Dialect: SQLite (standard SQL compatible)

-- =====================================================================
-- 1. CUSTOMER SEGMENTATION (RFM Analysis)
-- =====================================================================
-- Explanation: Assigns Recency, Frequency, and Monetary scores (1-5) 
-- to each customer, then classifies them into target segments.
WITH rfm_base AS (
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        -- Recency: Days since last order relative to the end of our simulation (2026-06-01)
        JULIANDAY('2026-06-01') - JULIANDAY(MAX(o.order_date)) AS recency,
        -- Frequency: Count of completed orders
        COUNT(DISTINCT o.order_id) AS frequency,
        -- Monetary: Sum of all orders
        SUM(o.total_amount) AS monetary
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.status = 'Completed'
    GROUP BY c.customer_id
),
rfm_scores AS (
    SELECT 
        customer_id,
        customer_name,
        recency,
        frequency,
        monetary,
        -- Recency score: lower recency gets score 5, higher recency gets 1
        NTILE(5) OVER (ORDER BY recency DESC) AS r_score,
        -- Frequency score: higher frequency gets 5
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        -- Monetary score: higher spend gets 5
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
)
SELECT 
    customer_id,
    customer_name,
    recency,
    frequency,
    monetary,
    (r_score || f_score || m_score) AS rfm_combined,
    CASE 
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'VIP / Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customer'
        WHEN r_score >= 3 AND f_score < 3 THEN 'Promising New'
        WHEN r_score < 3 AND f_score >= 3 THEN 'At-Risk High Value'
        ELSE 'Hibernating / Lost'
    END AS customer_segment
FROM rfm_scores
LIMIT 100;


-- =====================================================================
-- 2. TOP CUSTOMERS BY REVENUE
-- =====================================================================
-- Explanation: Ranks customers by cumulative spend (LTV) and 
-- connects their assigned Customer Success Managers (CSMs).
SELECT 
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.email,
    c.status,
    s.plan_name AS current_plan,
    SUM(o.total_amount) AS total_spent,
    e.first_name || ' ' || e.last_name AS assigned_csm
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
LEFT JOIN subscriptions s ON c.customer_id = s.customer_id
LEFT JOIN employees e ON c.assigned_csm_id = e.employee_id
WHERE o.status = 'Completed'
GROUP BY c.customer_id
ORDER BY total_spent DESC
LIMIT 50;


-- =====================================================================
-- 3. REVENUE ANALYSIS (Monthly MRR Trend)
-- =====================================================================
-- Explanation: Summarizes monthly recurring revenue (MRR) based 
-- on order dates to see growth and contractions over time.
SELECT 
    strftime('%Y-%m', o.order_date) AS order_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.total_amount), 2) AS monthly_revenue,
    ROUND(AVG(o.total_amount), 2) AS average_order_value
FROM orders o
WHERE o.status = 'Completed'
GROUP BY order_month
ORDER BY order_month;


-- =====================================================================
-- 4. COHORT ANALYSIS (Monthly Retention Matrix)
-- =====================================================================
-- Explanation: Groups customers by join month (cohort) and tracks 
-- the percentage of active customers in subsequent months.
WITH cohort_sizes AS (
    -- Get the start cohort size for each registration month
    SELECT 
        strftime('%Y-%m', join_date) AS cohort_month,
        COUNT(customer_id) AS cohort_size
    FROM customers
    GROUP BY cohort_month
),
customer_orders_month AS (
    -- Extract distinct customer-order months
    SELECT DISTINCT
        c.customer_id,
        strftime('%Y-%m', c.join_date) AS cohort_month,
        strftime('%Y-%m', o.order_date) AS order_month,
        -- Calculate month offset since join date
        ( (strftime('%Y', o.order_date) - strftime('%Y', c.join_date)) * 12 ) +
        ( strftime('%m', o.order_date) - strftime('%m', c.join_date) ) AS month_number
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.status = 'Completed'
)
SELECT 
    com.cohort_month,
    cs.cohort_size,
    com.month_number,
    COUNT(DISTINCT com.customer_id) AS active_customers,
    ROUND((COUNT(DISTINCT com.customer_id) * 100.0) / cs.cohort_size, 2) AS retention_percentage
FROM customer_orders_month com
JOIN cohort_sizes cs ON com.cohort_month = cs.cohort_month
GROUP BY com.cohort_month, com.month_number
ORDER BY com.cohort_month, com.month_number;


-- =====================================================================
-- 5. CHURN DETECTION (Monthly Churn Trends)
-- =====================================================================
-- Explanation: Calculates the percentage of active customer base 
-- that churned during each calendar month.
WITH monthly_active AS (
    SELECT 
        m.month_date,
        (SELECT COUNT(*) FROM customers c 
         WHERE c.join_date <= m.month_date 
           AND (c.status = 'Active' OR c.churn_date > m.month_date)) AS active_at_start
    FROM (
        -- Generate distinct calendar months
        SELECT DISTINCT strftime('%Y-%m-01', order_date) AS month_date FROM orders
    ) m
),
monthly_churned AS (
    SELECT 
        strftime('%Y-%m-01', churn_date) AS month_date,
        COUNT(*) AS churned_count
    FROM customers
    WHERE status = 'Churned'
    GROUP BY month_date
)
SELECT 
    ma.month_date AS calendar_month,
    ma.active_at_start,
    COALESCE(mc.churned_count, 0) AS churned_count,
    ROUND((COALESCE(mc.churned_count, 0) * 100.0) / ma.active_at_start, 2) AS churn_rate_pct
FROM monthly_active ma
LEFT JOIN monthly_churned mc ON ma.month_date = mc.month_date
WHERE ma.active_at_start > 0
ORDER BY calendar_month;


-- =====================================================================
-- 6. RETENTION ANALYSIS BY TENURE
-- =====================================================================
-- Explanation: Groups customer status by tenure length in months 
-- to analyze when churn peaks in the customer lifecycle.
SELECT 
    CASE 
        WHEN tenure_months < 3 THEN '0-3 Months'
        WHEN tenure_months >= 3 AND tenure_months < 6 THEN '3-6 Months'
        WHEN tenure_months >= 6 AND tenure_months < 12 THEN '6-12 Months'
        WHEN tenure_months >= 12 AND tenure_months < 24 THEN '1-2 Years'
        ELSE '2+ Years'
    END AS tenure_bracket,
    COUNT(customer_id) AS total_customers,
    SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS churned_count,
    ROUND(SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) * 100.0 / COUNT(customer_id), 2) AS retention_rate_pct
FROM subscriptions
GROUP BY tenure_bracket
ORDER BY tenure_bracket;


-- =====================================================================
-- 7. REPEAT PURCHASE RATE
-- =====================================================================
-- Explanation: The percentage of unique customers who made 
-- more than 1 purchase (excluding initial setup).
SELECT 
    COUNT(customer_id) AS total_customers,
    SUM(CASE WHEN purchase_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(SUM(CASE WHEN purchase_count > 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(customer_id), 2) AS repeat_purchase_rate_pct
FROM (
    SELECT customer_id, COUNT(order_id) AS purchase_count
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
);


-- =====================================================================
-- 8. CUSTOMER LIFETIME VALUE (CLV) BY PLAN
-- =====================================================================
-- Explanation: Calculates the average historical CLV of customers 
-- segmented by subscription tier.
SELECT 
    s.plan_name AS subscription_tier,
    COUNT(DISTINCT c.customer_id) AS customer_count,
    ROUND(SUM(o.total_amount), 2) AS total_revenue,
    ROUND(AVG(sub_revenue.total_spent), 2) AS avg_clv_per_customer
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
JOIN orders o ON c.customer_id = o.customer_id
JOIN (
    SELECT customer_id, SUM(total_amount) AS total_spent
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
) sub_revenue ON c.customer_id = sub_revenue.customer_id
WHERE o.status = 'Completed'
GROUP BY s.plan_name;


-- =====================================================================
-- 9. CAMPAIGN EFFECTIVENESS & ROI
-- =====================================================================
-- Explanation: Calculates the return on investment and conversion rates 
-- for each marketing outreach campaign.
SELECT 
    c.campaign_name,
    c.channel,
    c.budget,
    COUNT(cm.customer_id) AS targeted_customers,
    SUM(CASE WHEN cm.response_status = 'Converted' THEN 1 ELSE 0 END) AS converted_customers,
    ROUND(SUM(CASE WHEN cm.response_status = 'Converted' THEN 1 ELSE 0 END) * 100.0 / COUNT(cm.customer_id), 2) AS conversion_rate_pct,
    SUM(cm.revenue_generated) AS campaign_revenue,
    ROUND((SUM(cm.revenue_generated) - c.budget) * 100.0 / c.budget, 2) AS roi_percentage
FROM campaigns c
LEFT JOIN campaign_members cm ON c.campaign_id = cm.campaign_id
GROUP BY c.campaign_id;


-- =====================================================================
-- 10. IMPACT OF SUPPORT TICKETS & RESOLUTION TIMES ON CHURN
-- =====================================================================
-- Explanation: Correlates the average support ticket resolution 
-- times and total tickets filed against customer churn.
SELECT 
    c.status AS customer_status,
    COUNT(DISTINCT c.customer_id) AS customer_count,
    COUNT(t.ticket_id) AS total_support_tickets,
    ROUND(AVG(t.resolution_time_hours), 2) AS avg_resolution_time_hours,
    ROUND(COUNT(t.ticket_id) * 1.0 / COUNT(DISTINCT c.customer_id), 2) AS tickets_per_customer
FROM customers c
LEFT JOIN support_tickets t ON c.customer_id = t.customer_id
GROUP BY c.status;
