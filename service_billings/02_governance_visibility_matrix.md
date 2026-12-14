# 02. Data Governance & Visibility Matrix: `service_billings` Table

* **Source File:** `portfolio_service_billings.csv`
* **Privacy & Financial Scope:** PCI-DSS Scope Minimization, Illinois Consumer Fraud & Deceptive Business Practices Act (`815 ILCS 505`), and 4-Layer RBAC/RLS.

| Column Name | Data Classification | Layer 1: Public Website (`vw_public_calendar`) | Layer 2: Newsletter / CRM (`vw_marketing_audience`) | Layer 3: Owner Portal (`vw_owner_portal_self`) | Layer 4: Staff & Financial Audit (`store_manager`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `invoice_id` | Financial Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `client_id` | Foreign Key Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `pet_id` | Foreign Key Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `service_date` / `billing_month` | Operational Timestamp | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `service_type` / `enclosure_tier` | Operational / Pricing | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `service_units` / `base_unit_rate` | Financial / Pricing | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `holiday_surcharge` / Add-Ons | Financial / Pricing | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `subtotal_usd` / `il_tax_usd` | Tax & Accounting | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `total_billed_usd` / `net_collected_usd` | Financial Settlement | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `payment_status` / `payment_method` | Financial Audit | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `processor_ref_token` | Tokenized Reference | **Hidden** | **Hidden** | **Masked** *(Last 4 chars)* | **Exposed** |

---

### Financial & PCI-DSS Governance Guardrails
* **Zero Raw Cardholder Data:** Primary Account Numbers (PANs), CVV codes, expiration dates, and ACH routing numbers are strictly excluded from `core.service_billings`; only tokenized processor references (`TXN-*`) are persisted.
* **Owner Self-Service Billing (`Layer 3`):** Authenticated pet owners view itemized invoices (`base_unit_rate`, `il_tax_usd`, `total_billed_usd`) strictly filtered by `auth.uid() = client_id`.
