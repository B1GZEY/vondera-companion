# Vondera Deep Dive: Store Design, Themes, Funnel Builder & Custom Domains (05-website-themes-funnels.md)

> **Module Route:** `/dashboard/store-design` | `/dashboard/domains` | `/dashboard/website-pages`  
> **Backend Service:** Storefront & Design Microservice (`production.api.vondera.app/api/v1/website`)  
> **MCP Tool Schemas:** `list_themes`, `install_theme`, `list_installed_themes`, `apply_theme_to_website_version`, `get_builder_status`, `get_builder_settings`, `add_builder_section`, `update_builder_section`, `reorder_builder_sections`, `save_builder_draft`, `publish_builder_settings`, `list_funnels`, `create_funnel`, `update_funnel`, `list_website_pages`, `create_website_page`, `add_domain`, `add_domain_dns_record`  
> **Visual Reference:** `knowledge/screenshots/mod_store_design_en.png`, `knowledge/screenshots/settings_domains.png`

---

## 1. Business Purpose & Scope
Store aesthetics directly impact consumer trust and conversion rates in the Egyptian market. An amateur-looking storefront kills ad ROAS.
The Website & Design module gives merchants and agencies full creative autonomy:
- Selecting and skinning pre-built luxury and high-converting themes.
- Customizing the homepage visually using a drag-and-drop section builder.
- Building dedicated 1-page Sales Funnels for viral products.
- Editing advanced Liquid markup, CSS, and JS snippets for complete pixel perfection.
- Connecting custom `.com` / `.store` / `.shop` branded domains with automated SSL.

---

## 2. Theme Architecture & Versioning

Vondera separates the active live store from working drafts to protect revenue during redesigns:
- **Active Theme (السمة المفعلة):** The theme currently live on the merchant's domain.
- **Draft Themes (المسودات):** Staging copies where designers can change colors, typography, and section layouts without affecting active customers.
- **Installed Themes Gallery:** Pre-designed templates optimized for specific niches:
  - *Cranberry:* Modern luxury fashion and jewelry.
  - *Onyx:* Sleek dark-mode electronics and gaming.
  - *Prestige:* High-end multi-category catalog store.
  - *Classic:* High-speed minimalist COD store.
- **Website Version Branching (`branch_website_version`):** Allows duplicating a website version, modifying sections in isolated staging, and publishing atomically.

---

## 3. Home Builder & Section Engine (`/dashboard/store-design`)

The visual page builder organizes pages as modular, stacked JSON sections:

### Standard Builder Section Types:
1. **Hero Banner (بانر البداية):** Full-width responsive image slider with headline, subheadline, and Call-to-Action (CTA) button linking to collections or funnels.
2. **Featured Products (منتجات مميزة):** Dynamic grid displaying handpicked bestsellers or new arrivals.
3. **Collections Grid (مجموعات التصنيفات):** Visual cards highlighting main store categories.
4. **Rich Text / Story (عن البراند):** Brand statement, mission, and trust guarantees.
5. **Image with Text (صورة مع نص):** Split layout highlighting craftsmanship or unique selling proposition (USP).
6. **Video Banner (بانر الفيديو):** Auto-playing MP4 or YouTube embed showing products in action.
7. **Reviews Slider (تقييمات العملاء):** Social proof carousel displaying customer testimonials and photos.
8. **Brand Partners / Logos (شركاؤنا):** Grid of media features, payment partner badges, or retail stockists.

### Section Operations & State Management:
- **Reordering:** Drag-and-drop handles to rearrange section vertical order.
- **Section Properties:** Real-time property inspector (Padding, Background color, Typography, Alignment, Mobile vs Desktop layout).
- **Save Draft (`save_builder_draft`):** Saves work to persistent storage without affecting storefront.
- **Publish Settings (`publish_builder_settings`):** Commits the draft to live production instantly.

---

## 4. Advanced Liquid & Developer Capabilities
Vondera features a dedicated Liquid template engine compatible with Shopify Liquid syntax:
- **Liquid Snippets (`upsert_liquid_snippet`):** Custom reusable blocks (e.g. countdown timers, custom badges, trust icons).
- **Liquid Assets (`upsert_liquid_asset`):** Upload custom `.css`, `.js`, `.svg`, and font files.
- **Product Card Chrome (`get_product_card_settings`):** Customize the product card UI across collection grids (show/hide discount badge, quick add-to-cart button, rating stars, secondary image on hover).

---

## 5. High-Converting Funnel Builder (`/dashboard/funnels`)
Designed specifically for performance media buyers running TikTok and Meta ads on single viral hero products:
- **1-Page Conversion Architecture:** Eliminates standard website header/navigation friction. Combines rich landing page copy with an embedded 1-step checkout at the bottom.
- **Sticky Buy Button:** Mobile floating CTA button that smoothly scrolls customer down to the order form.
- **Bump Offers & Upsells:** 1-click add-on items right before order confirmation (e.g. *"Add extra battery for only 99 EGP"*).

---

## 6. Custom Pages Management (`/dashboard/website-pages`)
Merchants can create static informational and policy pages essential for consumer trust and Google Ads merchant approval:
- About Us (من نحن)
- Privacy Policy (سياسة الخصوصية)
- Refund & Exchange Policy (سياسة الاستبدال والاسترجاع)
- Shipping & Delivery Information (الشحن والتوصيل)
- Contact Us (اتصل بنا)
- FAQ (الأسئلة الشائعة)

---

## 7. Custom Domains & DNS Routing (`/dashboard/domains`)
Every store receives a free `*.vondera.io` subdomain out of the box (e.g. `qaf.vondera.io`).
Connecting a branded custom domain:
1. Enter domain name (e.g. `qafegypt.com`).
2. Add DNS records at registrar (Namecheap, GoDaddy, Cloudflare):
   - **Type A:** Points `@` to Vondera Edge IP.
   - **Type CNAME:** Points `www` to `domains.vondera.app`.
3. Auto-SSL: Cloudflare edge automatically provisions a free SSL certificate within 15–30 minutes.

---

## 8. Limits, Quirks & Pro-Tips
- **Hallmark Principle:** When performing visual redesigns, always branch the website version first. Applying a theme directly to an active version overwrites section settings.
- **Mobile-First Layout:** Over 88% of Egyptian e-commerce traffic is mobile. Always preview builder sections in mobile viewport mode (390px width) before publishing.
