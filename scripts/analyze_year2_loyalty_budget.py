import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

def run_hybrid_loyalty_model():
    df = pd.read_csv("data/clean/portfolio_service_billings.csv")
    paid = df[df["payment_status"] == "Paid"].copy()

    hh = paid.groupby("client_id").agg(
        distinct_pets=("pet_id", "nunique"),
        invoices=("invoice_id", "count"),
        boarding_stays=("service_type", lambda s: (s == "Overnight Boarding").sum()),
        boarding_nights=("service_units", lambda s: s[paid.loc[s.index, "service_type"] == "Overnight Boarding"].sum()),
        boarding_usd=("net_collected_usd", lambda s: s[paid.loc[s.index, "service_type"] == "Overnight Boarding"].sum()),
        total_usd=("net_collected_usd", "sum")
    ).reset_index()

    multi = hh[hh["distinct_pets"] > 1].copy()
    single = hh[hh["distinct_pets"] == 1].copy()
    commercial = multi[multi["distinct_pets"] >= 4].copy()
    res_multi = multi[multi["distinct_pets"] <= 3].copy()

    t_stat, p_val_t = stats.ttest_ind(multi["total_usd"], single["total_usd"], equal_var=False)
    u_stat, p_val_u = stats.mannwhitneyu(multi["total_usd"], single["total_usd"], alternative="greater")
    rho, p_val_rho = stats.spearmanr(hh["distinct_pets"], hh["invoices"])

    gold = res_multi[(res_multi["total_usd"] < 4500) & (res_multi["distinct_pets"] == 2)]
    plat = res_multi[(res_multi["total_usd"] >= 4500) | (res_multi["distinct_pets"] == 3)]

    # Hybrid Perk Costs:
    # Gold: 5% boarding discount + 1 Enrichment Walk ($7.50 marginal labor) per boarding stay
    gold_cash = gold["boarding_usd"].sum() * 0.05
    gold_walk_cost = gold["boarding_stays"].sum() * 7.50
    gold_total = gold_cash + gold_walk_cost

    # Platinum: 10% boarding discount + 1 Go-Home Fresh Wash ($11.50 marginal supplies/labor) per boarding stay
    plat_cash = plat["boarding_usd"].sum() * 0.10
    plat_wash_cost = plat["boarding_stays"].sum() * 11.50
    plat_total = plat_cash + plat_wash_cost

    gross_hybrid_cost = gold_total + plat_total
    labor_offset = (res_multi["boarding_nights"].sum() * 0.40) * 8.00
    net_program_cost = max(0.0, gross_hybrid_cost - labor_offset)

    base_res_rev = res_multi["total_usd"].sum()
    scenarios = []
    for lift in [0.05, 0.10, 0.15]:
        inc_rev = base_res_rev * lift
        net_gain = inc_rev - net_program_cost
        roi_pct = (net_gain / net_program_cost * 100) if net_program_cost > 0 else 0
        scenarios.append((int(lift * 100), inc_rev, net_gain, roi_pct))

    print(f"Residential Multi-Pet (2-3 Pets): {len(res_multi)} HH | Commercial Guardrail (4+ Pets Excluded): {len(commercial)} HH")
    print(f"Gold Tier (5% + Enrichment Walk):   {len(gold)} HH | Cash=${gold_cash:,.2f} + Walks=${gold_walk_cost:,.2f} = ${gold_total:,.2f}")
    print(f"Platinum Tier (10% + Fresh Wash):   {len(plat)} HH | Cash=${plat_cash:,.2f} + Washes=${plat_wash_cost:,.2f} = ${plat_total:,.2f}")
    print(f"Gross Hybrid Cost: ${gross_hybrid_cost:,.2f} | PVC Labor Offset: -${labor_offset:,.2f} | Net Cost: ${net_program_cost:,.2f}")
    for lp, ir, ng, rp in scenarios:
        print(f"  +{lp:2d}% Lift -> +${ir:,.2f} Rev | Net Gain: +${ng:,.2f} (ROI: {rp:.0f}%)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8))
    tiers = ["Gold Tier\n(5% + Walk)", "Platinum Tier\n(10% + Wash)", "Net Cost\n(After PVC Offset)"]
    vals = [gold_total, plat_total, net_program_cost]
    bars = ax1.bar(tiers, vals, color=["#0284C7", "#4F46E5", "#0D9488"], width=0.52)
    ax1.set_title("Year 2 Hybrid Loyalty Cost Structure (Residential 2–3 Pets)", fontsize=10.5, fontweight="bold")
    ax1.set_ylabel("Annual Program Cost ($ USD)"); ax1.yaxis.set_major_formatter("${x:,.0f}")
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)
    for b in bars:
        ax1.text(b.get_x() + b.get_width()/2, b.get_height() + 250, f"${b.get_height():,.0f}", ha="center", fontsize=8.5, fontweight="bold")

    x2, w = range(3), 0.34
    b3 = ax2.bar([i - w/2 for i in x2], [s[1] for s in scenarios], width=w, color="#4F46E5", label="Incremental Revenue")
    b4 = ax2.bar([i + w/2 for i in x2], [s[2] for s in scenarios], width=w, color="#16A34A", label="Net Financial Gain")
    ax2.axhline(net_program_cost, color="#DC2626", linestyle="--", linewidth=1.3, label=f"Net Hybrid Cost (${net_program_cost:,.0f})")
    ax2.set_title("Hybrid Cash + Wash/Walk ROI Sensitivity", fontsize=10.5, fontweight="bold")
    ax2.set_xticks(list(x2)); ax2.set_xticklabels([f"+{s[0]}% Lift" for s in scenarios]); ax2.yaxis.set_major_formatter("${x:,.0f}")
    ax2.legend(frameon=False, fontsize=8.0); ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)
    for b in list(b3) + list(b4):
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 450, f"${b.get_height():,.0f}", ha="center", fontsize=8.0, fontweight="bold")

    plt.tight_layout()
    plt.savefig("diagrams/15_year2_loyalty_roi_model.png", dpi=200)
    plt.close()

    md = f"""# Year 2 Residential Family Loyalty & Growth Proposal

* **Analytical Scope:** 2026 Paid Billing Ledger (`portfolio_service_billings.csv`, $n = {len(paid):,}$ paid invoices across {len(hh)} households)
* **Governance Guardrail:** Residential loyalty capped at **2–3 pets per household**; `{len(commercial)}` accounts with `4+` pets route to separate Commercial/Rescue B2B agreements (`vw_multi_pet_households`).

---

## 1. Hybrid Cash + Service-Perk Loyalty Structure

Replacing steep cash-only rebates with high-value service perks (**Go-Home Fresh Wash** in `GROOM-BAY` at `$11.50` marginal cost; **1-on-1 Enrichment Walk** at `$7.50` marginal labor) preserves boarding rates while boosting retention:

* **Gold Residential Family Tier (`{len(gold)}` households — 2 Pets, `$1,500–$4,499` Spend):** **5% off 2nd-pet shared-run boarding** (`${gold_cash:,.2f}`) + **1 complimentary 1-on-1 Enrichment Walk** per stay (`${gold_walk_cost:,.2f}`).
* **Platinum Multi-Pet Family Tier (`{len(plat)}` households — 3 Pets OR `>= $4,500` Spend):** **10% off 2nd+ pet concurrent boarding** (`${plat_cash:,.2f}`) + **Complimentary Go-Home Fresh Wash** (`${plat_wash_cost:,.2f}`).
* **Holiday Blackout & Jan–Mar Off-Peak Voucher Rule:** Complimentary washes during Thanksgiving (`Nov 25–29`) and Christmas (`Dec 22–31`) issue as **Jan–Mar Off-Peak Digital Vouchers** to prevent `GROOM-BAY` bottlenecks and stimulate winter shoulder demand.
* **Net Program Cost:** Gross hybrid cost of **${gross_hybrid_cost:,.2f}** minus **${labor_offset:,.2f}** in shared-run PVC divider sanitation savings equals **${net_program_cost:,.2f}** net annual investment.

---

## 2. Retention Lift ROI Sensitivity Model

![Year 2 Loyalty ROI Model](../diagrams/15_year2_loyalty_roi_model.png)

| Repeat Visit Lift Scenario | Incremental Revenue | Net Hybrid Program Cost | Net Financial Gain | Program ROI |
| :--- | :---: | :---: | :---: | :---: |
| **Conservative (+5% Lift)** | +${scenarios[0][1]:,.2f} | ${net_program_cost:,.2f} | **+${scenarios[0][2]:,.2f}** | **{scenarios[0][3]:.0f}%** |
| **Base Case (+10% Lift)** | +${scenarios[1][1]:,.2f} | ${net_program_cost:,.2f} | **+${scenarios[1][2]:,.2f}** | **{scenarios[1][3]:.0f}%** |
| **Upside (+15% Lift)** | +${scenarios[2][1]:,.2f} | ${net_program_cost:,.2f} | **+${scenarios[2][2]:,.2f}** | **{scenarios[2][3]:.0f}%** |
"""
    with open("deliverables/year_2_loyalty_and_growth_proposal.md", "w") as f:
        f.write(md)

if __name__ == "__main__":
    run_hybrid_loyalty_model()
