# Vondera Deep Dive: Reports, Business Intelligence & Analytics (04-reports-analytics.md)

> **Module Route:** `/dashboard/statistics/overview` | `/dashboard/statistics/sales-channels` | `/dashboard/live-view`  
> **Backend Service:** Analytics Microservice (`production.api.vondera.app/api/v1/analytics`)  
> **MCP Tool Schemas:** `get_analytics_team`, `get_analytics_couriers`, `get_analytics_sales_channels`, `get_analytics_emq`, `get_conversion_quality`  
> **Visual Reference:** `knowledge/screenshots/mod_statistics_en.png`

---

## 1. Business Purpose & Scope
Ecommerce merchants in Egypt often fail not from lack of sales, but from lack of unit economics visibility (hidden courier return fees, unmonitored ad CAC, employee productivity gaps).
The Reports module provides real-time business intelligence across 7 dedicated analytical engines:
1. Executive Performance Overview (Topline Revenue, Profit, AOV).
2. Multi-Channel Attribution (FB, TikTok, IG, WhatsApp, Snap, Direct).
3. Telesales Team Performance Leaderboard.
4. Courier Logistics Delivery Benchmark.
5. Store Expenses & Cost Accounting.
6. Real-Time Live Traffic Monitor.
7. Meta CAPI Signal Quality (Event Match Quality).

---

## 2. Analytical Sub-Modules & Screen Breakdown

### A. Executive Overview (`/dashboard/statistics/overview`)
- **Key Metric Tiles:**
  - *Total Revenue (إجمالي المبيعات):* Gross collected and pending sales.
  - *Net Revenue (صافي الأرباح):* Revenue minus product cost (COGS), shipping fees, discounts, and recorded expenses.
  - *Total Orders (عدد الطلبات):* Total volume with breakdown by completion status.
  - *Average Order Value - AOV (متوسط قيمة الطلب):* Total Revenue / Delivered Orders.
  - *Conversion Rate (معدل التحويل):* (Orders Placed / Total Storefront Visitors) * 100.
  - *Cart Abandonment Rate (نسبة السلات المتروكة):* (Unfinished checkouts / Total created carts) * 100.
- **Time Range Selector:** Today, Yesterday, Last 7 Days, Last 30 Days, This Month, Last Month, Custom Date Range.
- **Sales Trend Line Chart:** Hourly/Daily progression comparing current period vs previous period.

### B. Sales Channels Attribution (`/dashboard/statistics/sales-channels`)
Tracks exactly which marketing channel drives profitable sales:

| Channel | Core Metrics Tracked | Egyptian Merchant Significance |
|---|---|---|
| **Facebook** | Visits, Add to Cart, Orders, Revenue, Conversion Rate % | Primary scale channel for Meta Ads campaigns in Egypt. |
| **TikTok** | Visits, Add to Cart, Orders, Revenue, Conversion Rate % | High-volume impulse buys; typically higher cart abandonment. |
| **WhatsApp** | Visits, Add to Cart, Orders, Revenue, Conversion Rate % | Highest converting channel; measures direct chat closing efficiency. |
| **Instagram** | Visits, Add to Cart, Orders, Revenue, Conversion Rate % | Brand aesthetics and influencer partnerships. |
| **Snapchat** | Visits, Add to Cart, Orders, Revenue, Conversion Rate % | High-spend demographics in GCC & Upper Egypt. |
| **Direct** | Visits, Add to Cart, Orders, Revenue, Conversion Rate % | Brand organic recall and returning customers. |

### C. Telesales Team Members Leaderboard (`/dashboard/statistics/team`)
- **Purpose:** Commission calculation and staff accountability.
- **Metrics Per Employee:**
  - `Orders Assigned`
  - `Orders Confirmed`
  - `Orders Delivered (Successful Delivery Rate %)`
  - `Total Sales Closed (EGP)`
- Allows business owners to identify top-performing sales agents vs agents whose orders frequently bounce upon delivery.

### D. Courier Performance Benchmark (`/dashboard/statistics/couriers`)
- **Purpose:** Identifying the fastest and most reliable shipping partners.
- **Metrics Per Courier (Bosta vs Wingzz vs Turbo):**
  - `Delivery Success Rate (%)`: Delivered orders vs Total handed-over orders.
  - `Average Delivery Duration`: Time from "Ready for Pickup" to "Delivered" (e.g. 1.8 days).
  - `Return Rate (%)`: Failed/Returned shipments.
  - `Total Shipping Fees Billed`.

### E. Expenses Tracker (`/dashboard/statistics/expenses`)
- Record fixed and variable business costs:
  - Meta & TikTok Ad Spend.
  - Packaging materials (cartons, flyers, bubble wrap).
  - Warehouse rent and team salaries.
  - Domain renewals and software subscriptions.
- Feeds directly into Net Profit calculations.

### F. Live Analytics (`/dashboard/live-view`)
- Real-time speedometer displaying active online users on the storefront right now.
- Live globe/map showing visitors by governorate.
- Real-time cart additions and orders popping up live as they happen.

### G. Signal Quality & Event Match Quality (`/dashboard/statistics/signals`)
- Monitors Meta Conversions API (CAPI) server-side integration.
- Measures Event Match Quality (EMQ score from 1.0 to 10.0).
- Verifies deduplication between browser Meta Pixel and Vondera server events (`Purchase`, `InitiateCheckout`, `AddToCart`, `PageView`).

---

## 3. Limits, Quirks & Pro-Tips
- **Net Profit Accuracy:** Vondera's Net Profit calculation is only as good as the data entered. Merchants who fail to populate the `Cost (سعر التكلفة)` field on products will see gross revenue mirrored as profit.
- **Attribution Window:** Channel attribution relies on UTM parameters (`utm_source`) and referrer headers. Orders placed directly via WhatsApp manual creation are attributed based on the `Marketplace Channel` dropdown selected by the telesales rep.
