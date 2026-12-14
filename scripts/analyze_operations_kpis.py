import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# 1. Load clean relational baseline datasets
clients = pd.read_csv("data/clean/porfolio_clients.csv")
pets = pd.read_csv("data/clean/portfolio_pets.csv")
bookings = pd.read_csv("data/clean/porfolio_service_bookings.csv")

# Filter active (non-archived) records
active_pets = pets[pets["archived_at"].isna()].copy() if "archived_at" in pets.columns else pets.copy()
df = bookings.merge(active_pets, on="pet_id", how="inner", suffixes=("", "_pet"))

# Parse dates & engineer operational features
df["checkin_dt"] = pd.to_datetime(df["scheduled_checkin"])
df["day_of_week"] = df["checkin_dt"].dt.day_name()
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

df["is_attrition"] = df["booking_status"].isin(["Cancelled", "No-Show"]).astype(int)
df["has_med"] = df["med_administered_name"].notna() & (df["med_administered_name"].astype(str).str.strip() != "")
df["has_special_handling"] = (
    df["handling_notes"].notna() & 
    (df["handling_notes"].astype(str).str.strip() != "Standard intake - friendly with staff")
)
df["is_high_care"] = (df["has_med"] | df["has_special_handling"]).astype(int)

# 2. Statistical Hypothesis Testing (Chi-Square & Point-Biserial)
ct_zone_attrition = pd.crosstab(df["facility_zone"], df["is_attrition"])
chi2_zone, p_zone, _, _ = stats.chi2_contingency(ct_zone_attrition)

r_weight_care, p_weight_care = stats.pointbiserialr(df["is_high_care"], df["weight_lbs"])

print("=== STATISTICAL OPERATING MARKERS SUMMARY ===")
print(f"Total Validated Bookings: {len(df)} | Active: {(df['is_attrition']==0).sum()} | Attrition: {df['is_attrition'].sum()}")
print(f"Chi-Square (Facility Zone vs. Attrition): chi2 = {chi2_zone:.3f}, p = {p_zone:.4f}")
print(f"Point-Biserial (Pet Weight vs. High-Care Alert): r = {r_weight_care:.3f}, p = {p_weight_care:.4f}\n")

# Set clean portfolio visual styling
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CCCCCC"
plt.rcParams["axes.linewidth"] = 0.8

# --- CHART 1: Weekly Demand & High-Care Density (Internal Operations) ---
active_df = df[df["is_attrition"] == 0]
daily_summary = active_df.groupby("day_of_week").agg(
    total_active=("booking_id", "count"),
    high_care=("is_high_care", "sum")
).reindex(day_order).fillna(0)
daily_summary["standard_care"] = daily_summary["total_active"] - daily_summary["high_care"]

fig, ax = plt.subplots(figsize=(9, 4.8))
ax.bar(daily_summary.index, daily_summary["high_care"], label="High-Care / Med Alert Stays", color="#1E40AF")
ax.bar(daily_summary.index, daily_summary["standard_care"], bottom=daily_summary["high_care"], label="Standard Care Stays", color="#93C5FD")
ax.set_title("Weekly Operational Load: Active Stays & High-Care Staffing Density", fontsize=12, fontweight="bold", pad=12)
ax.set_ylabel("Active Bookings")
ax.legend(frameon=False)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("diagrams/09_weekly_operational_load.png", dpi=200)
plt.close()

# --- CHART 2: Attrition Breakdown by Reason (Revenue & Capacity Governance) ---
attrition_df = df[df["is_attrition"] == 1]
reason_counts = attrition_df["cancellation_reason"].value_counts()

fig, ax = plt.subplots(figsize=(9, 4.2))
bars = ax.barh(reason_counts.index[::-1], reason_counts.values[::-1], color="#D97706")
ax.set_title("Operational Attrition Analysis: Cancelled & No-Show Root Causes (n = 18)", fontsize=12, fontweight="bold", pad=12)
ax.set_xlabel("Number of Bookings")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for bar in bars:
    ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height()/2, f"{int(bar.get_width())}", va="center", fontsize=9)
plt.tight_layout()
plt.savefig("diagrams/10_attrition_root_causes.png", dpi=200)
plt.close()

# --- CHART 3: Partner & Sponsor Population Profile (Zero-PII External View) ---
active_pets["weight_tier"] = pd.cut(
    active_pets["weight_lbs"],
    bins=[0, 25, 60, 250],
    labels=["Small (<= 25 lbs)", "Medium (26–60 lbs)", "Large (> 60 lbs)"]
)
tier_counts = active_pets["weight_tier"].value_counts().reindex(["Small (<= 25 lbs)", "Medium (26–60 lbs)", "Large (> 60 lbs)"])

fig, ax = plt.subplots(figsize=(7.5, 4.5))
colors = ["#0D9488", "#0284C7", "#4F46E5"]
bars = ax.bar(tier_counts.index, tier_counts.values, color=colors, width=0.55)
ax.set_title("Partner & Sponsor Snapshot: Active Pet Population by Weight Tier (n = 190)", fontsize=11.5, fontweight="bold", pad=12)
ax.set_ylabel("Active Pet Profiles")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for bar in bars:
    pct = 100 * bar.get_height() / len(active_pets)
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5, f"{int(bar.get_height())} ({pct:.1f}%)", ha="center", fontsize=9.5, fontweight="bold")
plt.tight_layout()
plt.savefig("diagrams/11_partner_population_tiers.png", dpi=200)
plt.close()

print("Saved 3 portfolio charts to diagrams/:")
print(" - diagrams/09_weekly_operational_load.png")
print(" - diagrams/10_attrition_root_causes.png")
print(" - diagrams/11_partner_population_tiers.png")
