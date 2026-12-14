# 01. Field Specifications: `service_billings` Table

* **Source File:** `portfolio_service_billings.csv`
* **Database Schema & Table:** `core.service_billings`
* **Table Grain:** One row per billed service transaction (`invoice_id`), linked to `core.clients(client_id)` and `core.pets(pet_id)`.

| Column Name | Data Type | Nullable | Constraint / Format | Description & Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `invoice_id` | `VARCHAR(16)` | No | `PRIMARY KEY`, `^INV-[0-9]{4}-[0-9]{5,}$` | Unique system invoice identifier (e.g., `INV-2026-50001`). |
| `client_id` | `VARCHAR(12)` | No | `FOREIGN KEY` -> `core.clients(client_id)` | Links the billing ledger entry to the financially responsible owner account. |
| `pet_id` | `VARCHAR(12)` | No | `FOREIGN KEY` -> `core.pets(pet_id)` | Links the billed service to the specific animal receiving care. |
| `service_date` | `DATE` | No | ISO-8601 (`YYYY-MM-DD`) | Date of service check-in or billing execution. |
| `billing_month` | `CHAR(7)` | No | `YYYY-MM` | Partition key used for monthly seasonality and revenue rollups. |
| `service_type` | `VARCHAR(35)` | No | `NOT NULL` | Service category (`Overnight Boarding`, `Group Daycare`, `Grooming & Coat Care`, `Daycare + Grooming Bundle`). |
| `enclosure_tier` | `VARCHAR(20)` | No | `NOT NULL` | Assigned enclosure or play-yard code (`CRATE-SM-STK`, `RUN-SM-01`, `RUN-MD-01`, `RUN-LG-01`, `SUITE-XL-01`, `YARD-*`, `GROOM-BAY`). |
| `service_units` | `INTEGER` | No | `CHECK (service_units >= 1)` | Number of billed nights (boarding) or session days (daycare/grooming). |
| `base_unit_rate` | `DECIMAL(8,2)` | No | `CHECK (base_unit_rate >= 0)` | Tiered base rate in USD (`$42–$135`) governed by service line and weight tier. |
| `holiday_surcharge` | `DECIMAL(8,2)` | No | `DEFAULT 0.00` | Peak holiday window fee (`$15/night` during Thanksgiving and late-December surges). |
| `med_care_addon` | `DECIMAL(8,2)` | No | `DEFAULT 0.00` | Daily medication/special-handling administration fee (`$10/unit`) for flagged care profiles. |
| `nutrition_topper_addon` | `DECIMAL(8,2)` | No | `DEFAULT 0.00` | Pre-approved palatability topper fee (`$6/night`) for finicky long-stay animals (`weight_delta_pct <= -3.0%`). |
| `subtotal_usd` | `DECIMAL(10,2)` | No | `CHECK (subtotal_usd >= 0)` | Pre-tax sum of base charges, holiday surcharges, and care/nutrition add-ons. |
| `il_tax_usd` | `DECIMAL(8,2)` | No | `DEFAULT 0.00` | Chicago/Illinois applicable tax (`10.25%`) applied to taxable grooming and retail nutrition toppers. |
| `total_billed_usd` | `DECIMAL(10,2)` | No | `subtotal_usd + il_tax_usd` | Gross invoice amount billed to the client account. |
| `net_collected_usd` | `DECIMAL(10,2)` | No | `CHECK (net_collected_usd >= 0)` | Realized cash collected (`total_billed_usd` when `payment_status = 'Paid'`, else `0.00`). |
| `payment_status` | `VARCHAR(15)` | No | `IN ('Paid','Pending','Refunded','Voided')` | Financial settlement state retained for audit reconciliation. |
| `payment_method` | `VARCHAR(20)` | No | `NOT NULL` | Categorical tender type (`Card on File`, `POS Tap`, `ACH Transfer`)—zero raw card/bank numbers stored. |
| `processor_ref_token` | `VARCHAR(20)` | No | `^TXN-[A-F0-9]{10}$` | One-way SHA-256 payment processor reference token for PCI-DSS scope minimization. |
