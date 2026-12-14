# Live Pet Service Progress & Client Request Module (2026)

## Overview
This module upgrades static end-of-day pet care reports into an **interactive, milestone-driven progress bar** embedded in client pet profiles. Staff log standard care tasks once, automatically advancing client visibility while enabling structured mid-service check-ins (photo requests, eligible add-on services, and care notes) governed by stage-based cutoff rules.

## Repository Structure
- `sql/service_progress_schema.sql` — PostgreSQL DDL tables (`ON DELETE RESTRICT` auditability) and `vw_pet_active_progress` reporting view.
- `data/progress_samples/` — 2026 relational CSV datasets covering 4 end-to-end service scenarios:
  - `service_stage_templates.csv` (5-step blueprints for Daycare, Grooming, Boarding, Transport)
  - `service_addons_catalog.csv` (2026 add-on SKUs, pricing, and `max_allowed_step` cutoffs)
  - `booking_progress_logs.csv` (Timestamped milestone logs, JSONB care metrics, and media links)
  - `client_live_requests.csv` (Client requests with `FULFILLED` and `DECLINED_CUTOFF` audit states)
  - `service_billings.csv` (2026 billing records reflecting fulfilled add-on charges)
- `prototype/pet_progress_prototype.html` — Standalone interactive UI prototype featuring a **Client View / Staff View** role toggle.

## Data Dictionary & Business Rules

| Table | Primary Key | Key Governance & Business Logic |
|---|---|---|
| `service_stage_templates` | `stage_template_id` | Maps each `service_type` to 5 ordered steps (`20%`–`100%`) and defines `allows_client_addons`. |
| `service_addons_catalog` | `addon_sku` | Enforces `max_allowed_step` so add-ons automatically lock before checkout/wrap-up stages. |
| `booking_progress_logs` | `progress_log_id` | Links staff actions (`completed_by_staff_id`) and JSONB care metrics to live progress nodes. |
| `client_live_requests` | `request_id` | Captures `PHOTO_UPDATE`, `ADD_ON_SERVICE`, and `CARE_NOTE_UPDATE` with stage-at-submission tracking. |
| `service_billings` | `billing_id` | Syncs `FULFILLED` add-on fees into `total_billed` while excluding `DECLINED_CUTOFF` requests. |
