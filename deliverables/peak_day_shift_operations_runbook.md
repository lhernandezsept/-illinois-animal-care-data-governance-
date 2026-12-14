# Peak-Day Manager & Shift Operations Runbook (Portage Park, Chicago)

* **Regulatory Baseline:** Illinois Animal Welfare Act (`8 Ill. Adm. Code § 25.120`) & Illinois Animal Control Act
* **Facility Footprint:** 3,500 Sq. Ft. (`Yard A` 1:8 Small/Senior Cap, `Zones B & C` 1:10 Adult Rotation, 50-Unit Boarding Zone)
* **Governance Views:** `vw_active_shift_handoff`, `vw_vaccine_compliance_audit`, `vw_medication_and_handling_alerts`, `CHK_PET_WEIGHT_LOSS_ALERT`

---

## 1. Empirical Peak-Day Telemetry (`2026` Actual vs. `2027` Forecast)

Extracted directly from `portfolio_service_billings.csv` and `portfolio_service_billings_2027_projected.csv`:

* **2026 #1 Peak Revenue Day (`2026-12-28`):** **6** paid check-ins/bookings (**6** unique pets, **31** billed boarding nights, **6** medication protocols, **0** finicky-pet nutrition toppers) generating **$3,183.66** net collected revenue.
* **2027 #1 Projected Peak Day (`2027-12-28`):** **7** paid check-ins/bookings (**7** unique pets, **34** billed boarding nights, **7** medication protocols, **0** nutrition toppers) generating **$3,130.83** projected revenue.

---

## 2. Time-Blocked Store Manager vs. Floor Staff Responsibilities

* **06:30 – 10:00 AM (Morning Meds, Scale Audits & Wave 1 Drop-Off):**
  * **Store Manager (`store_manager`):** Audits `vw_vaccine_compliance_audit` before 7:00 AM doors open; manages double-gate lobby airlock and stages `36–48 in.` fold-flat surge crates; escalates any `>= 5%` Red-Alert weight dips (`CHK_PET_WEIGHT_LOSS_ALERT`).
  * **Floor Staff (`Layer 4`):** Senior/Med Tech weighs long-stay pets pre-feeding, administers AM medications (`vw_medication_and_handling_alerts`), and serves micro-meals/toppers in `Yard A` quiet runs; two Yard Handlers initiate Wave 1 90-minute play blocks (`Zones B & C` at 1:10 ratio, `Yard A` capped at 8 pets).
* **10:00 AM – 02:30 PM (Sanitation Turnover, Enrichment Walks & Go-Home Washes):**
  * **Store Manager (`store_manager`):** Audits mid-day `vw_active_shift_handoff` board, verifies `RUN-SM-01 <= 25.0 lbs` enclosure compliance, and unlocks removable PVC dividers on `RUN-MD-01` / `RUN-LG-01` for incoming multi-pet family stays.
  * **Floor Staff (`Layer 4`):** Sanitation Tech power-washes vacated runs along the 4-ft trench-drain corridor (`322.5 sq. ft.`); Grooming/Enrichment Tech completes Platinum **Go-Home Fresh Washes** in `GROOM-BAY` (or issues Jan–Mar off-peak vouchers during holiday blackout dates) and Gold **1-on-1 Enrichment Walks**.
* **02:30 – 07:00 PM (Wave 2 Pick-Ups, PM Meds & Quiet-Zone Feeding):**
  * **Store Manager (`store_manager`):** Leads checkout handoffs with Gold/Platinum families (reviewing meal intake logs) and verifies emergency agent contacts (`XCHK_IL_EMERGENCY_AGENT`) for all new overnight holiday check-ins.
  * **Floor Staff (`Layer 4`):** Senior/Med Tech administers PM medications, attaches door privacy screens to finicky-eater runs (`weight_delta_pct <= -3.0%`), and logs `0%–100%` dinner intake; Yard Handlers complete evening potty rotations and secure airlock gates.
* **07:00 PM – 06:30 AM (Overnight Welfare & Biosecurity Watch):**
  * **Store Manager (`store_manager`):** Signs off on daily closing KPIs (`vw_partner_population_insights` and `vw_annual_revenue_summary`).
  * **Floor Staff (`Layer 4`):** Overnight Care Specialist logs 2-hour visual and respiratory wellness checks (`8 Ill. Adm. Code § 25.120`) across `SUITE-XL-01` seniors, `Yard A` guests, and the `Isolation Room`.

---

## 3. Chicago Peak-Day Shift Staffing & Gross Labor Margin Model

* **Peak-Day Labor Schedule (52 Total Hours = `$1,176.00`):** 1 Store Manager (`8 hrs @ $32.00/hr = $256.00`) + 4 Day/Evening Floor & Med/Groom Techs (`32 hrs @ $20.50/hr = $656.00`) + 1 Overnight Care Specialist (`12 hrs @ $22.00/hr = $264.00`).
* **2026 Peak-Day Gross Labor Margin:** **$3,183.66** revenue − **$1,176.00** labor = **+$2,007.66** contribution (**63.1%** gross margin after direct floor labor).
* **2027 Projected Peak-Day Gross Labor Margin:** **$3,130.83** revenue − **$1,176.00** labor = **+$1,954.83** contribution (**62.4%** gross margin after direct floor labor).
