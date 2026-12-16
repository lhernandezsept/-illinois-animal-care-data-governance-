import pandas as pd

def generate_silo_summaries(file_path="data/daily_ops_log.csv"):
    df = pd.read_csv(file_path)

    total_units = df["units_produced"].sum()
    first_pass_units = df["first_pass_units"].sum()
    fpy = (first_pass_units / total_units * 100) if total_units > 0 else 0
    rework_hrs = round(df["rework_mins"].sum() / 60, 1)
    total_copq = df["copq_usd"].sum()

    holds = df[df["status"].isin(["YELLOW", "RED"])]
    hold_lines = (
        "\n".join([
            f"- [{row['status']}] {row['facility_zone']} ({row['booking_id']} / {row['pet_id']}): "
            f"{row['blocker']} (Owner: {row['owner']} | ETA: {row['eta']})"
            for _, row in holds.iterrows()
        ])
        or "- All zones GREEN. No active holds."
    )

    support_email = f"""=== SUPPORT SILOS PULSE (QA / GROOMING / DISPATCH) ===
Active Holds ({len(holds)}):
{hold_lines}
"""

    storefront_holds = holds[holds["customer_impact"] == "Yes"]
    storefront_lines = (
        "\n".join([
            f"- {row['facility_zone']} ({row['pet_id']} | {row['invoice_id']}) ETA {row['eta']}: {row['blocker']}"
            for _, row in storefront_holds.iterrows()
        ])
        or "- All customer turnaround times on schedule (GREEN)."
    )

    storefront_brief = f"""=== STOREFRONT & CLIENT OPS BRIEF ===
Client-Facing Updates:
{storefront_lines}
"""

    escalation_flag = (
        "ESCALATION REQUIRED: High COPQ leak detected."
        if total_copq > 250
        else "Operations within manageable variance."
    )
    exec_rollup = f"""=== SENIOR LEADERSHIP EXECUTIVE ROLLUP ===
Throughput: {total_units} tasks | FPY: {fpy:.1f}% | Rework Labor: {rework_hrs} hrs | COPQ: ${total_copq:,.2f}
Governance Status: {escalation_flag}
Active Red/Yellow Items: {len(holds)}
"""

    return support_email, storefront_brief, exec_rollup

if __name__ == "__main__":
    support, storefront, executive = generate_silo_summaries()
    print(support)
    print(storefront)
    print(executive)
