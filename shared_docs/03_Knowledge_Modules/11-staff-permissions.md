# Vondera Deep Dive: Team Members, Staff Roles & Access Control (11-staff-permissions.md)

> **Module Route:** `/dashboard/settings?section=team-members` | `/dashboard/statistics/team`  
> **Backend Service:** Auth & RBAC Microservice (`production.api.vondera.app/api/v1/employees`)  
> **MCP Tool Schemas:** `list_employees`, `get_employee`, `create_employee`, `delete_employee`, `get_employee_access`, `update_employee_access`, `get_analytics_team`  
> **Visual Reference:** `knowledge/screenshots/settings_team-members.png`

---

## 1. Business Purpose & Scope
As an e-commerce business in Egypt grows, the founder can no longer manage telesales, packaging, and advertising alone. However, granting employees unrestricted dashboard access introduces severe risks:
- Leaking supplier buying prices (COGS) and profit margins.
- Accidental tampering with payment gateways or bank account numbers.
- Theft of customer contact databases (exporting phone numbers to competitors).
The Staff & Permissions module enforces Role-Based Access Control (RBAC) to delegate tasks safely.

---

## 2. Core Employee Roles & Account Types

When inviting a new team member (`create_employee`), the merchant selects an account type:

| Account Type | Primary Responsibility | Recommended Permission Flags |
|---|---|---|
| **Admin (مدير النظام)** | Store co-owner, general manager, or trusted operations director. | Unrestricted access across all modules (Orders, Products, Customers, Analytics, Settings). |
| **Sales (مسؤول المبيعات / تلي سيلز)** | WhatsApp customer support, phone confirmation, and manual order creation. | `orders: true`, `customers: true`, `products: read-only`, `analytics: false`, `settings: false`. |
| **Warehouse (أمين المخزن / مسؤول التجهيز)** | Packaging, printing air waybills, stock counting, and handing parcels to couriers. | `orders: true` (restricted to confirmed/ready orders), `warehouse: true`, `customers: false`, `financials: false`. |

---

## 3. Granular Access Flags (`update_employee_access`)

In addition to high-level roles, merchants can toggle granular boolean permission flags for each team member:
- `orders`: Access to the orders list, status changes, and manual order creation.
- `products`: Ability to view, create, edit, and delete catalog products.
- `customers`: Access to customer phone numbers and purchase history.
- `analytics`: Access to store revenue, profit margins, and performance reports.
- `settings`: Access to store payment gateways, domains, courier credentials, and employee management.
- `discounts`: Ability to create promo codes.
- `marketing`: Access to campaign broadcasts and tracking pixels.

---

## 4. Employee States & Security Enforcement

### A. Active vs Banned Status:
- **Active (نشط):** Employee has valid login credentials and can access assigned dashboard sections.
- **Banned / Suspended (محظور):** Instantly revokes session tokens and locks the employee out of the dashboard without deleting their past activity logs or commission attribution.

### B. Activity Logging & Commission Attribution:
- Every action (order status change, customer note added, refund processed) is stamped with the employee ID.
- Orders confirmed or created by an employee are attributed to their name in `/dashboard/statistics/team`, enabling accurate monthly sales commission payouts.

---

## 5. Limits, Quirks & Pro-Tips
- **Security Best Practice for Egyptian Telesales:** Never give telesales agents `analytics: true` or `settings: true`. They only need `orders: true` and `customers: true` to confirm and create orders.
- **Safe Offboarding:** When an employee leaves the company, always set them to `Banned` immediately rather than deleting them. Banning preserves order history integrity while instantly terminating dashboard access.
