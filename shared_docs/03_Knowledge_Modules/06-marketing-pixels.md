# Vondera Deep Dive: Marketing, Tracking Pixels & Product Feeds (06-marketing-pixels.md)

> **Module Route:** `/dashboard/marketing/campaigns` | `/dashboard/settings?section=meta-partners` | `/dashboard/settings?section=google-ads`  
> **Backend Service:** Marketing & Tracking Microservice (`production.api.vondera.app/api/v1/marketing`)  
> **MCP Tool Schemas:** `get_meta_status`, `connect_meta_pixel`, `connect_meta_catalog`, `get_store_catalogs`, `connect_google_ads_account`, `save_google_ads_tag`, `get_google_catalog_feed`, `get_analytics_emq`, `get_conversion_quality`  
> **Visual Reference:** `knowledge/screenshots/mod_marketing_en.png`, `knowledge/screenshots/form_campaign_add_full.png`

---

## 1. Business Purpose & Scope
Media buying on Meta (Facebook/Instagram) and TikTok is the primary customer acquisition engine for Egyptian merchants. With iOS 14.5+ privacy changes and aggressive ad-blockers, standard browser pixels lose over 35% of purchase events.
The Marketing & Tracking module solves this with:
- Native Server-Side Conversions API (CAPI) for Meta, TikTok, and Google.
- Real-time XML catalog feeds for Dynamic Product Ads (DPA / Advantage+ Catalog Ads).
- Direct email and WhatsApp marketing campaign dispatch.
- Event deduplication and Event Match Quality (EMQ) optimization.

---

## 2. Supported Tracking Integrations & Pixels

| Platform | Integration Method | Supported Events | Egyptian Merchant Significance |
|---|---|---|---|
| **Meta (Facebook & Instagram)** | Dual: Browser Pixel + Server-Side CAPI (Automatic Deduplication) | `PageView`, `ViewContent`, `AddToCart`, `InitiateCheckout`, `Purchase` | Absolute necessity for running scale Advantage+ campaigns in Egypt. |
| **TikTok Pixel** | Browser Pixel + Events API | `PageView`, `ViewContent`, `AddToCart`, `CompletePayment` | Crucial for impulse buys and viral products. |
| **Google Ads & GA4** | Google Tag (gtag.js) + Enhanced Conversions | `page_view`, `view_item`, `add_to_cart`, `purchase` | Required for Google Search, Shopping, and Performance Max (PMax). |
| **Snapchat Pixel** | Snap Pixel + CAPI | `PAGE_VIEW`, `VIEW_CONTENT`, `ADD_CART`, `PURCHASE` | Key demographic in GCC and Upper Egypt provinces. |

---

## 3. Product Catalog Feeds (Dynamic Product Ads)

Dynamic Product Ads automatically show shoppers the exact items they browsed on the store or left in their cart:
- **Feed Endpoint (`get_store_catalogs`):** Vondera auto-generates real-time, live-updating XML feeds formatted for:
  - Meta Commerce Manager (`https://production.api.vondera.app/api/v1/store/catalogs/facebook`)
  - TikTok Catalog Manager
  - Google Merchant Center XML Feed
- **Feed Features:**
  - Automatic inventory sync: Out-of-stock items are automatically excluded from ads, preventing wasted ad spend.
  - Price and discount sync: Crossed prices and sale discounts update in Meta ads without editing ad creative.
  - Variant support: Separate catalog entries for size and color variants.

---

## 4. Email & Messaging Campaigns (`/dashboard/marketing/campaigns`)

Merchants can launch broadcast marketing campaigns to customer segments:
- **Campaign Creation Flow (`/dashboard/marketing/campaigns/add`):**
  - **Campaign Name:** Internal campaign label (e.g. *"White Friday 30% Off Blast"*).
  - **Target Audience:** All customers, Repeat buyers (>=2 orders), Abandoned cart shoppers, or Newsletter subscribers.
  - **Subject Line & Content:** Pre-headers, rich HTML body, dynamic merge tags (`{{customer.name}}`, `{{discount.code}}`).
  - **Scheduling:** Send now or schedule for specific peak shopping hour (e.g. 8:00 PM Thursday).
- **Delivery Metrics:** Total Sent, Opened, Clicked, Bounced, Unsubscribed.

---

## 5. Limits, Quirks & Pro-Tips
- **Documented API Typo Quirk:** In Vondera's internal website settings schema, the Snapchat pixel field is spelled `snapshatPixel` and `enableSnapshatPixel` (with an `s` instead of `c`).
- **Partner OAuth vs Manual Pixel ID:** Merchants can either use 1-click Meta OAuth login or simply paste their Pixel ID manually in Website Settings. For quick onboarding, manual Pixel ID is recommended to bypass Meta Business Manager permissions confusion.
- **Event Match Quality (EMQ):** Vondera server-side events automatically hash customer phone numbers (`+20...`) and city data before sending to Meta CAPI, resulting in high EMQ scores (typically 8.2–9.1 out of 10).
