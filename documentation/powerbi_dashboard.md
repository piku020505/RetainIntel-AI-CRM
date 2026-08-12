# Power BI Dashboard Specification & Wireframes

This document details the visual layouts, charts, filters, KPI cards, and custom DAX formulas required to build the 8-page Power BI CRM Analytics Dashboard.

---

## Color Palette & Visual Theme
- **Theme:** Modern Slate & Vibrant Indigo (Glassmorphic dashboard feel)
- **Primary Color:** Deep Indigo (`#3F51B5` / `rgb(63, 81, 181)`)
- **Secondary Accent:** Teal / Emerald Green (`#009688` / `rgb(0, 150, 136)`)
- **Warning / Alert:** Amber Yellow (`#FFC107`) & Crimson Red (`#E91E63`)
- **Background:** Crisp Light Gray (`#F5F7FA`) or Sleek Dark Mode (Slate `#1E293B`)
- **Typography:** **Inter** or **Segoe UI** (Clear sans-serif hierarchy)

---

## Page-by-Page Layouts and Wireframes

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ PAGE 1: EXECUTIVE OVERVIEW                                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ [Slicers: Date Range, Region, Plan Type, Industry Class]                    │
├─────────────────────────────────────────────────────────────────────────────┤
│ [KPI: MRR]        [KPI: Active Cust]   [KPI: Churn Rate]   [KPI: Avg CSAT]  │
│ $450K (+8.2%)     8,420 (-1.2%)        2.8% (+0.4%)        4.2 / 5.0        │
├───────────────────────────────┬─────────────────────────────────────────────┤
│ Monthly MRR & Customer Trend  │ Revenue Contribution by Customer Segment    │
│ [Line Chart]                  │ [Donut Chart]                               │
├───────────────────────────────┴─────────────────────────────────────────────┤
│ Support Queue & Complaints Volume Over Time [Stacked Area Chart]            │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Page 1: Executive Overview
- **Objective:** Give C-level executives a high-level health check of MRR, total customer base, overall churn, and general customer happiness.
- **KPI Cards:**
  - Total Monthly Recurring Revenue (MRR)
  - Active Customers
  - Churn Rate (%)
  - Net Promoter Score (NPS) / Average CSAT
- **Visuals:**
  - **MRR & Customer Growth (Line & Stacked Column Chart):** X-axis: Month, Y-axis 1: MRR, Y-axis 2: Total Customers.
  - **Revenue by Customer Segment (Donut Chart):** VIP, Loyal, Mid-Tier, New, At-Risk.
  - **Ticket Heatmap (Matrix visual):** Rows: Complaint Category, Columns: Severity, Values: Ticket Count.
- **Filters/Slicers:** Date Range, Subscription Type, Region.

### Page 2: Customer Segmentation (RFM Desk)
- **Objective:** Track the size, value, and movement of different RFM segments.
- **Visuals:**
  - **RFM Treemap:** Visualizes the proportion of customers in segments like Champions, Loyal, Hibernating, About to Sleep.
  - **Monetary vs. Recency (Scatter Plot):** X-axis: Days since last purchase (Recency), Y-axis: Total Spend (Monetary), Size of bubble: Purchase Frequency.
  - **Segment Value Analysis (Clustered Column Chart):** X-axis: Segment Name, Y-axis: Average Ticket Size & Count of Customers.
- **Filters/Slicers:** RFM Tier, Country, Registration Year.

### Page 3: Churn Analytics
- **Objective:** Focus specifically on customers who are dropping off, mapping demographics and behaviors.
- **KPI Cards:**
  - Total Churners
  - Churn Rate % (vs. Prior Month)
  - Lost Revenue impact (MRR Leakage)
- **Visuals:**
  - **Churn Rate by Tenure Bin (Bar Chart):** Under 3 Months, 3-6 Months, 6-12 Months, 1-2 Years, 2+ Years.
  - **Churn by Interaction Metrics (Scatter Plot):** X-axis: Average Interactions last 30 days, Y-axis: Average Support Tickets Open.
  - **Top Churn Drivers (Key Influencers Visual):** Analyzes what factors influence Customer Churn to increase (e.g., Complaint Category = Billing, Subscription Tier = Basic).
- **Filters/Slicers:** Plan Type, Demographics, Churn Class.

### Page 4: Revenue & Sales Analytics
- **Objective:** Detailed analysis of sales, average order value, product performance, and cash flows.
- **KPI Cards:**
  - Gross Revenue
  - Average Order Value (AOV)
  - Cost of Goods Sold (COGS) / Operational cost
  - EBITDA Margin %
- **Visuals:**
  - **Revenue Trend by Product Category (Stacked Bar Chart):** Monthly sales by product type.
  - **AOV vs. Interaction Volume (Scatter Plot):** High touch vs. low touch sales productivity.
  - **Waterfall Chart of MRR Growth:** New Logos (+), Expansion (+), Churn (-), Contraction (-).
- **Filters/Slicers:** Sales Representative, Product Family, Store/Web Channel.

### Page 5: Customer Lifetime Value (CLV Prediction)
- **Objective:** Understand historical and predictive value of cohorts.
- **Visuals:**
  - **Cohort Analysis Retention Heatmap (Matrix Grid):** X-axis: Months since acquisition, Y-axis: Cohort Start Month, Value: % of active customers retained.
  - **CLV Distribution (Histogram/Column Chart):** Frequency distribution of CLV brackets.
  - **AOV vs. Tenure (Line Chart):** Show how spend increases over the customer relationship lifespan.

### Page 6: Campaign Analytics (ROI Desk)
- **Objective:** Analyze effectiveness of marketing campaigns (Email, SMS, Adwords) on customer retention and conversions.
- **KPI Cards:**
  - Total Campaign Spend
  - Total Campaign Revenue
  - Return on Ad Spend (ROAS) / Campaign ROI %
- **Visuals:**
  - **Conversion Rate by Campaign Channel (Clustered Bar Chart):** Comparative performance of Email vs SMS vs Ads.
  - **Revenue Lift by Campaign (Column Chart):** Revenue generated by customer group before and after campaign target.

### Page 7: Customer Retention Center
- **Objective:** Operational page for Customer Success Managers (CSMs) to find at-risk accounts and execute targeted saves.
- **Interactive Grid (Table visual):**
  - Columns: Customer Name, Churn Risk Score (%), Segment, Total Spend, Subscription Plan, Open Complaints, Primary CS Rep.
- **CSM Slicers:**
  - Churn Risk Threshold Slicer (e.g., Show only > 70% probability)
  - Assigned Employee (Filter to specific CSMs)

### Page 8: Strategic Action Plan
- **Objective:** Present model-driven strategies, revenue opportunity size, and cost of retention.
- **Key Cards:**
  - Recoverable MRR (At-risk revenue * Model probability)
  - Cost of Retention Campaigns (Discount budget)
  - ROI of Retention Platform
- **Visuals:**
  - **Retention Action Cost-Benefit Map (Scatter):** X-axis: Retention Offer Cost, Y-axis: Recoverable Value.
  - **Suggested Playbook Matrix (Matrix visual):** Displays business rules matching Segment to Offer with expected rescue rate.

---

## Key DAX Formulas

Here are the exact DAX measures used for calculating core CRM metrics:

### 1. Active Customers
Calculates the count of unique customers who are currently active (haven't churned).
```dax
Active Customers = 
CALCULATE(
    DISTINCTCOUNT(Customers[CustomerID]),
    Customers[Status] = "Active"
)
```

### 2. Churn Rate %
Calculates the monthly churn rate.
```dax
Churn Rate = 
DIVIDE(
    CALCULATE(COUNT(Customers[CustomerID]), Customers[Status] = "Churned"),
    COUNT(Customers[CustomerID]),
    0
)
```

### 3. Customer Lifetime Value (CLV - Historical)
Sums up total orders and subscription revenues per customer.
```dax
Historical CLV = 
SUMX(
    RELATEDTABLE(Orders),
    Orders[TotalAmount]
) + 
SUMX(
    RELATEDTABLE(Subscriptions),
    Subscriptions[MonthlyPrice] * Subscriptions[TenureMonths]
)
```

### 4. Cohort Retention %
Used in the Matrix heatmap to determine retention.
```dax
Cohort Retention % = 
VAR StartCustomers = CALCULATE(DISTINCTCOUNT(Orders[CustomerID]), Cohort[Month0] = TRUE)
VAR ActiveInMonth = DISTINCTCOUNT(Orders[CustomerID])
RETURN
DIVIDE(ActiveInMonth, StartCustomers, 0)
```

### 5. Running 12-Month Churn Rate
Enables a smooth trend line ignoring seasonal monthly spikes.
```dax
Rolling 12M Churn Rate = 
VAR MaxDate = MAX(Calendar[Date])
VAR MinDate = EDATE(MaxDate, -12)
RETURN
DIVIDE(
    CALCULATE(
        COUNT(Customers[CustomerID]), 
        Customers[Status] = "Churned",
        Customers[ChurnDate] >= MinDate && Customers[ChurnDate] <= MaxDate
    ),
    CALCULATE(
        COUNT(Customers[CustomerID]),
        Customers[JoinDate] <= MaxDate
    ),
    0
)
```
