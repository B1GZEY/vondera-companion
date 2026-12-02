# Vondera Deep Dive: Subscriptions, Pricing Tiers & Billing Operations (13-subscriptions-billing.md)

> **Module Route:** `/dashboard/subscriptions` | `/dashboard/subscriptions/payments`  
> **Backend Service:** Subscriptions & Invoicing Microservice (`production.api.vondera.app/api/v1/subscriptions`)  
> **Visual Reference:** `knowledge/screenshots/mod_subscriptions_en.png`

---

## 1. Business Purpose & Scope
The Subscriptions module handles merchant licensing, feature gating, billing renewals, and VAT invoices.
Key business functions:
- Managing merchant plan tiers (Startup, Plus, PRO).
- Processing quarterly and annual subscription renewals via card, mobile wallet, or bank transfer.
- Upgrading merchants as their order volume and team size scale.
- Generating formal Egyptian electronic tax invoices.

---

## 2. Plan Tiers & Feature Matrix

Vondera structures its licensing on quarterly and annual billing cycles, reflecting standard Egyptian commercial purchasing:

| Feature Dimension | Startup Plan | Plus Plan | PRO Plan (Active on Demo) |
|---|---|---|---|
| **Price (Quarterly)** | **EGP 2,398.99** / Quarter (~799 EGP/mo) | **EGP 2,998.99** / Quarter (~999 EGP/mo) | **EGP 4,498.99** / Quarter (~1,499 EGP/mo) |
| **Storefront & Hosting** | Unlimited products, Fast Cloud CDN, Free SSL | Unlimited products, Fast Cloud CDN, Free SSL | Unlimited products, Dedicated Edge Caching, Free SSL |
| **Custom Domain** | `*.vondera.io` (Custom domain requires upgrade) | Full Custom Domain Support (`brand.com`) | Full Custom Domain Support (`brand.com`) |
| **VPay Transaction Fee** | **5.0%** per online transaction | **4.0%** per online transaction | **3.0% – 3.5%** per online transaction |
| **Sales Funnel Builder** | Not Included | Basic Landing Pages | **Advanced 1-Page Funnel Builder** |
| **Team Accounts (Staff)** | 1 Staff Member | Up to 3 Staff Members | **Unlimited Staff Members with Granular RBAC** |
| **Anti-Fraud & Turnstile** | Basic IP ban | Cloudflare Turnstile bot shield | **Full Multi-Vector Spam Shield (Phone, IP, Session)** |
| **Custom Liquid / Code** | Standard Themes | Standard Themes + CSS tweaks | **Full Liquid Template & Asset Access** |
| **Support Level** | Email / Helpdesk | Priority WhatsApp Support | **Dedicated E-commerce Account Manager** |

---

## 3. Plan Recommendation Logic for Sales Reps

When consulting merchants, sales teams use a value-aligned matching framework:
1. **Beginner / Home Business (Starter/Startup):**
   - Monthly volume < 100 orders.
   - Selling primarily via Instagram/WhatsApp DMs.
   - Needs simple online catalog, basic COD order taking, and affordable entry.
2. **Growing Merchant (Plus):**
   - Monthly volume 100–500 orders.
   - Running paid Meta/TikTok ads.
   - Needs branded custom domain (`.com`) for trust, lower VPay transaction fees, and staff accounts.
3. **Scaling Brand / High-Volume Media Buyer (PRO):**
   - Monthly volume > 500 orders.
   - Scaling single hero products with video funnels.
   - Multiple telesales agents and warehouse packers.
   - Requires Funnel Builder, lowest transaction fees, Turnstile bot defense, and complete Liquid theme control.

---

## 4. Billing, Invoicing & Renewal Management (`/dashboard/subscriptions/payments`)

- **Payment Methods for Subscriptions:**
  - Visa & Mastercard (with auto-renew toggle).
  - Mobile Wallets (Vodafone Cash, Orange, Etisalat, WE).
  - Direct Corporate Bank Transfer / InstaPay.
- **Invoices & Receipts:** Downloadable PDF tax receipts compliant with Egyptian Tax Authority guidelines.
