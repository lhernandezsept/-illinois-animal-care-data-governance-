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

---

## Multi-Silo Operational Governance Log (`data/daily_ops_log.csv`)

Captures shift-level operational throughput, First-Pass Yield (FPY), rework labor, and Cost of Poor Quality (COPQ) across all five facility silos (`Daycare Floor`, `Grooming Bay`, `Boarding Wing`, `Transport Dispatch`, and `Front Desk / Storefront`). Feeds `scripts/generate_silo_summaries.py`, `prototype/ops_escalation_hub.html`, and `sql/daily_ops_governance.sql` (`vw_daily_ops_financial_impact`).

### Table Field Specifications

| Column Name | Data Type | Constraint / Key | Description & Governance Rule |
| :--- | :--- | :--- | :--- |
| `log_id` | `VARCHAR(20)` | `PRIMARY KEY` | Unique operational shift log identifier (e.g., `OPS-101`). |
| `service_date` | `DATE` | `NOT NULL` | Operational shift date (`YYYY-MM-DD`), aligned with `service_billings.service_date`. |
| `shift_window` | `VARCHAR(10)` | `NOT NULL` | Shift identifier (`AM` or `PM`), matching `floor_shift_roster` shift windows. |
| `facility_zone` | `VARCHAR(50)` | `NOT NULL` | Operational silo (`Daycare Floor`, `Grooming Bay`, `Boarding Wing`, `Transport Dispatch`, `Front Desk / Storefront`). |
| `service_type` | `VARCHAR(30)` | `NOT NULL` | Service line (`Daycare`, `Grooming`, `Boarding`, `Transport`), matching `porfolio_service_bookings.service_type`. |
| `booking_id` | `VARCHAR(20)` | `FOREIGN KEY` (Nullable) | Optional link to `porfolio_service_bookings.booking_id` (e.g., `BK-901`); `NONE` for group-wide shift events. |
| `pet_id` | `VARCHAR(20)` | `FOREIGN KEY` (Nullable) | Optional link to `portfolio_pets.pet_id` (e.g., `PET-501`); `NONE` for facility-wide operations. |
| `invoice_id` | `VARCHAR(30)` | `FOREIGN KEY` (Nullable) | Optional link to `portfolio_service_billings.invoice_id` to calculate net margin after COPQ leakage. |
| `status` | `VARCHAR(10)` | `CHECK (GREEN, YELLOW, RED)` | Traffic-light governance status: `GREEN` (standard flow), `YELLOW` (watch / donor micro-burst), `RED` (hold / executive SOR escalation). |
| `ui_color_hex` | `VARCHAR(10)` | Hex Color Code | Standardized UI badge hex (`#16A34A` Green, `#D97706` Amber, `#DC2626` Red) synced across boards and dashboards. |
| `blocker` | `TEXT` | — | Concise floor note describing active bottlenecks, donor flex actions, or client service-recovery adjustments. |
| `owner` | `VARCHAR(50)` | — | Single accountable shift lead or coordinator assigned to resolve a `YELLOW` or `RED` item. |
| `eta` | `VARCHAR(30)` | — | Target resolution or clearance timestamp (`On Track` for `GREEN` zones; explicit clock ETA for holds). |
| `customer_impact` | `VARCHAR(5)` | `Yes` / `No` | Filter flag routing delays (`Yes`) directly to the **Storefront & Client Ops Brief**. |
| `units_produced` | `INT` | `NOT NULL` | Total discrete animal care tasks completed (care milestones, feeding/med logs, grooming stages, sanitation checks, transport stops). |
| `first_pass_units` | `INT` | `NOT NULL` | Tasks completed on schedule under **8 Ill. Adm. Code § 25.120** with zero rework or client recovery credits (`FPY % = first_pass_units / units_produced`). |
| `rework_mins` | `INT` | `DEFAULT 0` | Staff labor minutes spent resolving delays, re-running equipment/checks, or handling client recovery. |
| `copq_usd` | `NUMERIC(10,2)` | `DEFAULT 0.00` | Cost of Poor Quality in USD (complimentary add-on credits, route detour fuel/labor, or wasted supplies). |

---

## Staff Timecards & Attendance Verification (`data/progress_samples/staff_timecards_2026_12_13.csv`)

Verifies actual employee clock-in/clock-out punches against scheduled floor roster assignments (`floor_shift_roster_2026_12_13.csv`), enforces Illinois One Day Rest in Seven Act (ODRISA) meal-break compliance (`>= 20 mins` for shifts `>= 7.5 hrs`), and links unapproved rework overtime directly to Cost of Poor Quality (`COPQ`) events. Defined in `sql/09_staff_timecards_audit.sql` (`vw_staff_attendance_compliance`).

### Table Field Specifications

| Column Name | Data Type | Constraint / Key | Description & Governance Rule |
| :--- | :--- | :--- | :--- |
| `timecard_id` | `VARCHAR(20)` | `PRIMARY KEY` | Unique timekeeping audit identifier (e.g., `TC-2026-001`). |
| `staff_id` | `VARCHAR(20)` | `FOREIGN KEY` (`NOT NULL`) | Links to `floor_shift_roster.assigned_staff_id` (e.g., `STF-01`). |
| `staff_role` | `VARCHAR(50)` | `NOT NULL` | Assigned operational role (e.g., `Senior Care Specialist`, `Playgroup Floor Lead`). |
| `service_date` | `DATE` | `NOT NULL` | Shift date (`YYYY-MM-DD`), joined with `floor_shift_roster.service_date`. |
| `assigned_zone` | `VARCHAR(60)` | `NOT NULL` | Primary facility zone or dispatch hub covered during the shift. |
| `scheduled_start` | `TIME` | `NOT NULL` | Scheduled shift start timestamp from the roster. |
| `scheduled_end` | `TIME` | `NOT NULL` | Scheduled shift end timestamp from the roster. |
| `actual_clock_in` | `TIME` | `NOT NULL` | Verified POS/timeclock arrival timestamp. |
| `actual_clock_out` | `TIME` | Nullable | Verified POS/timeclock departure timestamp (`NULL` flags `MISSING_PUNCH`). |
| `meal_break_mins` | `INT` | `CHECK (meal_break_mins >= 20)` | Unpaid meal break duration enforcing Illinois ODRISA labor compliance. |
| `total_paid_hours` | `NUMERIC(5,2)` | `NOT NULL` | Net paid shift hours after deducting unpaid meal breaks. |
| `variance_mins` | `INT` | `DEFAULT 0` | Difference in minutes between scheduled and actual worked duration (flags late arrivals or overtime). |
| `attendance_status` | `VARCHAR(25)` | `CHECK (...)` | Audit classification: `VERIFIED_ON_TIME`, `FLAG_LATE_ARRIVAL`, `FLAG_UNAPPROVED_OT`, or `MISSING_PUNCH`. |
| `supervisor_verified_by` | `VARCHAR(50)` | Nullable | Manager or shift lead audit sign-off (e.g., `MGR-01 (Lisbeth H.)`). |
| `audit_notes` | `TEXT` | — | Operational context tying variance to donor micro-burst coverage or COPQ rework events. |

---

## Workflow Filter Analytics Datasets (`ops_fpy_bottlenecks.csv` & `ops_zero_slack_capacity.csv`)

Powers the four operational filter modes across the **Multi-Silo Workflow & Governance Navigator** and **Ops & Escalation Hub**:
1. **First-Pass Yield (`data/ops_fpy_bottlenecks.csv` / `sql/10_fpy_bottleneck_analytics.sql`):** Tracks `units_inspected`, `first_pass_units`, `fpy_pct`, and `governance_tier`.
2. **Bottlenecks (`data/ops_fpy_bottlenecks.csv` / `vw_fpy_and_bottleneck_filter`):** Isolates `is_bottleneck = TRUE`, `bottleneck_type`, `queue_delay_mins`, and `rework_mins`.
3. **Route Sequence (`data/transport_samples/transport_route_performance_eval.csv`):** Validates `IN_ORDER` vs. out-of-order route duration variance.
4. **Zero-Slack Capacity (`data/ops_zero_slack_capacity.csv` / `sql/11_zero_slack_capacity_view.sql`):** Tracks `utilization_pct` (`>=90%` zero-slack shifts), `donor_zone` -> `receiving_zone` 20-minute micro-bursts, and `overtime_avoided_usd`.

---

## Operational Governance Glossary

* **Zero-Slack Capacity:** An operating state where every facility zone or department runs at ≥95% utilization with zero idle headcount or schedule buffer. Rather than pulling staff off critical lines for entire shifts, bottlenecks are absorbed through time-boxed **20-minute donor micro-bursts**, supervisor float coverage, and upstream task re-sequencing.
* **Shift Roster (`floor_shift_roster`):** The operational baseline linking qualified staff IDs (`STF-01`–`STF-04`) to specific facility zones, pet-to-handler ratios, and high-care protocols under **8 Ill. Adm. Code § 25.120**, audited against actual POS punches in `staff_timecards`.
* **Donor Micro-Burst:** A strict 15–20 minute cross-trained deployment from an adjacent `GREEN` zone into a constrained `YELLOW` zone to clear an immediate queue jam without pushing the donor zone behind schedule.
* **First-Pass Yield (FPY):** The percentage of discrete animal care tasks (feeding/med logs, playgroup rotations, grooming stages, sanitation checks, and transport stops) completed on schedule and in full regulatory compliance with zero rework or client recovery credits.
* **Cost of Poor Quality (COPQ):** Direct financial leakage caused by operational friction—including complimentary service credits, rework overtime labor, and route detour costs—tracked in `vw_daily_ops_financial_impact`.
