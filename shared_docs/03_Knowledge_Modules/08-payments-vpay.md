# Vondera Deep Dive: Financial Operations, VPay & Payment Gateways (08-payments-vpay.md)

> **Module Route:** `/dashboard/vpay` | `/dashboard/settings`  
> **Backend Service:** Fintech & Payments Microservice (`production.api.vondera.app/api/v1/vpay`)  
> **MCP Tool Schemas:** `get_vpay_balance`, `list_vpay_transactions`, `list_vpay_payouts`, `request_vpay_payout`, `set_vpay_auto_renew_status`, `list_payment_gateways`, `generate_payment_link`, `list_manual_payments`, `create_manual_payment`  
> **Visual Reference:** `knowledge/screenshots/mod_vpay_en.png`

---

## 1. Business Purpose & Scope
Cash on Delivery (COD) dominates Egypt (~70-80% of volume) but carries severe operational friction: high return rates (15-25%), tied-up working capital (couriers hold COD funds for 7-14 days), and cash handling theft.
VPay is Vondera's embedded fintech payment gateway designed specifically to dismantle the barriers to online payment adoption for Egyptian SME merchants:
- Eliminates bureaucratic requirements (no commercial register or tax card needed to start).
- Offers instant digital payouts directly to Egyptian bank accounts or Vodafone Cash wallets.
- Supports all local consumer payment rails (Meeza, Cards, Wallets, Buy Now Pay Later).

---

## 2. Supported Payment Rails & Gateways

### A. VPay Online Gateway (Native Embedded Checkout):
1. **Credit & Debit Cards:** Visa, Mastercard, and Egypt's national card scheme **Meeza (ميزة)**. Full 3D Secure OTP authentication.
2. **Mobile Wallets (المحافظ الإلكترونية):** Vodafone Cash, Orange Money, Etisalat Cash, WE Pay, Smart Wallet. Customer enters phone number and receives instant wallet OTP push.
3. **Consumer Financing / BNPL (التقسيط):** ValU, Souhoola, Sympl, Forsa, Aman. Allows customers to buy high-ticket goods over 6–36 months while the merchant receives full funds immediately.

### B. Manual / Offline Payment Methods (`/dashboard/settings`):
1. **Cash on Delivery - COD (الدفع عند الاستلام):** Standard default. Payment collected in cash by courier driver upon delivery.
2. **Direct Bank Transfer / InstaPay (تحويل بنكي / إنستاباي):** Displays merchant's InstaPay address or bank account details on checkout. Customer uploads transfer screenshot for manual verification.
3. **Storefront Cash Pickup (استلام من الفرع):** Pay cash in person at physical branch.

---

## 3. Instant KYC Onboarding Workflow (The "National ID" Advantage)

Unlike international platforms (Shopify Payments / Stripe) which do not operate locally in Egypt, or traditional local gateways (Paymob / Fawry) which demand months of paperwork:
- **Requirement:** Egyptian National ID card (بطاقة الرقم القومي سارية).
- **Process:** Merchant uploads front and back photos of their national ID card.
- **Verification Time:** Typically approved within 2–4 hours.
- **Commercial Exemption:** Small merchants and home businesses can process up to statutory monthly volume thresholds before submitting commercial registry / tax cards.

---

## 4. Wallet Balances, Settlements & Payouts (`/dashboard/vpay`)

### A. Balance Ledger Breakdown:
- **Available Balance (الرصيد المتاح):** Cleared funds ready for immediate withdrawal to bank account or mobile wallet.
- **Pending Balance (الرصيد المعلق):** Transactions currently undergoing the 48-hour settlement clearance period.
- **Total Payouts (إجمالي المسحوبات):** Lifetime historical withdrawals.

### B. Settlement Timeline & Banking Schedule:
- **Standard Clearance:** ~48 business hours from customer checkout.
- **Egyptian Banking Days Rule:** Friday and Saturday are official non-banking days in Egypt. Transactions made on Thursday settle on Monday morning.
- **Automated Payouts:** Daily or weekly automated payouts directly to registered Egyptian IBAN.
- **Instant Mobile Wallet Withdrawal:** Merchant can request payout directly to a Vodafone Cash number within minutes.

### C. Payment Links (`generate_payment_link`):
- Telesales agents can generate a secure, branded VPay payment link for an exact order amount and send it directly over WhatsApp to close hesitant customers.

---

## 5. Transaction Fees & Plan Tiers
- **Starter Plan:** ~5.0% transaction fee.
- **Growth Plan:** ~4.0% transaction fee.
- **PRO Plan:** ~3.0% – 3.5% transaction fee.
- *Zero Setup Fees & Zero Monthly Maintenance Fees* for the gateway itself.

---

## 6. Limits, Quirks & Pro-Tips
- **Chargeback Defense:** Because all VPay transactions pass 3D Secure / mobile wallet PIN verification, merchant chargeback fraud liability is virtually zero compared to US/EU stores.
- **COD Conversion Tactic:** Train merchants to offer a small incentive (e.g. 50 EGP off or Free Shipping) if the customer chooses VPay over COD at checkout. This dramatically increases cash flow predictability.
