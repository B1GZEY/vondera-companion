# Vondera Deep Dive: Products, Catalog & Inventory Management (02-products-inventory.md)

> **Module Route:** `/dashboard/products` | `/dashboard/products/add` | `/dashboard/products/collections` | `/dashboard/products/warehouse`  
> **Backend Service:** Catalog & Inventory Microservice (`production.api.vondera.app/api/v1/products`)  
> **MCP Tool Schemas:** `create_product`, `create_product_with_variants`, `update_product`, `duplicate_product`, `delete_product`, `list_products`, `get_product`, `list_product_variants`, `add_product_variant`, `update_warehouse_quantity`, `list_low_stock_products`, `list_categories`, `list_subcategories`, `set_product_bundles`, `set_product_merchandising`  
> **Visual Reference:** `knowledge/screenshots/mod_products_en.png`, `knowledge/screenshots/form_product_standard_full.png`

---

## 1. Business Purpose & Scope
The Products module gives merchants complete control over their physical and digital catalog, variant matrix, warehouse stock, and pricing tiers.
Key business functions:
- Managing simple SKUs and complex multi-attribute variants (Size x Color x Material).
- Building conversion-boosting Group Bundles and Quantity Discount Tiers.
- Tracking live stock across warehouses with low-stock alerts.
- Grouping items into structured Collections and Sub-categories for storefront navigation.
- Optimizing product page conversion with native Size Charts and Custom Fields (engraving, personalization).

---

## 2. Product Archetypes: Standard vs Group Bundle vs Digital

When clicking `New Product` (`/dashboard/products/add`), Vondera prompts the merchant to select the product model:

### Archetype A: Standard Product (المنتج الفردي القياسي)
- Independent physical SKU with its own inventory, barcode, variants, and dedicated product page.
- Best for apparel, watches, electronics, cosmetics, and packaged goods.

### Archetype B: Group Bundle (الباقة / العرض المجمع)
- A virtual bundle combining 2 or more existing catalog products sold as a single package.
- **Pricing Modes:**
  - *Fixed Bundle Price:* Special promotional price (e.g. Watch + Wallet for 999 EGP).
  - *Auto-Summed Price:* Dynamically sums the current price of included items with an optional bundle discount.
- **Inventory Sync:** Automatically decrements the individual component items from the warehouse upon sale. Prevents overselling bundled stock.

### Archetype C: Digital Product (المنتج الرقمي)
- Toggled on within the product editor via `Digital product` switch.
- Disables physical shipping, delivery fees, and courier assignment at checkout.
- Enables file attachment or download link delivery upon successful payment.

---

## 3. Product Editor Field Guide & Form Sections

### Section 1: Basic Information (البيانات الأساسية)
- **Language Mode:** `Arabic (Default)` and `English`. Merchant can enter bilingual titles and descriptions.
- **Product Title:** String (Required, max 100 characters). Visual character counter (`0 / 100`).
- **Media Gallery:**
  - Multi-file drag & drop image uploader.
  - Image optimization engine (supports JPEG, PNG, WebP up to 4MB).
  - `Pick from Gallery`: Reuse existing media from the central Media Library without re-uploading.
- **Product Description:**
  - Rich text editor based on Quill (`.ql-editor`).
  - Tools: Bold, Italic, Underline, Bullet lists, Headings (H1-H3), Text alignment, Hyperlinks.
  - `Raw HTML View (</>)`: For inserting custom HTML badges, responsive tables, or iframe video embeds (YouTube / Vimeo).
  - Insert image directly from media gallery into body copy.

### Section 2: Pricing & Multi-Market Matrix (التسعير)
Vondera uses a market-scoped pricing architecture (`prices.EG`):
- **Price (سعر البيع):** Required selling price in store currency (EGP).
- **Crossed Price (السعر المشطوب):** Compare-at price for discount badges (e.g. `Price: 450 EGP`, `Crossed Price: 600 EGP` -> shows `25% OFF` on storefront).
- **Cost / Buying Price (سعر التكلفة):** Private merchant field for Gross Margin and Profit & Loss (P&L) reporting. Never visible to customers.
- **Tax Percentage (نسبة الضريبة):** VAT percentage applied to line item (default 14% in Egypt if enabled).

### Section 3: Inventory & Warehouse (المخزن والمخزون)
- **SKU (Stock Keeping Unit):** Merchant stock code for inventory tracking.
- **Barcode / EAN:** Supports UPC/EAN barcode scanning for physical retail POS and warehouse handheld scanners.
- **Stock Quantity (الكمية):** Current units on hand in warehouse.
- **Track Quantity (تتبع المخزون):** Toggle. When enabled, stops orders when stock hits 0.
- **Continue Selling When Out of Stock (السماح بالطلب عند نفاد المخزون):** Allows pre-orders or dropshipping backlog.

### Section 4: Variants Matrix (المتغيرات)
- **Option Types:** Default types (`Size`, `Color`, `Material`) or custom attributes.
- **Option Values:** Comma-separated entries (e.g. Size: `S`, `M`, `L`, `XL`; Color: `Black`, `Navy`, `White`).
- **Matrix Generator:** Automatically multiplies options (e.g. 4 sizes x 3 colors = 12 distinct SKU variants).
- **Per-Variant Controls:**
  - Custom SKU per variant.
  - Distinct price and crossed-price per variant.
  - Variant-specific stock allocation.
  - Variant image assignment (clicking Color: "Navy" swaps product photo on storefront to the navy bag).

### Section 5: Product Offers & Quantity Breaks (عروض الكميات)
Directly increases Average Order Value (AOV):
- Tier 1: Buy 1 piece -> Standard price (e.g. `250 EGP`).
- Tier 2: Buy 2 pieces -> Tier discount (e.g. `450 EGP` -> Save 50 EGP).
- Tier 3: Buy 3 pieces -> Free Shipping or steep discount (e.g. `600 EGP` + Free Delivery).
- Storefront displays interactive radio buttons on PDP.

### Section 6: Meta Fields & Custom Personalization (الحقول المخصصة)
- **Size Chart Modal:** Attach a visual sizing table to the PDP.
- **Custom Customer Inputs:**
  - Text input for custom engraving / name embroidery.
  - File upload for custom photo printing (t-shirts, mugs, phone cases).

---

## 4. Collections & Taxonomy Management (`/dashboard/products/collections`)
- **Parent Categories:** Top-level taxonomy (e.g. `Men`, `Women`, `Accessories`).
- **Sub-Categories:** Nested children (e.g. `Men > T-Shirts > Oversized`).
- **Featured Collection:** Toggle displaying collection on homepage grid.
- **Custom SEO Slug:** Automatic or custom URL slug (`qaf.vondera.io/category/summer-collection`).

---

## 5. Warehouse & Stock Replenishment (`/dashboard/products/warehouse`)
- Unified table showing all SKUs across the entire store.
- **Inline Stock Adjustment:** Adjust stock numbers directly from the table without opening individual product edit forms.
- **Low Stock Filter:** Instantly filters products with stock under threshold (<5 units).
- **Out of Stock Filter:** Lists completely depleted SKUs for supplier re-orders.

---

## 6. Limits, Platform Quirks & Pro-Tips
- **Crucial Quirk ("Publish without a collection?"):** Clicking `Save Product` when no collection is assigned triggers a confirmation modal: *"Do you want to publish this product without assigning it to a collection?"*. The product saves successfully regardless of choice.
- **MCP Data Structure Rule:** In API/MCP payloads, prices MUST be structured under `{ prices: { EG: { price: 100, crossedPrice: 150 } } }`, NOT top-level `price`.
- **Options vs Variants Consistency:** When creating a product with variants, the API strictly rejects payloads where `options` has keys but `variants` is empty. Always use `create_product_with_variants` to generate both simultaneously.
