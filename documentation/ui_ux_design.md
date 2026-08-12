# UI/UX Design System & Specifications

This document outlines the user interface (UI) style guide, layout system, typography, and UX design decisions for the React Frontend application. It is designed to look like a Figma spec sheets.

---

## 1. Design Philosophy
The UI follows a **Modern Glassmorphic Slate** theme. It uses a high-contrast dark/light dashboard interface with smooth micro-animations. It prioritizes data visibility, responsiveness, and clear action pathways.

---

## 2. Color Palette & Typography

### Light Theme
- **App Background:** Clean slate light gray (`#F8FAFC` / Slate 50)
- **Card Background:** White (`#FFFFFF`) with thin border (`#E2E8F0` / Slate 200)
- **Primary Text:** Dark Charcoal (`#0F172A` / Slate 900)
- **Secondary Text:** Slate Gray (`#475569` / Slate 600)

### Dark Theme (Dashboard Accent)
- **App Background:** Deep Navy Slate (`#0B0F19`)
- **Card Background:** Glassmorphic Semi-transparent (`rgba(17, 24, 39, 0.7)` / Gray 900)
- **Primary Text:** Frost White (`#F9FAFB` / Gray 50)
- **Secondary Text:** Cool Gray (`#9CA3AF` / Gray 400)

### Semantic Highlights
- **Active / Success / Low Risk:** Emerald Green (`#10B981`)
- **Warning / Medium Risk:** Warm Amber (`#F59E0B`)
- **Danger / High Risk / Churned:** Crimson Rose (`#EF4444`)
- **Interactive Toggles / Active States:** Deep Indigo (`#6366F1`)

### Typography
- **Primary Font Family:** **Inter**, Sans-Serif (Imported from Google Fonts)
- **Font Scale:**
  - `h1`: 32px (Bold, tracking-tight)
  - `h2`: 24px (Semi-Bold)
  - `h3`: 18px (Medium)
  - `body-lg`: 16px (Regular)
  - `body-sm`: 14px (Regular, description text)
  - `caption`: 12px (Medium, uppercase labels)

---

## 3. Core Page Wireframes (Figma Specifications)

### A. Executive Dashboard Page
- **Header:** Title "CRM Retention Intelligence Platform", Profile Selector, Notifications Bell.
- **Top Metrics Strip:** Four fluid grid cards:
  - Total Customers (Numeric count + monthly line sparkline)
  - Monthly Recurring Revenue (Dollar figure + percentage change indicator)
  - Blended Churn Rate (Percentage gauge + target comparative mark)
  - CSAT Score (Stars rating + average ticket duration)
- **Grid Layout:** 
  - **Left Column (Span 2):** Large Line Chart showing MRR and Active Customer counts over time (using Recharts).
  - **Right Column (Span 1):** Circular Pie chart showing customer distribution by RFM Segments.
  - **Bottom Row (Span 3):** Horizontal stacked bar chart showing complaint categories by resolution status.

### B. Customer Search & CRM Directory
- **Filters Bar:** Sticky header with:
  - Text search bar (Debounced search on Name, ID, or Email)
  - Risk Level dropdown (All, High, Medium, Low)
  - Plan type checkbox group (Basic, Pro, Enterprise)
  - CSV Export Button (triggers client-side download)
- **Data Table:** Responsive HTML table with custom row hover transitions:
  - Avatar, Name, Email, Tenure Months, Churn Risk (rendered as a colored progress bar or badge), Current Plan, Action button ("View Profile").

### C. Customer Detail Profile Page
- **Layout:** Split Grid (Left Panel 35%, Right Panel 65%).
- **Left Panel (Overview Card):**
  - High-res avatar, Name, Subscription ID, Contract Start date, Lifetime Value (LTV).
  - **ML Model Output Gauge:** Large ring chart displaying churn probability (e.g., 84.2% in Crimson Rose).
  - **Feature Drivers Checklist:** bulleted lists indicating what features contributed to the churn risk (e.g., "3 complaints filed", "Login frequency dropped 65%").
- **Right Panel (Tabs System):**
  - **Tab 1: Timeline:** Chronological list of orders, logins, support tickets, and complaints.
  - **Tab 2: Recommended Retention Offers:** Custom card containing the tailored discount and offer logic (e.g., "Assign Account Executive + Apply 25% Off Renewal Coupon"). Contains an action button: "Send Offer".

### D. Retention Desk (Kanban / Queue View)
- **Layout:** Three vertical list columns:
  - Column 1: **High Risk (>75%)** - displays customer summary cards showing risk score and total LTV at stake.
  - Column 2: **Action Triggered** - displays accounts where the CSM has initiated the retention offer.
  - Column 3: **Saves / Resolved** - accounts successfully saved.
- **Micro-interactions:** Cards feature hover lift transformations (`scale-102`), border shadows, and smooth transitions on column shifts.

---

## 4. User Journey Map
1. **Login & Dashboard Check:** Customer Success Manager (CSM) logs in. Reviews the blended churn rate. Identifies that churn has ticked up by 0.4% this month.
2. **Review At-Risk Accounts:** CSM navigates to the **Retention Desk**. Selects the highest LTV customer in the "High Risk" column.
3. **Analyze Root Cause:** CSM opens the **Customer Profile**, views the Timeline, and notices 3 recent billing complaints and a sudden drop in product usage.
4. **Trigger Save Action:** CSM views the **Retention Recommendation card** which recommends "1-on-1 Billing Call + 20% Discount". The CSM clicks "Activate Offer".
5. **Campaign Completion:** The system executes the API call, updates the customer status log, and moves the card to "Action Triggered" with an automated email sent to the customer.
