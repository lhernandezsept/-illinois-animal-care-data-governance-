import random, hashlib
from datetime import date, timedelta
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

random.seed(2027)

def run_year2_forecast():
    df_2026 = pd.read_csv("data/clean/portfolio_service_billings.csv")
    paid_2026 = df_2026[df_2026["payment_status"] == "Paid"].copy()
    hh_2026 = paid_2026.groupby("client_id").agg(distinct_pets=("pet_id", "nunique"), total_usd=("net_collected_usd", "sum"))

    gold_clients = set(hh_2026[(hh_2026["distinct_pets"] == 2) & (hh_2026["total_usd"] < 2500)].index)
    plat_clients = set(hh_2026[(hh_2026["distinct_pets"] >= 3) | ((hh_2026["distinct_pets"] > 1) & (hh_2026["total_usd"] >= 2500))].index)
    multi_clients = gold_clients | plat_clients

    records_2027 = []
    seq = 70001

    def project_row(row, new_date, force_paid=False):
        nonlocal seq
        cid = row["client_id"]
        r = row.to_dict()
        r["service_date"] = new_date.isoformat()
        r["billing_month"] = new_date.strftime("%Y-%m")
        r["scenario_tag"] = "YEAR_2_FORECAST"
        if force_paid:
            r["payment_status"] = "Paid"
        r["base_unit_rate"] = round(float(row["base_unit_rate"]) * 1.03, 2)

        disc, tier = 0.00, "Standard (Control)"
        if cid in plat_clients:
            tier = "Platinum Family (15% Off)"
            if row["service_type"] == "Overnight Boarding":
                disc = round(r["base_unit_rate"] * int(row["service_units"]) * 0.15, 2)
        elif cid in gold_clients:
            tier = "Gold Multi-Pet (10% Off)"
            if row["service_type"] == "Overnight Boarding":
                disc = round(r["base_unit_rate"] * int(row["service_units"]) * 0.10, 2)

        r["loyalty_tier"] = tier
        r["loyalty_discount_usd"] = disc
        pre_tax = (r["base_unit_rate"] * int(row["service_units"])) - disc + float(row["holiday_surcharge"]) + float(row["med_care_addon"]) + float(row["nutrition_topper_addon"])
        r["subtotal_usd"] = round(max(0.0, pre_tax), 2)
        taxable = float(row["nutrition_topper_addon"]) + (r["base_unit_rate"] if "Grooming" in str(row["service_type"]) else 0.0)
        r["il_tax_usd"] = round(taxable * 0.1025, 2)
        r["total_billed_usd"] = round(r["subtotal_usd"] + r["il_tax_usd"], 2)
        r["net_collected_usd"] = r["total_billed_usd"] if r["payment_status"] == "Paid" else 0.00

        inv_id = f"INV-2027-{seq}"
        r["invoice_id"] = inv_id
        r["processor_ref_token"] = f"TXN-{hashlib.sha256(inv_id.encode()).hexdigest()[:10].upper()}"
        seq += 1
        return r

    for _, row in df_2026.iterrows():
        keep = 0.98 if row["client_id"] in multi_clients else 0.94
        if random.random() <= keep:
            records_2027.append(project_row(row, date.fromisoformat(str(row["service_date"])).replace(year=2027)))

    multi_pool = df_2026[df_2026["client_id"].isin(multi_clients)]
    single_pool = df_2026[~df_2026["client_id"].isin(multi_clients)]
    extra = pd.concat([multi_pool.sample(n=int(len(multi_pool)*0.14), replace=True, random_state=2027), single_pool.sample(n=int(len(single_pool)*0.05), replace=True, random_state=2028)])
    for _, row in extra.iterrows():
        records_2027.append(project_row(row, date(2027, 1, 1) + timedelta(days=random.randint(0, 364)), force_paid=True))

    df_2027 = pd.DataFrame(records_2027).sort_values("service_date").reset_index(drop=True)
    df_2027.to_csv("data/forecast/portfolio_service_billings_2027_projected.csv", index=False)

    paid_2027 = df_2027[df_2027["payment_status"] == "Paid"].copy()
    yoy = pd.DataFrame({"y1": paid_2026.groupby("client_id")["net_collected_usd"].sum(), "y2": paid_2027.groupby("client_id")["net_collected_usd"].sum()}).fillna(0)
    yoy["delta"] = yoy["y2"] - yoy["y1"]
    m_yoy, s_yoy = yoy[yoy.index.isin(multi_clients)], yoy[~yoy.index.isin(multi_clients)]

    _, p_wilc = stats.wilcoxon(m_yoy["y2"], m_yoy["y1"], alternative="greater")
    did_t, p_did = stats.ttest_ind(m_yoy["delta"], s_yoy["delta"], equal_var=False)
    did_lift = m_yoy["delta"].mean() - s_yoy["delta"].mean()

    daily_occ = {}
    for _, b in paid_2027[paid_2027["service_type"] == "Overnight Boarding"].iterrows():
        c_in = date.fromisoformat(str(b["service_date"]))
        for n in range(int(b["service_units"])):
            d = c_in + timedelta(days=n)
            if d.year == 2027: daily_occ[d] = daily_occ.get(d, 0) + 1

    occ = pd.Series(daily_occ).reindex([date(2027, 1, 1) + timedelta(days=i) for i in range(365)], fill_value=0)
    rev26, rev27 = paid_2026["net_collected_usd"].sum(), paid_2027["net_collected_usd"].sum()
    growth = 100 * (rev27 - rev26) / rev26

    print(f"2026 Net Rev: ${rev26:,.2f} | 2027 Forecast: ${rev27:,.2f} (+{growth:.1f}% YoY)")
    print(f"2027 Loyalty Discounts: ${paid_2027['loyalty_discount_usd'].sum():,.2f} | DiD Lift: +${did_lift:,.2f}/HH (t={did_t:.2f}, p={p_did:.2e}, Wilcoxon p={p_wilc:.2e})")
    print(f"2027 Peak Occupancy: {int(occ.max())}/50 | Days >=45: {int((occ>=45).sum())} | Overflow (>50): {int((occ>50).sum())}")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    m26 = paid_2026.groupby(paid_2026["billing_month"].str.slice(5, 7))["net_collected_usd"].sum()
    m27 = paid_2027.groupby(paid_2027["billing_month"].str.slice(5, 7))["net_collected_usd"].sum()
    x, w = range(12), 0.38
    ax1.bar([i - w/2 for i in x], m26.values, width=w, color="#64748B", label="2026 Baseline")
    ax1.bar([i + w/2 for i in x], m27.values, width=w, color="#0D9488", label=f"2027 Forecast (+{growth:.1f}%)")
    ax1.set_title("YoY Monthly Net Revenue: 2026 vs. 2027 Forecast", fontsize=10.5, fontweight="bold")
    ax1.set_xticks(list(x)); ax1.set_xticklabels(m26.index.tolist()); ax1.yaxis.set_major_formatter("${x:,.0f}")
    ax1.legend(frameon=False); ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)

    ax2.plot(range(365), occ.values, color="#0284C7", linewidth=1.1, label="Projected Daily Boarded Pets")
    ax2.axhline(50, color="#DC2626", linestyle="--", linewidth=1.5, label="50-Pet Holiday Cap (900 sq. ft.)")
    ax2.fill_between(range(365), occ.values, 50, where=(occ.values > 50), color="#FCA5A5", alpha=0.6, label="Overflow Waitlist Demand")
    ax2.set_title(f"2027 Boarding Capacity Stress Test (Peak = {int(occ.max())} Pets)", fontsize=10.5, fontweight="bold")
    ax2.set_ylabel("Concurrent Boarded Pets"); ax2.set_xlabel("Day of Year (2027)")
    ax2.legend(frameon=False, fontsize=8.0, loc="upper left"); ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig("diagrams/16_yoy_2026_vs_2027_growth_forecast.png", dpi=200)
    plt.close()

if __name__ == "__main__":
    run_year2_forecast()
