import random
import hashlib
from datetime import date, timedelta
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

random.seed(2027)

def run_year2_forecast():
    df_2026 = pd.read_csv("data/clean/portfolio_service_billings.csv")
    paid_2026 = df_2026[df_2026["payment_status"] == "Paid"].copy()
    hh_2026 = paid_2026.groupby("client_id").agg(
        distinct_pets=("pet_id", "nunique"),
        total_usd=("net_collected_usd", "sum")
    )

    gold_clients = set(hh_2026[(hh_2026["distinct_pets"] == 2) & (hh_2026["total_usd"] < 2500)].index)
    plat_clients = set(hh_2026[(hh_2026["distinct_pets"] >= 3) | ((hh_2026["distinct_pets"] > 1) & (hh_2026["total_usd"] >= 2500))].index)
    multi_clients = gold_clients | plat_clients

    records_2027 = []
    seq = 70001

    for _, row in df_2026.iterrows():
        cid = row["client_id"]
        keep_prob = 0.98 if cid in multi_clients else 0.94
        if random.random() > keep_prob:
            continue

        new_row = row.to_dict()
        new_date = date.fromisoformat(str(row["service_date"])).replace(year=2027)
        new_row["service_date"] = new_date.isoformat()
        new_row["billing_month"] = new_date.strftime("%Y-%m")
        new_row["scenario_tag"] = "YEAR_2_FORECAST"
        new_row["base_unit_rate"] = round(float(row["base_unit_rate"]) * 1.03, 2)

        discount_usd = 0.00
        loyalty_tier = "Standard (Control)"
        if cid in plat_clients:
            loyalty_tier = "Platinum Family (15% Off)"
            if row["service_type"] == "Overnight Boarding":
                discount_usd = round(new_row["base_unit_rate"] * int(row["service_units"]) * 0.15, 2)
        elif cid in gold_clients:
            loyalty_tier = "Gold Multi-Pet (10% Off)"
            if row["service_type"] == "Overnight Boarding":
                discount_usd = round(new_row["base_unit_rate"] * int(row["service_units"]) * 0.10, 2)

        new_row["loyalty_tier"] = loyalty_tier
        new_row["loyalty_discount_usd"] = discount_usd
        gross_pre_tax = (new_row["base_unit_rate"] * int(new_row["service_units"])) - discount_usd + float(new_row["holiday_surcharge"]) + float(new_row["med_care_addon"]) + float(new_row["nutrition_topper_addon"])
        new_row["subtotal_usd"] = round(max(0.0, gross_pre_tax), 2)
        taxable = float(new_row["nutrition_topper_addon"]) + (new_row["base_unit_rate"] if "Grooming" in str(new_row["service_type"]) else 0.0)
        new_row["il_tax_usd"] = round(taxable * 0.1025, 2)
        new_row["total_billed_usd"] = round(new_row["subtotal_usd"] + new_row["il_tax_usd"], 2)
        new_row["net_collected_usd"] = new_row["total_billed_usd"] if new_row["payment_status"] == "Paid" else 0.00

        inv_id = f"INV-2027-{seq}"
        new_row["invoice_id"] = inv_id
        new_row["processor_ref_token"] = f"TXN-{hashlib.sha256(inv_id.encode()).hexdigest()[:10].upper()}"
        seq += 1
        records_2027.append(new_row)

    multi_pool = df_2026[df_2026["client_id"].isin(multi_clients)]
    single_pool = df_2026[~df_2026["client_id"].isin(multi_clients)]
    extra_multi = multi_pool.sample(n=int(len(multi_pool) * 0.14), replace=True, random_state=2027)
    extra_single = single_pool.sample(n=int(len(single_pool) * 0.05), replace=True, random_state=2028)

    for _, row in pd.concat([extra_multi, extra_single]).iterrows():
        cid = row["client_id"]
        new_row = row.to_dict()
        rand_day = date(2027, 1, 1) + timedelta(days=random.randint(0, 364))
        new_row["service_date"] = rand_day.isoformat()
        new_row["billing_month"] = rand_day.strftime("%Y-%m")
        new_row["scenario_tag"] = "YEAR_2_FORECAST"
        new_row["payment_status"] = "Paid"
        new_row["base_unit_rate"] = round(float(row["base_unit_rate"]) * 1.03, 2)

        discount_usd = 0.00
        loyalty_tier = "Standard (Control)"
        if cid in plat_clients:
            loyalty_tier = "Platinum Family (15% Off)"
            if row["service_type"] == "Overnight Boarding":
                discount_usd = round(new_row["base_unit_rate"] * int(row["service_units"]) * 0.15, 2)
        elif cid in gold_clients:
            loyalty_tier = "Gold Multi-Pet (10% Off)"
            if row["service_type"] == "Overnight Boarding":
                discount_usd = round(new_row["base_unit_rate"] * int(row["service_units"]) * 0.10, 2)

        new_row["loyalty_tier"] = loyalty_tier
        new_row["loyalty_discount_usd"] = discount_usd
        gross_pre_tax = (new_row["base_unit_rate"] * int(new_row["service_units"])) - discount_usd + float(new_row["holiday_surcharge"]) + float(new_row["med_care_addon"]) + float(new_row["nutrition_topper_addon"])
        new_row["subtotal_usd"] = round(max(0.0, gross_pre_tax), 2)
        taxable = float(new_row["nutrition_topper_addon"]) + (new_row["base_unit_rate"] if "Grooming" in str(new_row["service_type"]) else 0.0)
        new_row["il_tax_usd"] = round(taxable * 0.1025, 2)
        new_row["total_billed_usd"] = round(new_row["subtotal_usd"] + new_row["il_tax_usd"], 2)
        new_row["net_collected_usd"] = new_row["total_billed_usd"]

        inv_id = f"INV-2027-{seq}"
        new_row["invoice_id"] = inv_id
        new_row["processor_ref_token"] = f"TXN-{hashlib.sha256(inv_id.encode()).hexdigest()[:10].upper()}"
        seq += 1
        records_2027.append(new_row)

    df_2027 = pd.DataFrame(records_2027).sort_values("service_date").reset_index(drop=True)
    df_2027.to_csv("data/forecast/portfolio_service_billings_2027_projected.csv", index=False)

    paid_2027 = df_2027[df_2027["payment_status"] == "Paid"].copy()
    hh_y1 = paid_2026.groupby("client_id")["net_collected_usd"].sum()
    hh_y2 = paid_2027.groupby("client_id")["net_collected_usd"].sum()

    yoy = pd.DataFrame({"y1_usd": hh_y1, "y2_usd": hh_y2}).fillna(0)
    yoy["delta_usd"] = yoy["y2_usd"] - yoy["y1_usd"]
    yoy["is_multi"] = yoy.index.isin(multi_clients)

    multi_yoy = yoy[yoy["is_multi"]]
    single_yoy = yoy[~yoy["is_multi"]]

    w_stat, p_wilcoxon = stats.wilcoxon(multi_yoy["y2_usd"], multi_yoy["y1_usd"], alternative="greater")
    did_t, p_did = stats.ttest_ind(multi_yoy["delta_usd"], single_yoy["delta_usd"], equal_var=False)
    did_lift_per_hh = multi_yoy["delta_usd"].mean() - single_yoy["delta_usd"].mean()

    boarding_2027 = paid_2027[paid_2027["service_type"] == "Overnight Boarding"].copy()
    daily_occupancy = {}
    for _, b in boarding_2027.iterrows():
        checkin = date.fromisoformat(str(b["service_date"]))
        for n in range(int(b["service_units"])):
            stay_day = checkin + timedelta(days=n)
            if stay_day.year == 2027:
                daily_occupancy[stay_day] = daily_occupancy.get(stay_day, 0) + 1

    occ_series = pd.Series(daily_occupancy).reindex(
        [date(2027, 1, 1) + timedelta(days=i) for i in range(365)], fill_value=0
    )
    peak_occ = int(occ_series.max())
    days_over_45 = int((occ_series >= 45).sum())
    days_over_50 = int((occ_series > 50).sum())

    rev_2026 = paid_2026["net_collected_usd"].sum()
    rev_2027 = paid_2027["net_collected_usd"].sum()
    yoy_growth_pct = 100 * (rev_2027 - rev_2026) / rev_2026

    print("=================================================================")
    print("YEAR 1 (2026) VS. YEAR 2 (2027 PROJECTED) GROWTH & STATISTICAL TEST")
    print("=================================================================")
    print(f"2026 Net Collected Revenue:      ${rev_2026:,.2f} ({len(paid_2026):,} paid invoices)")
    print(f"2027 Projected Net Revenue:      ${rev_2027:,.2f} ({len(paid_2027):,} projected invoices)")
    print(f"Total YoY Revenue Growth:        +${rev_2027 - rev_2026:,.2f} (+{yoy_growth_pct:.1f}%)")
    print(f"2027 Loyalty Discounts Granted:  ${paid_2027['loyalty_discount_usd'].sum():,.2f}")
    print(f"Multi-Pet Mean YoY Gain:         +${multi_yoy['delta_usd'].mean():,.2f}/household (Wilcoxon p = {p_wilcoxon:.4e})")
    print(f"Single-Pet Control YoY Gain:     +${single_yoy['delta_usd'].mean():,.2f}/household")
    print(f"Net DiD Loyalty Effect:          +${did_lift_per_hh:,.2f}/household (t = {did_t:.3f}, p = {p_did:.4e})")
    print(f"Peak Concurrent Boarded Pets:    {peak_occ} / 50 max capacity | Days >= 45: {days_over_45} | Overflow (>50): {days_over_50}")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    m_2026 = paid_2026.groupby(paid_2026["billing_month"].str.slice(5, 7))["net_collected_usd"].sum()
    m_2027 = paid_2027.groupby(paid_2027["billing_month"].str.slice(5, 7))["net_collected_usd"].sum()
    months = m_2026.index.tolist()
    x = range(len(months))
    w = 0.38

    ax1.bar([i - w/2 for i in x], m_2026.values, width=w, color="#64748B", label="2026 Actual Baseline")
    ax1.bar([i + w/2 for i in x], m_2027.values, width=w, color="#0D9488", label=f"2027 Forecast (+{yoy_growth_pct:.1f}% YoY)")
    ax1.set_title("YoY Monthly Net Revenue: 2026 Baseline vs. 2027 Forecast", fontsize=10.5, fontweight="bold")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(months)
    ax1.set_ylabel("Net Collected Revenue ($ USD)")
    ax1.yaxis.set_major_formatter("${x:,.0f}")
    ax1.legend(frameon=False)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.plot(range(365), occ_series.values, color="#0284C7", linewidth=1.1, label="Projected Daily Boarded Pets")
    ax2.axhline(50, color="#DC2626", linestyle="--", linewidth=1.5, label="50-Pet Holiday Physical Cap (900 sq. ft.)")
    ax2.fill_between(range(365), occ_series.values, 50, where=(occ_series.values > 50), color="#FCA5A5", alpha=0.6, label="Overflow Waitlist Demand")
    ax2.set_title(f"2027 Boarding Capacity Stress Test (Peak = {peak_occ} Pets)", fontsize=10.5, fontweight="bold")
    ax2.set_ylabel("Concurrent Boarded Pets")
    ax2.set_xlabel("Day of Year (Jan 1 – Dec 31, 2027)")
    ax2.legend(frameon=False, fontsize=8.0, loc="upper left")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig("diagrams/16_yoy_2026_vs_2027_growth_forecast.png", dpi=200)
    plt.close()
    print("Saved data/forecast/portfolio_service_billings_2027_projected.csv and diagrams/16_yoy_2026_vs_2027_growth_forecast.png")

if __name__ == "__main__":
    run_year2_forecast()
