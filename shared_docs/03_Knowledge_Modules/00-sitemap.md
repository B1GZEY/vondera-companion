# Vondera Merchant Dashboard — Complete Architecture & Sitemap (00-sitemap.md)

> **Audited Target:** `https://dashboard.vondera.app`  
> **Audited Store:** QAF. (`qaf.vondera.io`) | Plan: **PRO**  
> **Locale Modes:** English (LTR) & Arabic (RTL)  
> **Visual Reference Assets:**  
> - English Main View: `knowledge/screenshots/00_dashboard_en.png`  
> - Arabic RTL View: `knowledge/screenshots/00_dashboard_ar.png`

---

## 1. Global Navigation Architecture

The Vondera merchant portal operates as a single-page application (SPA) with a persistent dual-navigation structure:
1. **Top Bar Header (Header Ribbon):** Global search, store switcher, language toggle, theme toggle, notifications drawer, and community link.
2. **Left Sidebar Navigation (Main Drawer):** Core operational modules, split into Primary Modules, Business Growth, Logistics, Extensions, and Administration.

```text
dashboard.vondera.app/
├── [Top Bar]
│   ├── Global Command Palette (Ctrl+K)
│   ├── Store Selector ("QAF. PRO" -> Switch Store / Plan Status)
│   ├── Quick Storefront Link ("https://qaf.vondera.io" / Visit store)
│   ├── Language Switcher (EN <-> AR with instant RTL layout flip)
│   ├── Theme Switcher (Dark Mode / Light Mode)
│   ├── Notifications Center (Order events, stock alerts, payouts)
│   └── Community Hub (/community)
│
├── [Sidebar Primary Modules]
│   ├── 01. Home / Overview (/dashboard)
│   │   ├── Live View Counter (/dashboard/live-view)
│   │   ├── Pending Orders Pill (/dashboard/orders?tab=Pending)
│   │   └── Sales Channels Traffic breakdown
│   │
│   ├── 02. Orders / الطلبات (/dashboard/orders)
│   │   ├── All Orders (/dashboard/orders)
│   │   ├── My Orders (/dashboard/orders/my-orders)
│   │   ├── Abandoned Carts (/dashboard/orders/abandoned-carts)
│   │   ├── Couriers / شركات الشحن (/dashboard/orders/couriers)
│   │   ├── Complaints / الشكاوى (/dashboard/orders/complaints)
│   │   └── Add Order (/dashboard/orders/add)
│   │
│   ├── 03. Products / المنتجات (/dashboard/products)
│   │   ├── All Products (/dashboard/products)
│   │   ├── Collections / التصنيفات (/dashboard/products/collections)
│   │   ├── Warehouse & Inventory / المخزن (/dashboard/products/warehouse)
│   │   ├── Product Reviews / التقييمات (/dashboard/products/reviews)
│   │   ├── Featured Products / المنتجات المميزة (/dashboard/products/featured)
│   │   ├── Add Product Selection (/dashboard/products/add)
│   │   │   ├── Standard Product
│   │   │   └── Group Bundle
│   │   └── Bulk Import (/dashboard/products/import)
│   │
│   ├── 04. Customers / العملاء (/dashboard/customers)
│   │   ├── Customer Directory (/dashboard/customers)
│   │   └── Subscribers 🔥 New (/dashboard/customers/subscribers)
│   │
│   ├── 05. Reports & Analytics / التقارير (/dashboard/statistics/overview)
│   │   ├── Overview 🔥 New (/dashboard/statistics/overview)
│   │   ├── Statistics (/dashboard/statistics/sales-channels)
│   │   ├── Team Members Leaderboard (/dashboard/statistics/team)
│   │   ├── Courier Analytics (/dashboard/statistics/couriers)
│   │   ├── Expenses Tracker (/dashboard/statistics/expenses)
│   │   ├── Live Analytics (/dashboard/live-view)
│   │   └── Signal Quality (EMQ Tracking) (/dashboard/statistics/signals)
│   │
│   ├── 06. Store / المتجر (/dashboard/store-information)
│   │   └── Store Information & Profile
│   │
│   ├── 07. Website Settings / إعدادات الموقع (/dashboard/store-design)
│   │   ├── Store Design & Themes (/dashboard/store-design)
│   │   │   ├── Active Theme
│   │   │   ├── Draft Themes
│   │   │   └── Installed Themes
│   │   ├── Home Builder (/dashboard/builder)
│   │   ├── Landing Funnels (/dashboard/funnels)
│   │   ├── Custom Pages (/dashboard/website-pages)
│   │   ├── Domains (/dashboard/domains)
│   │   └── Website Language (/dashboard/store-design/language)
│   │
│   ├── 08. Content / المحتوى (/dashboard/blogs)
│   │   ├── Blog Posts (/dashboard/blogs)
│   │   └── Create Article (/dashboard/blogs/add)
│   │
│   ├── 09. Marketing / التسويق (/dashboard/marketing/campaigns)
│   │   ├── Email Campaigns (/dashboard/marketing/campaigns)
│   │   ├── Create Campaign (/dashboard/marketing/campaigns/add)
│   │   ├── Meta Pixel & CAPI
│   │   └── Google Ads / TikTok Catalogs
│   │
│   ├── 10. Discounts / الخصومات (/dashboard/discount-codes)
│   │   ├── Promo Codes List (/dashboard/discount-codes)
│   │   └── Create Discount Modal (Percentage, Fixed, Free Shipping, Buy X Get Y)
│   │
│   ├── 11. VPay / في باي (/dashboard/vpay)
│   │   ├── Balance Overview
│   │   ├── Payouts Ledger
│   │   ├── Live Transactions Log
│   │   └── Bank Account / Mobile Wallet Settings
│   │
│   ├── 12. Talents / المواهب (/dashboard/v-talents)
│   │   ├── Freelancer Directory (Photographers, Designers, Media Buyers)
│   │   ├── Service Offerings
│   │   └── Project Proposals & Deliveries
│   │
│   ├── 13. Apps / التطبيقات (/dashboard/marketplace)
│   │   ├── App Store Directory
│   │   ├── Official Vondera Apps
│   │   └── External Integrations
│   │
│   ├── 14. Subscriptions / إدارة الاشتراك (/dashboard/subscriptions)
│   │   ├── Plan Comparison (Startup, Plus, PRO)
│   │   ├── Billing & History (/dashboard/subscriptions/payments)
│   │   └── Plan Renewal / Upgrade
│   │
│   └── 15. Settings / الإعدادات (/dashboard/settings)
│       ├── PLANS, BILLING & TEAM
│       │   ├── Subscription
│       │   ├── Billing & History
│       │   └── Team Members (Admin, Sales, Warehouse)
│       ├── WEBSITE
│       │   ├── Checkout Settings (Min order, 1-click buy, pickup locations, out-of-stock)
│       │   ├── Spam Protection (Cloudflare Turnstile, Phone/IP/Session ban)
│       │   ├── SEO Settings
│       │   ├── Product Catalogs
│       │   ├── Cart Suggestions (Upsells)
│       │   └── Storefront & Behavior
│       ├── STORE OPERATIONS
│       │   ├── Manual Order Settings
│       │   ├── Receipt Options (Invoice customization)
│       │   ├── Shipping Settings (Auto-assign courier, status sync)
│       │   ├── Sales Channels
│       │   ├── Media Buyers
│       │   ├── Email Options
│       │   ├── Import Data
│       │   ├── Tax Settings
│       │   └── Shipping Options (Governorate zones & shipping rates)
│       ├── LOGS, MEDIA & DEVELOPER
│       │   ├── Meta Partners
│       │   ├── Google Ads
│       │   ├── Store Logs (Audit trail)
│       │   ├── Trash (Soft-deleted records)
│       │   ├── Media Gallery Page
│       │   ├── Developer (API Keys)
│       │   ├── Webhooks
│       │   └── Test Flight
│       └── INTEGRATIONS
│           ├── Connect MCP (Native Model Context Protocol Server Bridge)
│           ├── Active Sessions
│           └── Tutorial
```

---

## 2. Bilingual UI Glossary (English <-> Arabic Map)

| English UI Term | مصطلح الواجهة بالعربية | Exact URL Route | Component Type |
|---|---|---|---|
| Dashboard / Home | لوحة التحكم / الرئيسية | `/dashboard` | Main View |
| Orders | الطلبات | `/dashboard/orders` | Core Table |
| My Orders | طلباتي | `/dashboard/orders/my-orders` | Filtered Table |
| Abandoned Carts | السلات المتروكة | `/dashboard/orders/abandoned-carts` | Table / Flow |
| Couriers | شركات الشحن | `/dashboard/orders/couriers` | Integration Card |
| Complaints | الشكاوى | `/dashboard/orders/complaints` | Ticket System |
| New Order | طلب جديد | `/dashboard/orders/add` | Full Form |
| Products | المنتجات | `/dashboard/products` | Core Table |
| Collections | التصنيفات / المجموعات | `/dashboard/products/collections` | Card Grid |
| Warehouse | المخزن | `/dashboard/products/warehouse` | Stock Table |
| Reviews | التقييمات | `/dashboard/products/reviews` | Moderation Table |
| Featured Products | المنتجات المميزة | `/dashboard/products/featured` | Sortable List |
| New Product | منتج جديد | `/dashboard/products/add` | Step / Wizard |
| Customers | العملاء | `/dashboard/customers` | Core Table |
| Subscribers | المشتركون | `/dashboard/customers/subscribers` | Email List |
| Reports / Overview | التقارير / نظرة عامة | `/dashboard/statistics/overview` | Chart Dashboard |
| Sales Channels | قنوات البيع | `/dashboard/statistics/sales-channels` | Channel Metrics |
| Team Members | أعضاء الفريق | `/dashboard/settings?section=team-members` | Permission Table |
| Expenses | المصروفات | `/dashboard/statistics/expenses` | Accounting Ledger |
| Signal Quality | جودة الإشارة (EMQ) | `/dashboard/statistics/signals` | Meta Match Score |
| Website Settings | إعدادات الموقع | `/dashboard/store-design` | Theme Manager |
| Store Design | تصميم المتجر | `/dashboard/store-design` | Theme Gallery |
| Domains | النطاقات | `/dashboard/domains` | DNS / Custom Domain |
| Content / Blogs | المحتوى / المدونات | `/dashboard/blogs` | CMS Table |
| Marketing | التسويق | `/dashboard/marketing/campaigns` | Campaign Center |
| Discounts | الخصومات | `/dashboard/discount-codes` | Promo Code Table |
| VPay | في باي | `/dashboard/vpay` | Financial Ledger |
| Talents | المواهب | `/dashboard/v-talents` | Service Market |
| Apps / Marketplace | التطبيقات / المتجر | `/dashboard/marketplace` | App Catalog |
| Settings | الإعدادات | `/dashboard/settings` | Multi-tab Setting |
| Checkout Settings | إعدادات الدفع | `/dashboard/settings?section=checkout-settings` | Toggle Matrix |
| Spam Protection | الحماية من الاحتيال | `/dashboard/settings?section=spam-protection` | Security Console |
| Shipping Settings | إعدادات الشحن | `/dashboard/settings?section=shipping-settings` | Dispatch Rules |
| Shipping Options | خيارات الشحن | `/dashboard/settings?section=shipping-options` | Zone Pricing |
| Connect MCP | ربط خادم MCP | `/dashboard/settings?section=connect-mcp` | Developer Bridge |

---

## 3. Top Navigation & Global Controls Breakdown

### A. Global Search (`Ctrl+K`)
- **Trigger:** Accessible anywhere in the dashboard using `Ctrl + K` or the top search bar.
- **Scope:** Real-time search across:
  - Orders by Customer Name, Phone Number, Order ID.
  - Products by Title, SKU, Barcode.
  - Customers by Phone, Email, Name.
  - Settings and Pages by title.

### B. Store Switcher & Subscription Badge
- **Location:** Top right (or top left in RTL).
- **Display:** Displays active store title (`QAF.`) alongside plan badge (`PRO`).
- **Dropdown Functions:**
  - Switch between merchant accounts tied to the same credentials.
  - View subscription renewal date and status.
  - Direct shortcut to Upgrade / Renew plan.

### C. Language Switcher (EN / AR)
- **Engine:** Instant client-side localization toggle with zero page reload.
- **RTL Transformation:**
  - Switches CSS direction from `dir="ltr"` to `dir="rtl"`.
  - Reverses sidebar orientation from left to right.
  - Converts numbers, dates, and currency formatting (`EGP` <-> `ج.م.`).
  - Sets persistent cookie `locale=ar` and `localStorage.setItem('locale', 'ar')`.

### D. Dark Mode / Light Mode Switcher
- **Engine:** Class-based theme toggle (`dark` class on root `<html>`).
- **Storage:** Persisted in localStorage (`vondera_theme`).
