import pandas as pd
import matplotlib.pyplot as plt

def run_billing_analytics():
    billings = pd.read_csv("data/clean/portfolio_service_billings.csv")
    pets = pd.read_csv("data/clean/portfolio_pets.csv")

    df = billings.merge(pets[["pet_id", "species", "weight_lbs", "date_of_birth", "weight_delta_pct"]], on="pet_id", how="left")
    paid = df[df["payment_status"] == "Paid"].copy()

    # --- CHART 13: Monthly Net Revenue & Service Mix Seasonality (2026) ---
    monthly = paid.pivot_table(
        index="billing_month",
        columns="service_type",
        values="net_collected_usd",
        aggfunc="sum",
        fill_value=0
    )
    service_order = ["Overnight Boarding", "Group Daycare", "Grooming & Coat Care", "Daycare + Grooming Bundle"]
    monthly = monthly[[c for c in service_order if c in monthly.columns]]

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    colors = ["#0F766E", "#0284C7", "#4F46E5", "#D97706"]
    monthly.plot(kind="bar", stacked=True, ax=ax, color=colors, width=0.68)

    ax.set_title("2026 Annual Net Collected Revenue by Month & Service Line (Chicago Operations)", fontsize=12, fontweight="bold", pad=14)
    ax.set_ylabel("Net Collected Revenue ($ USD)")
    ax.set_xlabel("")
    ax.set_xticklabels([m.split("-")[1] for m in monthly.index], rotation=0)
    ax.yaxis.set_major_formatter("${x:,.0f}")
    ax.legend(title="Service Line", frameon=False, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    totals = monthly.sum(axis=1)
    for idx, total in enumerate(totals):
        ax.text(idx, total + 450, f"${total/1000:.1f}k", ha="center", fontsize=8.2, fontweight="bold", color="#0F172A")

    plt.tight_layout()
    plt.savefig("diagrams/13_monthly_revenue_seasonality.png", dpi=200)
    plt.close()

    # --- CHART 14: Revenue Contribution by Pet Weight Tier & Care Add-Ons ---
    paid["weight_tier"] = pd.cut(
        paid["weight_lbs"],
        bins=[0, 25, 60, 250],
        labels=["Small (<= 25 lbs)", "Medium (26–60 lbs)", "Large (> 60 lbs)"]
    )
    tier_rev = paid.groupby("weight_tier", observed=False).agg(
        base_rev=("base_unit_rate", lambda s: (s * paid.loc[s.index, "service_units"]).sum()),
        holiday_rev=("holiday_surcharge", "sum"),
        care_topper_rev=("med_care_addon", lambda s: s.sum() + paid.loc[s.index, "nutrition_topper_addon"].sum())
    )

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    tier_colors = ["#0D9488", "#F59E0B", "#6366F1"]
    tier_rev.plot(kind="bar", stacked=True, ax=ax, color=tier_colors, width=0.55)
    ax.set_title("2026 Net Revenue by Pet Weight Tier, Holiday Lift & Care Add-Ons", fontsize=11.5, fontweight="bold", pad=12)
    ax.set_ylabel("Net Revenue ($ USD)")
    ax.set_xlabel("")
    ax.set_xticklabels(tier_rev.index, rotation=0)
    ax.yaxis.set_major_formatter("${x:,.0f}")
    ax.legend(["Base Service Revenue", "Holiday Surge Surcharges", "Med & Nutrition Topper Add-Ons"], frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for idx, total in enumerate(tier_rev.sum(axis=1)):
        ax.text(idx, total + 1200, f"${total:,.0f}", ha="center", fontsize=9.0, fontweight="bold")

    plt.tight_layout()
    plt.savefig("diagrams/14_revenue_by_cohort_and_service.png", dpi=200)
    plt.close()

    print("=== 2026 Financial Summary ===")
    print(f"Total Paid Invoices: {len(paid):,} / {len(df):,} ({100*len(paid)/len(df):.1f}% collection rate)")
    print(f"Total Net Collected: ${paid['net_collected_usd'].sum():,.2f}")
    print(f"Peak Month (Dec 2026): ${totals.iloc[-1]:,.2f}")
    print(f"Med & Topper Add-On Revenue: ${(paid['med_care_addon'].sum() + paid['nutrition_topper_addon'].sum()):,.2f}")
    print("Saved charts:")
    print(" - diagrams/13_monthly_revenue_seasonality.png")
    print(" - diagrams/14_revenue_by_cohort_and_service.png")

if __name__ == "__main__":
    run_billing_analytics()
