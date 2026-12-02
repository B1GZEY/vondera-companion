# Vondera Deep Dive: Shipping, Logistics & Courier Integrations (09-shipping-couriers.md)

> **Module Route:** `/dashboard/settings?section=shipping-settings` | `/dashboard/settings?section=shipping-options` | `/dashboard/orders/couriers`  
> **Backend Service:** Logistics Microservice (`production.api.vondera.app/api/v1/shipping`)  
> **MCP Tool Schemas:** `list_system_couriers`, `list_couriers`, `create_courier`, `update_courier`, `delete_courier`, `list_shipping_options`, `create_shipping_option`, `update_shipping_option`, `get_shipping_settings`, `update_shipping_settings`  
> **Visual Reference:** `knowledge/screenshots/settings_shipping-settings.png`, `knowledge/screenshots/settings_shipping-options.png`

---

## 1. Business Purpose & Scope
Logistics makes or breaks e-commerce businesses in Egypt. Merchants must coordinate delivery across 27 governorates, handle physical COD cash collection by couriers, manage returned shipments, and print barcode air waybills (AWBs).
The Shipping module automates the entire supply chain:
- Integrating directly with Egypt's premier courier networks (Bosta, Wingzz, Turbo, etc.).
- Managing custom internal delivery fleets for same-day local delivery.
- Configuring zone-based delivery pricing across Egypt's 27 governorates.
- Two-way status synchronization between courier drivers and the merchant dashboard.

---

## 2. Integrated System Couriers vs Custom Fleet

### A. Integrated System Couriers (`list_system_couriers`):
Pre-built API integrations where Vondera communicates directly with the courier's servers:
- **Bosta (بوسطة):** Market leader in Egyptian e-commerce logistics; nationwide coverage, next-day delivery in major metros.
- **Wingzz (وينجز):** High-speed urban logistics with deep sub-zone coverage and automated dispatch.
- **Turbo (توربو):** High-efficiency regional and Delta distribution.
- **Filtareq (في الطريق):** Flexible cash collection and returns handling.
- **Quick Connect & Aramex:** Cross-border and nationwide enterprise shipping.
- **Features of Integrated Couriers:**
  - 1-Click Air Waybill (AWB) generation with official courier barcode.
  - Automatic pickup request scheduling (Courier driver dispatched to merchant's warehouse).
  - Real-time live webhook tracking (Driver updates status -> Vondera updates instantly).
  - COD reconciliation: Tracks cash collected by courier awaiting merchant remittance.

### B. Custom Courier Fleets (`create_courier`):
Designed for merchants with their own motorcycle messengers or local regional couriers:
- **Fields:** Courier Name, Contact Phone Number, Default Delivery Cost (EGP), Return/Failed Delivery Cost (EGP), Internal Notes.
- **Operations:** Orders can be assigned to custom messengers; delivery status is updated manually by merchant staff.

---

## 3. Shipping Options & Governorate Zones (`shipping-options`)

Egypt's delivery costs vary significantly by geography:
- **Default Structure:** 27 governorate zones covering the Arab Republic of Egypt.
- **Standard Zone Clusters:**
  1. *Greater Cairo (القاهرة الكبرى):* Cairo, Giza, Qalyubia (Standard rate: `45 - 60 EGP`, 24-48h).
  2. *Alexandria & Delta (الإسكندرية والدلتا):* Alexandria, Beheira, Gharbia, Dakahlia, Sharkia, Monufia, Kafr El Sheikh, Damietta (`60 - 75 EGP`, 2-3 days).
  3. *Canal Zone (مدن القناة):* Port Said, Ismailia, Suez (`65 - 80 EGP`, 2-3 days).
  4. *Upper Egypt (صعيد مصر):* Beni Suef, Faiyum, Minya, Assiut, Sohag, Qena, Luxor, Aswan (`80 - 110 EGP`, 3-5 days).
  5. *Red Sea & Frontier (المحافظات الحدودية):* Red Sea (Hurghada), South Sinai (Sharm El Sheikh), Matrouh, New Valley (`100 - 140 EGP`, 4-7 days).
- **Pricing Strategies:**
  - *Flat Rate Shipping:* Uniform price across Egypt (e.g. `65 EGP` flat).
  - *Zone-Based Pricing:* Exact rates per governorate cluster.
  - *Free Shipping Threshold:* Automatic free shipping when cart exceeds value (e.g. free on orders above `1,000 EGP`).

---

## 4. Automation Rules & Operational Toggles (`shipping-settings`)

1. **Auto-Assign Courier (التعيين التلقائي لشركة الشحن):**
   - Toggle switch. When enabled, every confirmed order is immediately assigned to the merchant's designated Default Courier without manual intervention.
2. **Default Courier Selector:**
   - Dropdown setting the primary courier partner (e.g. Wingzz or Bosta).
3. **Checkout Shipping Zones (إظهار مناطق الشحن الفرعية):**
   - Allows customers to select specific sub-zones/districts (e.g. Cairo -> New Cairo -> Tagamoa 5th Settlement vs Heliopolis) for micro-precision courier routing.
4. **Status Sync (مزامنة الحالة من شركة الشحن):**
   - Toggle switch. Automatically advances order status when the courier API reports milestones (`Out for delivery` -> `Delivered` -> `Failed`).

---

## 5. In-Store / Storefront Pickup Locations
For merchants with physical retail branches:
- Enabled in `Settings > Checkout Settings > Fulfillment > Storefront pickup`.
- Merchant adds physical locations with Address, Phone, and Opening Hours (e.g. *Maadi Branch, 9R Shatr 2 Zahra El Maadi*).
- Customer can choose "Store Pickup" at checkout, bypassing delivery fees completely.

---

## 6. Limits, Quirks & Pro-Tips
- **Courier Return Costs:** In Egypt, failed COD deliveries still incur a return fee from the courier (usually 50% of the original shipping fee). Documenting this in the Expenses tracker is vital for true net profit accounting.
- **Air Waybill Printing:** Always use 4x6 inch direct thermal labels for courier AWBs to prevent ink smudging during package transit.
