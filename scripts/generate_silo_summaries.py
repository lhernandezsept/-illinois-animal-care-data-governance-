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
    client_alerts = [r for r in holds if str(r.get("client_impact", "")).strip().lower() in ("yes", "true", "1")]

    print("=" * 72)
    print("CHISPA360 — DAILY OPERATIONS PULSE (3-TIER SILO ALIGNMENT)")
    print("=" * 72)

    print("\n[1] PRODUCTION FLOOR WHITEBOARD")
    for r in rows:
        print(f"  • [{r['status']:6s}] {r['facility_zone']} ({r['booking_id']}): {r['blocker_note']} | Owner: {r['assigned_owner']}")

    print("\n[2] SUPPORT & STOREFRONT PULSE (QA / CLIENT BRIEF)")
    if not holds:
        print("  • All silos GREEN. Zero active holds or client turnaround delays.")
    else:
        print("  -- Support Silos Holds (QA / Grooming / Dispatch) --")
        for r in holds:
            print(f"  • [{r['status']:6s}] {r['facility_zone']} | {r['blocker_note']} -> Owner: {r['assigned_owner']} (ETA: {r['clearance_eta']})")
        print("  -- Storefront & Client-Facing Brief --")
        for r in client_alerts:
            print(f"  • Booking {r['booking_id']} ({r['pet_id']}): {r['blocker_note']} | Expected Clearance: {r['clearance_eta']}")

    print("\n[3] SENIOR LEADERSHIP EXECUTIVE ROLLUP (SOR)")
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
