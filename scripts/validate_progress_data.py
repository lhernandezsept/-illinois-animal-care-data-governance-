import csv
from decimal import Decimal
from pathlib import Path

DATA_DIR = Path("data/progress_samples")

def load_csv(filename):
    with open(DATA_DIR / filename, mode="r", encoding="utf-8") as f:
        return list(csv.DictReader(f))

templates = {row["stage_template_id"]: row for row in load_csv("service_stage_templates.csv")}
addons = {row["addon_sku"]: row for row in load_csv("service_addons_catalog.csv")}
logs = load_csv("booking_progress_logs.csv")
requests = load_csv("client_live_requests.csv")
billings = load_csv("service_billings.csv")

errors = []

# 1. Foreign Key Check: booking_progress_logs -> service_stage_templates
for log in logs:
    if log["stage_template_id"] not in templates:
        errors.append(f"FK Error in {log['progress_log_id']}: missing stage_template_id {log['stage_template_id']}")

# 2. Foreign Key & Cutoff Check: client_live_requests -> service_addons_catalog
for req in requests:
    sku = req["addon_sku"]
    if sku:
        if sku not in addons:
            errors.append(f"FK Error in {req['request_id']}: missing addon_sku {sku}")
        else:
            max_step = int(addons[sku]["max_allowed_step"])
            submitted_step = int(req["submitted_at_stage"])
            if submitted_step > max_step and req["request_status"] != "DECLINED_CUTOFF":
                errors.append(f"Rule Error in {req['request_id']}: stage {submitted_step} > max {max_step} must be DECLINED_CUTOFF")

# 3. Billing Reconciliation: base_service_fee + fulfilled addons == total_billed
fulfilled_addon_totals = {}
for req in requests:
    if req["request_status"] == "FULFILLED" and req["addon_sku"]:
        price = Decimal(addons[req["addon_sku"]]["unit_price"])
        fulfilled_addon_totals[req["booking_id"]] = fulfilled_addon_totals.get(req["booking_id"], Decimal("0.00")) + price

for bill in billings:
    bkg = bill["booking_id"]
    base = Decimal(bill["base_service_fee"])
    addon_fee = Decimal(bill["addon_fee"])
    tax = Decimal(bill["tax_amount"])
    total = Decimal(bill["total_billed"])
    expected_addon = fulfilled_addon_totals.get(bkg, Decimal("0.00"))

    if addon_fee != expected_addon:
        errors.append(f"Billing Mismatch in {bkg}: recorded addon_fee {addon_fee} != fulfilled requests {expected_addon}")
    if base + addon_fee + tax != total:
        errors.append(f"Math Error in {bkg}: {base} + {addon_fee} + {tax} != {total}")

if errors:
    print("VALIDATION FAILED:")
    for e in errors:
        print(" -", e)
    exit(1)
else:
    print(f"ALL CHECKS PASSED: {len(logs)} progress logs, {len(requests)} requests, and {len(billings)} 2026 billings verified.")
