# Vondera Deep Dive: Store Settings, Security & Developer Console (10-store-settings-security.md)

> **Module Route:** `/dashboard/settings`  
> **Backend Service:** Settings & Security Microservice (`production.api.vondera.app/api/v1/settings`)  
> **MCP Tool Schemas:** `get_website_settings`, `update_website_settings`, `describe_website_settings_schema`, `get_store_snapshot`, `list_webhooks`, `create_webhook`, `delete_webhook`, `get_store_logs`  
> **Visual Reference:** `knowledge/screenshots/mod_settings_en.png`, `knowledge/screenshots/settings_checkout-settings.png`, `knowledge/screenshots/settings_spam-protection.png`

---

## 1. Business Purpose & Scope
The Settings module functions as the administrative backbone of the entire store. It governs checkout ergonomics, anti-fraud defenses, tax compliance, staff accountability, and developer integrations.
Key business functions:
- Customizing the checkout funnel to maximize conversion rates.
- Neutralizing competitor order attacks and bot floods via Cloudflare Turnstile.
- Setting up accounting, tax VAT, and invoice parameters.
- Connecting third-party ERPs, webhooks, and AI assistants via MCP.

---

## 2. Complete Settings Taxonomy Breakdown

The Settings console organizes 29 distinct operational areas across 5 logical clusters:

```text
/dashboard/settings
├── 1. PLANS, BILLING & TEAM
│   ├── Subscription (Plan tier, limits, renewal date)
│   ├── Billing & History (Invoices, payment receipts)
│   └── Team Members (Employee management, RBAC roles)
│
├── 2. WEBSITE
│   ├── Checkout Settings (Form fields, pickup, min orders)
│   ├── Spam Protection (Bot challenge, blacklists)
│   ├── SEO Settings (Meta tags, sitemaps, open graph)
│   ├── Product Catalogs (Facebook, TikTok, Google feeds)
│   ├── Cart Suggestions (Post-add cross-sells)
│   └── Storefront & Behavior (Language, search, badges)
│
├── 3. STORE OPERATIONS
│   ├── Manual Order Settings (Default channels, auto-fill)
│   ├── Receipt Options (A4/thermal invoice templates)
│   ├── Shipping Settings (Auto-dispatch, status sync)
│   ├── Sales Channels (UTM parameters, tracking)
│   ├── Media Buyers (Restricted ad agency tracking)
│   ├── Email Options (Transactional templates)
│   ├── Import Data (CSV/Excel catalog migration)
│   ├── Tax Settings (14% VAT, tax-inclusive toggle)
│   └── Shipping Options (Governorate zone rates)
│
├── 4. LOGS, MEDIA & DEVELOPER
│   ├── Meta Partners (Commerce manager integration)
│   ├── Google Ads (Enhanced conversions tag)
│   ├── Store Logs (Staff audit trail)
│   ├── Trash (Soft-deleted records recovery)
│   ├── Media Gallery (Global asset bucket)
│   ├── Developer (REST API keys, bearer tokens)
│   ├── Webhooks (Outbound event notifications)
│   └── Test Flight (Beta features opt-in)
│
└── 5. INTEGRATIONS
    ├── Connect MCP (Native Model Context Protocol Endpoint)
    ├── Active Sessions (Active user logins, IP security)
    └── Tutorial (Video onboarding walkthroughs)
```

---

## 3. Checkout Settings Deep Dive (`checkout-settings`)

Every extra field on a checkout form decreases conversion by 5–10%. Vondera allows merchants to strip checkout down to bare essentials:

### A. Order Thresholds & Shortcuts:
- **Minimum Order Amount (الحد الأدنى للطلب):** Enforces cart minimums (e.g. `200 EGP`). Cart values below this cannot checkout. Set to `0` for no minimum.
- **Single-Product Checkout (الشراء المباشر بضغطة واحدة):** Places a "Buy Now / اطلب الآن" button directly on the product details page (PDP), skipping the cart page entirely and opening 1-step checkout.

### B. Form Field Toggles:
- **Show Email Field:** Toggle. Can be hidden for pure Egyptian COD funnels where customers do not use email.
- **Show Alternative Phone Number (إظهار الرقم البديل):** Toggle. Displays backup phone input field.
- **Enable All Phone Country Codes:** When disabled, restricts phone numbers to Egypt (`+20`); when enabled, displays international country code picker for Gulf/diaspora buyers.

### C. Out of Stock Behavior:
- **Prepaid Out of Stock Products:** Allows customers to prepay via card/wallet for items that are currently out of stock.
- **Hide Out of Stock Products:** Automatically hides depleted items from category lists while keeping direct product URLs alive for SEO.

### D. Custom Copy & Checkout Notes:
- **Checkout Button Text:** Customize the CTA button (e.g. *"تأكيد الطلب الآن"* or *"إتمام الشراء"*).
- **Success Message:** Custom modal text shown to customer upon placing the order.
- **Checkout Note:** Sticky trust badge displayed directly below the submit button (e.g. *"الدفع عند الاستلام بعد معاينة المنتج"*).

---

## 4. Spam Protection & Fraud Shield (`spam-protection`)

A major hazard in the Egyptian e-commerce ecosystem is malicious competitors flooding a store with hundreds of fake COD orders to exhaust stock and trigger courier shipping fees.

### Vondera's Triple-Shield Fraud Architecture:
1. **Cloudflare Turnstile Bot Challenge:**
   - Seamless, frictionless bot verification on COD and manual checkouts.
   - Works out of the box on both custom domains (`brand.com`) and default subdomains (`*.vondera.io`) without extra DNS setup.
2. **Flag-and-Hold Mechanism:**
   - Orders matching suspicious patterns are still created but marked with a prominent `Spam` badge.
   - **Crucial Protection:** Warehouse inventory is **NOT deducted**, and no courier pickup is triggered.
3. **Multi-Vector Blacklist Console:**
   - **Block by Phone Number:** Blocks known fraudulent phone numbers.
   - **Block by IP Address:** Blocks scrapers and bot farms.
   - **Block by Session ID:** Blocks persistent browser instances even if they use rotating VPN IPs.

---

## 5. Developer Console, Webhooks & Connect MCP

### A. REST API & Webhooks:
- Outbound HTTP POST payloads triggered on:
  - `order.created`
  - `order.updated`
  - `order.status_changed`
  - `product.stock_updated`
- Integration with external ERPs (Odoo, SAP, QuickBooks) and automation hubs (Make, n8n, Zapier).

### B. Native Model Context Protocol (Connect MCP):
- Official endpoint: `https://mcp.vondera.app/mcp`
- Standard JSON-RPC 2.0 over Server-Sent Events (SSE).
- Equip AI coding assistants (Antigravity, Claude, Cursor) with direct tool execution across 522 store endpoints.
