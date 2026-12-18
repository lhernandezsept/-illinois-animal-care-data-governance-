import csv
from pathlib import Path

LOG_PATH = Path("data/daily_ops_log.csv")

def load_ops_log(path: Path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def generate_pulse_report(rows):
    total_units = sum(int(r.get("units_inspected", 0)) for r in rows)
    first_pass = sum(int(r.get("first_pass_units", 0)) for r in rows)
    fpy_pct = (first_pass / total_units * 100) if total_units else 100.0
    rework_mins = sum(int(r.get("rework_labor_mins", 0)) for r in rows)
    copq_total = sum(float(r.get("copq_usd", 0.0)) for r in rows)

    holds = [r for r in rows if r.get("status") in ("YELLOW", "RED")]

    print("=" * 72)
    print("CHISPA360 — DAILY OPERATIONS PULSE (2-TIER UNIFIED GOVERNANCE)")
    print("=" * 72)

    print("\n[1] SERVICE CHECKOUT & SUPPORT PULSE (FLOOR / QA / CLIENT BRIEF)")
    for r in rows:
        print(f"  • [{r['status']:6s}] {r['facility_zone']} ({r['booking_id']}): {r.get('blocker_reason', r.get('blocker_note', 'On track'))} | Owner: {r.get('owner_role', r.get('assigned_staff_id', 'Shift Lead'))}")
    if holds:
        print("\n  -- Active YELLOW / RED Escalation Queue --")
        for r in holds:
            print(f"  • [{r['status']:6s}] {r['facility_zone']} | {r.get('blocker_reason', r.get('blocker_note', 'On track'))} -> Owner: {r.get('owner_role', r.get('assigned_staff_id', 'Shift Lead'))} (ETA: {r['clearance_eta']})")

    print("\n[2] SENIOR LEADERSHIP EXECUTIVE ROLLUP (SOR)")
    print(f"  • First-Pass Yield (FPY): {fpy_pct:.1f}% ({first_pass}/{total_units} tasks)")
    print(f"  • Rework Labor Drain:     {rework_mins} mins ({rework_mins / 60:.2f} hrs)")
    print(f"  • Total COPQ Leakage:     ${copq_total:.2f}")
    if copq_total > 0:
        print("  • SOR Escalation Trigger: ACTIVE — Review recurring equipment/transit holds for CAPA approval.")
    print("=" * 72)

if __name__ == "__main__":
    if LOG_PATH.exists():
        generate_pulse_report(load_ops_log(LOG_PATH))
    else:
        print(f"Log file not found at {LOG_PATH}")
