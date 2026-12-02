# Vondera Deep Dive: Discounts, Promo Codes & Promotions Engine (07-discounts-coupons.md)

> **Module Route:** `/dashboard/discount-codes`  
> **Backend Service:** Promotions Microservice (`production.api.vondera.app/api/v1/discounts`)  
> **MCP Tool Schemas:** `list_discounts`, `create_discount`, `get_discount`, `update_discount`, `delete_discount`, `reorder_discounts`, `export_discount_orders`, `list_discount_payment_methods`  
> **Visual Reference:** `knowledge/screenshots/mod_discounts_en.png`

---

## 1. Business Purpose & Scope
Discounts are powerful conversion levers, but poorly configured promo codes erode merchant profit margins.
The Discounts module provides a flexible rules engine tailored for the Egyptian market:
- Driving flash sales, holiday promotions (Ramadan, Eid, White Friday).
- Incentivizing prepayment by offering discounts *exclusively* for VPay/card payments to reduce COD return risks.
- Offering Buy X Get Y (BXGY) bundle mechanics.
- Setting strict usage caps per customer to prevent coupon abuse.

---

## 2. Discount Types Breakdown

| Discount Type | Meaning | Value Field Semantics | Real-World Egyptian Use Case |
|---|---|---|---|
| **percentage (نسبة مئوية)** | Percentage deducted from eligible line items or cart subtotal. | Integer or float (e.g. `20` = 20% off). | *"Use code SUMMER20 for 20% off all swimsuits."* |
| **amount (مبلغ ثابت)** | Fixed monetary deduction in EGP. | Integer or float (e.g. `100` = 100 EGP off). | *"100 EGP voucher on your first order over 500 EGP."* |
| **free_shipping (شحن مجاني)** | Waives the delivery fee at checkout. | `0` (value is ignored; shipping fee becomes 0.00 EGP). | *"Free shipping to Cairo and Giza on orders above 750 EGP."* |
| **buy_x_get_y (اشتري X واحصل على Y)** | Buy a specific quantity of items, receive another item free or discounted. | Configured via `buyXGetY` object. | *"Buy 2 shirts, get the 3rd shirt 50% off or free."* |

---

## 3. Advanced Rules, Caps & Eligibility Filters

### A. Core Eligibility Fields:
- **Code (كود الخصم):** Uppercase alphanumeric string (e.g. `WELCOME10`, `FREE70`).
- **Auto Apply (تطبيق تلقائي):** Toggle. When enabled, applies automatically in the customer's cart without requiring them to type a code.
- **Active (مفعل):** Boolean switch to enable or pause the discount immediately.
- **Combinable (قابل للدمج):** Allows stacking with other active discounts or quantity break offers.
- **Validity Dates (`startsAt` / `expiresAt`):** ISO 8601 timestamps for time-limited flash sales.

### B. Eligibility Restrictions (Mutually Exclusive Logic):
- **Specific Products (`requiredItems`):** Array of specific product IDs.
- **Specific Collections (`requiredCategoryIds`):** Array of collection IDs.
- *Strict Architectural Rule:* `requiredItems` and `requiredCategoryIds` are **mutually exclusive**. You cannot target both simultaneously in a single discount rule.

### C. Redemptions & Fraud Caps:
- **Max Uses (`maxUses`):** Global pool limit (e.g. first 100 customers only).
- **Max Uses Per User (`maxUsesPerUser`):** Limits redemptions per customer phone number/email (default: 1 use per customer).
- **Max Discount Value (`maxDiscountValue`):** Caps percentage discounts (e.g. *"50% off up to a maximum of 200 EGP"*). Prevents catastrophic margin loss on high-ticket orders.

### D. Payment Method Gating (`paymentMethods`):
- **Strategic Powerhouse:** Restricts coupon redemption to specific payment methods (e.g. VPay, Visa/Mastercard, ValU, Vodafone Cash).
- **Merchant Benefit:** Allows offering *"Pay online via VPay and get 10% off"*. This converts hesitant COD shoppers into prepaid buyers, cutting courier return risk to zero!

### E. Geographic Restrictions (`selectedAreas`):
- Restrict discounts (especially Free Shipping) to specific Egyptian governorates (e.g. Cairo and Giza only; excludes remote Upper Egypt provinces where courier delivery costs 120+ EGP).

---

## 4. Auto-Apply Priority & Reordering (`reorder_discounts`)
When multiple auto-apply promotions exist (e.g. Cart threshold discount + Free shipping above 1000 EGP):
- Merchants can drag-and-drop discount priority.
- Index 0 is evaluated first by the checkout calculation engine.
- *API Gotcha:* Calling `reorder_discounts` must pass the complete list of all active discount IDs in the market.

---

## 5. Performance Analytics & Audit (`export_discount_orders`)
- **Usage Count:** Live counter of redemptions.
- **Total Sales Generated:** Gross revenue attributed to orders that redeemed the code.
- **Export Orders:** Exports an Excel sheet of every order that used the coupon to analyze discount ROI and influencer affiliate payouts.
