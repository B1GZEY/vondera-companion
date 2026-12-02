# Vondera Deep Dive: Orders & Fulfillment Operations (01-orders.md)

> **Module Route:** `/dashboard/orders` | `/dashboard/orders/add` | `/dashboard/orders/my-orders`  
> **Backend Service:** Orders Microservice (`production.api.vondera.app/api/v1/orders`)  
> **MCP Tool Schemas:** `list_orders`, `get_order`, `update_order`, `delete_order`, `pin_order`, `unpin_order`, `assign_orders`, `apply_order_action`, `set_order_payment_status`, `add_order_comment`, `add_order_tag`, `add_order_attachments`  
> **Visual Reference:** `knowledge/screenshots/mod_orders_en.png`, `knowledge/screenshots/form_order_add_full.png`

---

## 1. Business Purpose & Scope
The Orders module is the operational core of any e-commerce business in Egypt and MENA. It bridges multi-channel customer acquisition (Facebook, Instagram, TikTok, WhatsApp, direct website) with physical fulfillment and cash collection.
Key business functions:
- Processing Cash on Delivery (COD) and VPay online orders.
- Customer verification and Trust Score scoring to eliminate fake/troll orders.
- Dispatching packages to Egyptian couriers (Bosta, Wingzz, Turbo, Aramex, etc.).
- Managing returns, exchanges, partial shipments, and down payments.
- Order tracking, customer WhatsApp communication, and receipt generation.

---

## 2. Order Lifecycle & Status State Machine

Vondera enforces a strict order status pipeline reflected across the top filter tabs:

| Status Tab | Meaning & Operational Stage | Downstream Automations & Courier Triggers |
|---|---|---|
| **Pending (معلق)** | Freshly placed order awaiting merchant review or phone confirmation. Default state for new website orders. | Does NOT reserve courier pickup yet. Inventory is held. Triggers automated WhatsApp/Email order confirmation to customer. |
| **Confirmed (مؤكد)** | Merchant called the customer or confirmed the order via WhatsApp. Ready for packaging. | Order can be batched for courier assignment. Signals warehouse to pack. |
| **Ready (جاهز للشحن)** | Package is packed, labeled with air waybill (AWB), and waiting in warehouse for courier pickup. | Courier pickup request generated via courier API (e.g. Bosta/Wingzz). Tracking number assigned. |
| **Out for delivery (خرج للتوصيل)** | Courier driver received the package and is actively delivering to customer. | Order status synced from courier webhook. Merchant sees live driver location or delivery attempts. |
| **Delivered (تم التوصيل)** | Customer received the goods and paid cash (or accepted online-paid package). | **COD Funds credited to courier account**. Order marked completed. Inventory permanently deducted. |
| **Failed (فشل التوصيل)** | Delivery attempt failed (customer phone off, wrong address, refused to receive). | Moves order to return workflow. Courier applies return shipping fee (e.g. 50% delivery fee). |
| **Canceled (ملغي)** | Order canceled before dispatch by customer or merchant. | Inventory restored to warehouse. Cancels active courier pickup. |
| **Deleted (محذوف)** | Soft-deleted orders. Kept in Trash for audit purposes. | Removed from operational queues and sales metrics. |
| **Pinned Orders (مثبت)** | High-priority VIP, urgent, or problem orders pinned to the top of the table. | Displays prominent pin badge across team members. |

---

## 3. Order Data Table & Columns Breakdown

The orders grid displays 14 critical columns designed for high-speed telesales and logistics scanning:

1. **ORDER ID:** Unique integer identifier (e.g. `#1353`). Clicking opens the full order slide-out drawer.
2. **PRODUCTS COUNT:** Number of distinct line items in the order.
3. **CUSTOMER NAME:** Full customer name.
4. **MARKETPLACE / CHANNEL:** Attribution channel badge (`Direct`, `Facebook`, `Instagram`, `TikTok`, `WhatsApp`).
5. **TOTAL PRICE:** Total order value in EGP (includes products + shipping - discount).
6. **DATE:** Timestamp formatted in merchant's local timezone (e.g. `Oct 10, 2026, 01:15 AM`).
7. **GOVERNORATE:** Egyptian province (`Cairo`, `Giza`, `Alexandria`, `Mansoura`, `Assiut`, etc.).
8. **Trust Score (مؤشر الموثوقية):** Vondera's proprietary anti-fraud metric (Score from 0 to 100).
   - *High (Green 80-100):* Customer has verified delivery history across Vondera network.
   - *Medium (Yellow 50-79):* New customer or minor address ambiguity.
   - *Low / Risk (Red <50):* History of rejected COD packages, repeated fake phone numbers, or flagged IP/device.
9. **COURIER NAME:** Assigned delivery company (e.g. `Bosta`, `Wingzz`, `Turbo`, `Custom Fleet`).
10. **Pickup:** Checkbox/Indicator if order is for in-store pickup vs courier shipping.
11. **SHIPPING:** Shipping fee charged to customer (e.g. `65.00 EGP` or `Free Shipping`).
12. **STATUS:** Current lifecycle badge with color coding (Pending, Confirmed, Ready, etc.).
13. **PAYMENT:** Payment method badge (`Cash on delivery (COD)`, `VPay Online`, `InstaPay / Wallet`, `Card`).
14. **ACTIONS:** Action menu (`Edit Order`, `Print Air Waybill / Invoice`, `Change Status`, `Assign Courier`, `Pin Order`, `Send WhatsApp Message`, `Delete`).

---

## 4. Manual Order Creation Flow (`/dashboard/orders/add`)

Telesales teams receive orders over WhatsApp, Instagram DMs, and phone calls. The manual order builder allows creating complete orders in under 30 seconds:

### Step 1: Delivery Instructions & Customer Info
- **Pick Customer:** Auto-complete search input. Typing a phone number or name pulls existing customer records, past addresses, and past order counts.
- **Customer Name:** Required text field.
- **Email:** Optional (unless required by merchant settings).
- **Phone Number:** Country code default `+20` (Egypt). Regex validated for 11 digits (`010...`, `011...`, `012...`, `015...`).
- **Other Phone Number (رقم بديل):** Egyptian logistics essential. Couriers require a backup number if the customer's primary phone is off.
- **Address:** Street address, building number, apartment/floor.
- **City / Governorate:** Dropdown selecting from Egypt's 27 governorates. Determines default shipping rate.

### Step 2: Order Products
- **Browse Catalog:** Opens modal searching active store products with variant selector (Size, Color).
- **Add Custom Product:** Allows adding one-off, bespoke items with custom price and title without creating a catalog product.
- **Quantity & Price Overrides:** Telesales agent can adjust item price on the fly for special negotiated deals.

### Step 3: Marketplace Attribution & Notes
- **Channel Selector:** Attributes the order to Facebook Ads, Instagram DM, TikTok, WhatsApp, or Phone Call for accurate CAC and ROAS calculation.
- **Internal Notes:** Staff notes visible only to the team (e.g. *"Customer requested delivery before 5 PM"*).

### Step 4: Summary, Discounts & Deposits
- **Shipping Method & Fees:** Pre-filled based on selected Governorate, with override toggle.
- **Discount:** Apply percentage or fixed EGP discount.
- **Deposit (العربون):** Critical Egyptian feature. Records partial down-payments made via InstaPay or Vodafone Cash before shipping high-ticket items. Subtracts from final COD collected by courier.
- **Subtotal & Total Calculation:** Live recalculation.

### Step 5: Post-Creation Triggers
- **Send WhatsApp message after creating order:** Toggle. When enabled, immediately launches WhatsApp Web/App pre-filled with a formatted Arabic order confirmation receipt.
- **Confirmation Email:** Automated transactional email dispatch.

---

## 5. Bulk Operations & Order Management Features
- **Bulk Status Update:** Select multiple orders -> change status from `Pending` to `Confirmed`.
- **Bulk Courier Assignment:** Select 50 orders -> `Assign to Courier (Bosta / Wingzz)` -> Generates bulk manifests.
- **Bulk Air Waybill (AWB) Print:** Generates multi-page PDF printable on 4x6 thermal barcode printers (Xprinter/Zebra).
- **Export Orders:** Exports filtered orders to `.xlsx` or `.csv` with all customer, financial, and shipping fields.

---

## 6. Limits, Quirks & Pro-Tips
- **Quirk:** Deleting an order does not physically purge it immediately; it moves to `Deleted` tab and can be audited in `Settings > Trash`.
- **Quirk:** If an order has been assigned to an integrated courier (e.g. Bosta), modifying line items is locked to prevent discrepancies with the courier manifest. To change items, the courier assignment must be canceled first.
- **Telesales Tip:** Always train sales teams to capture the `Other Phone Number` to reduce courier return rates from ~15% down to under 6%.
