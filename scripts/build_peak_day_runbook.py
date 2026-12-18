import pandas as pd

def get_peak_metrics(csv_path, year_label):
    df = pd.read_csv(csv_path)
    paid = df[df["payment_status"] == "Paid"].copy()
    daily = paid.groupby("service_date").agg(
        invoices=("invoice_id", "count"),
        pets=("pet_id", "nunique"),
        boarding_units=("service_units", lambda s: s[paid.loc[s.index, "service_type"] == "Overnight Boarding"].sum()),
        med_addons=("med_care_addon", lambda s: (s > 0).sum()),
        topper_addons=("nutrition_topper_addon", lambda s: (s > 0).sum()),
        revenue=("net_collected_usd", "sum")
    ).sort_values(["revenue", "invoices"], ascending=False)
    top_date = daily.index[0]
    row = daily.iloc[0]
    return {
        "year": year_label, "date": top_date, "invoices": int(row["invoices"]),
        "pets": int(row["pets"]), "boarding_units": int(row["boarding_units"]),
        "med_addons": int(row["med_addons"]), "topper_addons": int(row["topper_addons"]),
        "revenue": float(row["revenue"])
    }

def build_runbook():
    m26 = get_peak_metrics("data/clean/portfolio_service_billings.csv", "2026 Actual")
    m27 = get_peak_metrics("data/forecast/portfolio_service_billings_2027_projected.csv", "2027 Forecast")

    # Chicago Portage Park Peak Shift Labor Model (1 Store Manager + 5 Floor/Overnight Staff = 52 hrs)
    labor_cost = (8 * 32.00) + (32 * 20.50) + (12 * 22.00)  # $256 Mgr + $656 Day Staff + $264 Overnight = $1,176.00
    margin_26 = m26["revenue"] - labor_cost
    margin_27 = m27["revenue"] - labor_cost

    md = f"""# Peak-Day Manager & Shift Operations Runbook (Portage Park, Chicago)

* **Regulatory Baseline:** Illinois Animal Welfare Act (`8 Ill. Adm. Code § 25.120`) & Illinois Animal Control Act
* **Facility Footprint:** 3,500 Sq. Ft. (`Yard A` 1:8 Small/Senior Cap, `Zones B & C` 1:10 Adult Rotation, 50-Unit Boarding Zone)
* **Governance Views:** `vw_active_shift_handoff`, `vw_vaccine_compliance_audit`, `vw_medication_and_handling_alerts`, `CHK_PET_WEIGHT_LOSS_ALERT`

---

## 1. Empirical Peak-Day Telemetry (`2026` Actual vs. `2027` Forecast)

Extracted directly from `portfolio_service_billings.csv` and `portfolio_service_billings_2027_projected.csv`:

* **2026 #1 Peak Revenue Day (`{m26['date']}`):** **{m26['invoices']}** paid check-ins/bookings (**{m26['pets']}** unique pets, **{m26['boarding_units']}** billed boarding nights, **{m26['med_addons']}** medication protocols, **{m26['topper_addons']}** finicky-pet nutrition toppers) generating **${m26['revenue']:,.2f}** net collected revenue.
* **2027 #1 Projected Peak Day (`{m27['date']}`):** **{m27['invoices']}** paid check-ins/bookings (**{m27['pets']}** unique pets, **{m27['boarding_units']}** billed boarding nights, **{m27['med_addons']}** medication protocols, **{m27['topper_addons']}** nutrition toppers) generating **${m27['revenue']:,.2f}** projected revenue.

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
* **2026 Peak-Day Gross Labor Margin:** **${m26['revenue']:,.2f}** revenue − **$1,176.00** labor = **+${margin_26:,.2f}** contribution (**{100 * margin_26 / m26['revenue']:.1f}%** gross margin after direct floor labor).
* **2027 Projected Peak-Day Gross Labor Margin:** **${m27['revenue']:,.2f}** revenue − **$1,176.00** labor = **+${margin_27:,.2f}** contribution (**{100 * margin_27 / m27['revenue']:.1f}%** gross margin after direct floor labor).
"""
    with open("deliverables/peak_day_shift_operations_runbook.md", "w") as f:
        f.write(md)
    print(f"Generated runbook | 2026 Peak ({m26['date']}): ${m26['revenue']:,.2f} | 2027 Peak ({m27['date']}): ${m27['revenue']:,.2f}")

if __name__ == "__main__":
    build_runbook()
