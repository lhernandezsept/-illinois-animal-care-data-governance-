import random
import hashlib
from datetime import date, timedelta
import pandas as pd

random.seed(42)

def generate_annual_billings(
    clients_path="data/clean/porfolio_clients.csv",
    pets_path="data/clean/portfolio_pets.csv",
    output_path="data/clean/portfolio_service_billings.csv",
    year=2026
):
    df_clients = pd.read_csv(clients_path)
    df_pets = pd.read_csv(pets_path)

    # Filter to active clients/pets if archived_at exists
    if "archived_at" in df_clients.columns:
        df_clients = df_clients[df_clients["archived_at"].isna()]
    if "archived_at" in df_pets.columns:
        df_pets = df_pets[df_pets["archived_at"].isna()]

    valid_client_ids = set(df_clients["client_id"])
    df_pets = df_pets[df_pets["client_id"].isin(valid_client_ids)].copy()

    # Seasonal monthly booking multipliers (Summer & Thanksgiving/Dec Holiday peaks)
    month_weights = {
        1: 0.75, 2: 0.75, 3: 0.90, 4: 0.95,
        5: 1.05, 6: 1.25, 7: 1.35, 8: 1.20,
        9: 0.90, 10: 0.95, 11: 1.30, 12: 1.45
    }

    start_date = date(year, 1, 1)
    end_date = date(year, 12, 31)
    all_days = [start_date + timedelta(days=i) for i in range((end_date - start_date).days + 1)]

    records = []
    bill_seq = 50001

    for current_day in all_days:
        m_weight = month_weights[current_day.month]
        is_weekend = current_day.weekday() >= 4  # Fri-Sun surge
        daily_volume = int(round(random.uniform(3.0, 5.5) * m_weight * (1.25 if is_weekend else 1.0)))

        sampled_pets = df_pets.sample(n=min(daily_volume, len(df_pets)), replace=False, random_state=random.randint(1, 999999))

        for _, pet in sampled_pets.iterrows():
            wt = float(pet["weight_lbs"])
            species = pet.get("species", "Canine")
            has_meds = str(pet.get("handling_notes", "")).strip() not in ("", "None", "nan", "Standard handling")
            is_finicky = float(pet.get("weight_delta_pct", 0.0)) <= -3.0

            # Service selection weighted by season & species
            if species == "Feline":
                service_type = random.choices(["Overnight Boarding", "Grooming & Coat Care"], weights=[0.80, 0.20])[0]
            else:
                service_type = random.choices(
                    ["Group Daycare", "Overnight Boarding", "Grooming & Coat Care", "Daycare + Grooming Bundle"],
                    weights=[0.48, 0.30, 0.14, 0.08]
                )[0]

            # Duration & Tiered Pricing
            if service_type == "Overnight Boarding":
                is_holiday_window = (current_day.month == 11 and current_day.day >= 20) or (current_day.month == 12 and current_day.day >= 18)
                nights = random.choices([2, 3, 4, 5, 7, 10], weights=[0.25, 0.30, 0.20, 0.12, 0.08, 0.05])[0]
                if is_holiday_window:
                    nights = max(nights, random.randint(4, 9))

                if species == "Feline" or wt <= 15.0:
                    unit_rate = 55.00
                    enclosure_tier = "CRATE-SM-STK"
                elif wt <= 25.0:
                    unit_rate = 65.00
                    enclosure_tier = "RUN-SM-01"
                elif wt <= 60.0:
                    unit_rate = 75.00
                    enclosure_tier = "RUN-MD-01"
                elif wt <= 85.0:
                    unit_rate = 85.00
                    enclosure_tier = "RUN-LG-01"
                else:
                    unit_rate = 105.00
                    enclosure_tier = "SUITE-XL-01"

                qty = nights
                holiday_surcharge = round(15.00 * qty, 2) if is_holiday_window else 0.00
            elif service_type == "Group Daycare":
                qty = 1
                unit_rate = 42.00
                enclosure_tier = "YARD-A-SM" if wt <= 25.0 else ("YARD-B-MD" if wt <= 60.0 else "YARD-C-LG")
                holiday_surcharge = 0.00
            elif service_type == "Grooming & Coat Care":
                qty = 1
                unit_rate = 65.00 if wt <= 25.0 else (85.00 if wt <= 60.0 else 110.00)
                enclosure_tier = "GROOM-BAY"
                holiday_surcharge = 0.00
            else:  # Daycare + Grooming Bundle
                qty = 1
                unit_rate = 95.00 if wt <= 25.0 else (115.00 if wt <= 60.0 else 135.00)
                enclosure_tier = "GROOM-BAY"
                holiday_surcharge = 0.00

            # Care & Nutrition Add-ons
            med_addon = round(10.00 * qty, 2) if has_meds else 0.00
            topper_addon = round(6.00 * qty, 2) if (is_finicky and service_type == "Overnight Boarding") else 0.00

            subtotal = round((unit_rate * qty) + holiday_surcharge + med_addon + topper_addon, 2)
            # Illinois retail/grooming product tax approximation (0% on pure boarding/daycare service, 10.25% Chicago rate on grooming/toppers)
            taxable_amt = topper_addon + (unit_rate if "Grooming" in service_type else 0.0)
            tax_amount = round(taxable_amt * 0.1025, 2)
            total_billed = round(subtotal + tax_amount, 2)

            payment_status = random.choices(
                ["Paid", "Pending", "Refunded", "Voided"],
                weights=[0.91, 0.04, 0.03, 0.02]
            )[0]
            net_collected = total_billed if payment_status == "Paid" else 0.00

            invoice_id = f"INV-{year}-{bill_seq}"
            tx_hash = hashlib.sha256(invoice_id.encode()).hexdigest()[:10].upper()
            bill_seq += 1

            records.append({
                "invoice_id": invoice_id,
                "client_id": pet["client_id"],
                "pet_id": pet["pet_id"],
                "service_date": current_day.isoformat(),
                "billing_month": current_day.strftime("%Y-%m"),
                "service_type": service_type,
                "enclosure_tier": enclosure_tier,
                "service_units": qty,
                "base_unit_rate": unit_rate,
                "holiday_surcharge": holiday_surcharge,
                "med_care_addon": med_addon,
                "nutrition_topper_addon": topper_addon,
                "subtotal_usd": subtotal,
                "il_tax_usd": tax_amount,
                "total_billed_usd": total_billed,
                "net_collected_usd": net_collected,
                "payment_status": payment_status,
                "payment_method": random.choices(["Card on File", "POS Tap", "ACH Transfer"], weights=[0.65, 0.25, 0.10])[0],
                "processor_ref_token": f"TXN-{tx_hash}"
            })

    df_billings = pd.DataFrame(records)
    df_billings.to_csv(output_path, index=False)

    print(f"Generated {len(df_billings)} annual billing records -> {output_path}")
    print(f"Gross Billed (2026): ${df_billings['total_billed_usd'].sum():,.2f}")
    print(f"Net Collected (2026): ${df_billings['net_collected_usd'].sum():,.2f}")
    print("\n--- Revenue Breakdown by Service Type ---")
    print(df_billings.groupby("service_type")[["invoice_id", "net_collected_usd"]].agg(
        invoices=("invoice_id", "count"),
        net_revenue=("net_collected_usd", "sum")
    ).to_string())

if __name__ == "__main__":
    generate_annual_billings()
