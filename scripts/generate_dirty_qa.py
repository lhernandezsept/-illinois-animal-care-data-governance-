from dataclasses import dataclass, field
from datetime import datetime, timedelta
import hashlib
import json
import random
from faker import Faker
import pandas as pd

@dataclass
class DirtyQAConfig:
    base_date: datetime = datetime(2026, 12, 1, 7, 0)
    schedule_window_days: int = 30
    status_cutoff_dt: datetime = datetime(2026, 12, 10, 14, 30)
    multi_pet_booking_rate: float = 0.70

    rate_emerg_missing: float = 0.10
    rate_emerg_duplicate: float = 0.05
    rate_optin_bad_email: float = 0.08
    rate_rabies_expired: float = 0.12
    rate_distemper_noncompliant: float = 0.10
    rate_messy_notes: float = 0.35
    rate_missing_arrival: float = 0.15
    rate_med_chronology_err: float = 0.12
    rate_med_missing_route: float = 0.10
    rate_unconsented_group: float = 0.14
    rate_weight_violation: float = 0.08
    rate_slot_collision: float = 0.06

    med_catalog: list = field(
        default_factory=lambda: [
            {"name": "Trazodone 50mg", "route": "PO", "schedule_label": "AM/PM Pre-Event", "offset_mins": 30},
            {"name": "Gabapentin 100mg", "route": "PO", "schedule_label": "BID (Every 12h)", "offset_mins": 45},
            {"name": "Apoquel 16mg", "route": "PO", "schedule_label": "SID (Morning)", "offset_mins": 20},
            {"name": "Insulin (Vetsulin) 4U", "route": "SQ", "schedule_label": "BID Post-Meal", "offset_mins": 60},
        ]
    )
    med_admin_rate: float = 0.35

cfg = DirtyQAConfig()
fake = Faker("en_US")
Faker.seed(9999)
random.seed(9999)

NUM_CLIENTS = 120
NUM_PETS = 190
TARGET_BOOKINGS = 320

CHI_AREA_CODES = ["312", "773", "872", "847"]
CHI_LOCALES = [
    ("Chicago", "60641"),
    ("Chicago", "60618"),
    ("Chicago", "60630"),
    ("Chicago", "60657"),
    ("Evanston", "60201"),
    ("Oak Park", "60302"),
    ("Park Ridge", "60068"),
]

def chi_phone():
    return f"{random.choice(CHI_AREA_CODES)}-{fake.numerify('###-####')}"

clients_data = []
for i in range(1, NUM_CLIENTS + 1):
    client_id = f"CLI-{1000 + i}"
    primary_phone = chi_phone()
    city, zip_code = random.choice(CHI_LOCALES)

    r_emerg = random.random()
    if r_emerg < cfg.rate_emerg_missing:
        emerg_name, emerg_phone = None, None
    elif r_emerg < (cfg.rate_emerg_missing + cfg.rate_emerg_duplicate):
        emerg_name, emerg_phone = fake.name(), primary_phone
    else:
        emerg_name, emerg_phone = fake.name(), chi_phone()

    opt_in = random.choice([True, False])
    if opt_in and random.random() < cfg.rate_optin_bad_email:
        email = random.choice([None, "invalid-email-no-domain", "missing_at.com"])
    else:
        email = fake.unique.email()

    clients_data.append({
        "client_id": client_id,
        "full_name": fake.name(),
        "email": email,
        "primary_phone": primary_phone,
        "city": city,
        "state": "IL",
        "zip_code": zip_code,
        "emergency_agent_name": emerg_name,
        "emergency_agent_phone": emerg_phone,
        "vet_clinic_name": f"{fake.last_name()} Animal Hospital",
        "vet_auth_limit_usd": random.choice([250, 500, 1000, None]),
        "newsletter_opt_in": opt_in,
        "created_at": (cfg.base_date - timedelta(days=random.randint(30, 730))).isoformat(),
    })

df_clients = pd.DataFrame(clients_data)

BREEDS = [
    ("Canine", "Golden Retriever", 68.0),
    ("Canine", "French Bulldog", 23.0),
    ("Canine", "German Shepherd", 82.0),
    ("Canine", "Chihuahua", 9.5),
    ("Canine", "Labrador Mix", 55.0),
    ("Feline", "Domestic Shorthair", 11.0),
    ("Feline", "Maine Coon", 18.0),
]

RAW_HANDLING_NOTES = [
    None,
    "",
    "Standard intake - friendly with staff",
    "blind left eye - approach from right",
    "BLIND L EYE; startles easily on left side",
    "deaf - use gentle floor tap / visual hand signals",
    "barrier reactive - cover kennel front during walk-bys",
    "mobility support - needs lift assistance",
    "escape artist - double-latch kennel gate",
]

pets_data = []
pets_by_client = {c["client_id"]: [] for c in clients_data}

for i in range(1, NUM_PETS + 1):
    pet_id = f"PET-{2000 + i}"
    owner = clients_data[(i - 1) // 2] if i <= 120 else random.choice(clients_data)
    species, breed, avg_weight = random.choice(BREEDS)
    weight_lbs = max(5.0, round(avg_weight + random.uniform(-4.0, 6.0), 1))
    token_hash = hashlib.sha256(pet_id.encode()).hexdigest()[:6].upper()
    pet_name = fake.first_name()

    if random.random() < cfg.rate_rabies_expired:
        rabies_exp = (cfg.base_date - timedelta(days=random.randint(1, 120))).date()
    else:
        rabies_exp = (cfg.base_date + timedelta(days=random.randint(45, 700))).date()

    if random.random() < cfg.rate_distemper_noncompliant:
        distemper_verified, vet_exemption = False, False
    else:
        distemper_verified = random.choices([True, False], weights=[0.94, 0.06])[0]
        vet_exemption = not distemper_verified

    note = random.choice(RAW_HANDLING_NOTES)
    if note and random.random() < cfg.rate_messy_notes:
        note = f"   {note.upper()}  !!  "

    pet_record = {
        "pet_id": pet_id,
        "client_id": owner["client_id"],
        "pet_name": pet_name,
        "public_display_token": f"PT-{token_hash} ({pet_name})",
        "species": species,
        "breed": breed,
        "weight_lbs": weight_lbs,
        "rabies_exp_date": rabies_exp.isoformat(),
        "distemper_verified": distemper_verified,
        "distemper_vet_exemption": vet_exemption,
        "group_housing_consent": random.choices([True, False], weights=[0.75, 0.25])[0],
        "photo_social_consent": random.choice([True, False]),
        "handling_notes": note,
    }
    pets_data.append(pet_record)
    pets_by_client[owner["client_id"]].append(pet_record)

df_pets = pd.DataFrame(pets_data)

STATIONS = [
    {"station_id": "RUN-LG-01", "zone": "Boarding - Large", "max_lbs": 120.0},
    {"station_id": "RUN-LG-02", "zone": "Boarding - Large", "max_lbs": 120.0},
    {"station_id": "RUN-SM-01", "zone": "Boarding - Small", "max_lbs": 25.0},
    {"station_id": "YARD-GRP-A", "zone": "Group Daycare", "max_lbs": 120.0},
    {"station_id": "GROOM-01", "zone": "Grooming Salon", "max_lbs": 120.0},
]

SERVICES = [
    ("Overnight Boarding", 24, "#1565C0", ["Boarding - Large", "Boarding - Small"]),
    ("Full-Day Group Play", 8, "#2E7D32", ["Group Daycare"]),
    ("Half-Day Daycare", 4, "#00838F", ["Group Daycare"]),
    ("Full Groom & Bath", 2, "#6A1B9A", ["Grooming Salon"]),
]

bookings_data = []
used_single_slots = []
booking_counter = 1
group_counter = 1

while len(bookings_data) < TARGET_BOOKINGS:
    client = random.choice(clients_data)
    family_pets = pets_by_client[client["client_id"]]
    if not family_pets:
        continue

    if len(family_pets) > 1 and random.random() < cfg.multi_pet_booking_rate:
        pets_to_book = family_pets
        booking_group_id = f"GRP-{40000 + group_counter}"
        group_counter += 1
    else:
        pets_to_book = [random.choice(family_pets)]
        booking_group_id = None

    day_offset = random.randint(0, cfg.schedule_window_days - 1)
    start_hour = random.choice([7, 8, 9, 10, 12, 13, 14])
    scheduled_checkin = cfg.base_date + timedelta(days=day_offset, hours=start_hour)

    all_consented = all(p["group_housing_consent"] for p in pets_to_book)
    if not all_consented and random.random() < cfg.rate_unconsented_group:
        service_name, base_hours, color_hex, allowed_zones = random.choice(
            [s for s in SERVICES if "Group" in s[0]]
        )
    else:
        eligible_services = [
            s for s in SERVICES if not ("Group" in s[0] and not all_consented)
        ]
        service_name, base_hours, color_hex, allowed_zones = random.choice(eligible_services)

    checkout_dt = (
        scheduled_checkin + timedelta(days=random.randint(1, 4))
        if service_name == "Overnight Boarding"
        else scheduled_checkin + timedelta(hours=base_hours)
    )

    is_past = scheduled_checkin < cfg.status_cutoff_dt
    if is_past:
        status = "Completed"
        if random.random() < cfg.rate_missing_arrival:
            family_arrival = None
        else:
            family_arrival = (scheduled_checkin + timedelta(minutes=random.randint(-12, 20))).isoformat()
    else:
        status = "Scheduled"
        family_arrival = None

    for pet in pets_to_book:
        if len(bookings_data) >= TARGET_BOOKINGS:
            break

        if (
            "Boarding" in service_name
            and pet["weight_lbs"] > 25.0
            and random.random() < cfg.rate_weight_violation
        ):
            station = next(s for s in STATIONS if s["station_id"] == "RUN-SM-01")
        else:
            eligible_stations = [
                st for st in STATIONS if st["zone"] in allowed_zones and pet["weight_lbs"] <= st["max_lbs"]
            ]
            station = random.choice(eligible_stations)

        if (
            station["station_id"] != "YARD-GRP-A"
            and used_single_slots
            and random.random() < cfg.rate_slot_collision
        ):
            block_slot_id = random.choice(used_single_slots)
            parts = block_slot_id.split("-")
            station_id_final = "-".join(parts[1:-1])
            scheduled_checkin = datetime.strptime(f"{parts[0]}{parts[-1]}", "%Y%m%d%H%M")
            checkout_dt = scheduled_checkin + timedelta(hours=base_hours)
        else:
            station_id_final = station["station_id"]
            block_slot_id = f"{scheduled_checkin.strftime('%Y%m%d')}-{station_id_final}-{scheduled_checkin.strftime('%H%M')}"
            if station_id_final != "YARD-GRP-A":
                used_single_slots.append(block_slot_id)

        if random.random() < cfg.med_admin_rate:
            med_spec = random.choice(cfg.med_catalog)
            ref_time = datetime.fromisoformat(family_arrival) if family_arrival else scheduled_checkin
            med_name = med_spec["name"]
            med_schedule = med_spec["schedule_label"]
            med_route = None if random.random() < cfg.rate_med_missing_route else med_spec["route"]

            if random.random() < cfg.rate_med_chronology_err:
                med_time = (ref_time - timedelta(minutes=random.randint(20, 90))).isoformat()
            else:
                med_time = (ref_time + timedelta(minutes=med_spec["offset_mins"])).isoformat()
        else:
            med_name, med_route, med_schedule, med_time = None, None, None, None

        bookings_data.append({
            "booking_id": f"SRV-{30000 + booking_counter}",
            "booking_group_id": booking_group_id,
            "is_multi_pet_booking": booking_group_id is not None,
            "block_slot_id": block_slot_id,
            "pet_id": pet["pet_id"],
            "client_id": client["client_id"],
            "station_id": station_id_final,
            "facility_zone": station["zone"],
            "service_type": service_name,
            "booking_status": status,
            "scheduled_checkin": scheduled_checkin.isoformat(),
            "actual_arrival": family_arrival,
            "scheduled_checkout": checkout_dt.isoformat(),
            "med_administered_name": med_name,
            "med_administered_route": med_route,
            "med_schedule_label": med_schedule,
            "med_administered_time": med_time,
            "ui_color_hex": color_hex,
        })
        booking_counter += 1

df_bookings = pd.DataFrame(bookings_data)

df_clients.to_csv("dirty_clients_n120_v2.csv", index=False)
df_pets.to_csv("dirty_pets_n190_v2.csv", index=False)
df_bookings.to_csv("dirty_service_bookings_n320_30d_v2.csv", index=False)

merged = df_bookings.merge(df_pets, on="pet_id")
rabies_dt = pd.to_datetime(merged["rabies_exp_date"])
checkin_dt = pd.to_datetime(merged["scheduled_checkin"]).dt.normalize()
med_dt = pd.to_datetime(df_bookings["med_administered_time"])
arr_dt = pd.to_datetime(df_bookings["actual_arrival"])

manifest = {
    "dataset_state": "DIRTY_QA_STRESS_TEST",
    "generated_at": datetime.now().isoformat(),
    "record_counts": {
        "clients": len(df_clients),
        "pets": len(df_pets),
        "service_bookings": len(df_bookings),
    },
    "injected_anomalies_summary": {
        "clients_missing_or_dup_emergency_phone": int(
            (df_clients["emergency_agent_phone"].isna() | (df_clients["emergency_agent_phone"] == df_clients["primary_phone"])).sum()
        ),
        "clients_optin_invalid_email": int(
            (df_clients["newsletter_opt_in"] & ~df_clients["email"].fillna("").str.contains("@")).sum()
        ),
        "pets_expired_rabies": int(rabies_dt.lt(checkin_dt).sum()),
        "pets_noncompliant_distemper": int(
            (~df_pets["distemper_verified"] & ~df_pets["distemper_vet_exemption"]).sum()
        ),
        "bookings_completed_missing_arrival": int(
            ((df_bookings["booking_status"] == "Completed") & df_bookings["actual_arrival"].isna()).sum()
        ),
        "bookings_med_before_arrival": int(
            (df_bookings["med_administered_time"].notna() & df_bookings["actual_arrival"].notna() & med_dt.lt(arr_dt)).sum()
        ),
        "bookings_unconsented_group_play": int(
            ((merged["facility_zone"] == "Group Daycare") & ~merged["group_housing_consent"]).sum()
        ),
        "bookings_small_run_weight_violation": int(
            ((merged["station_id"] == "RUN-SM-01") & merged["weight_lbs"].gt(25.0)).sum()
        ),
        "bookings_single_station_slot_collisions": int(
            ((df_bookings["station_id"] != "YARD-GRP-A") & df_bookings.duplicated(subset=["block_slot_id"], keep=False)).sum()
        ),
    },
}

with open("dirty_qa_manifest.json", "w") as f:
    json.dump(manifest, f, indent=2)

print("Dirty QA dataset & manifest generated:")
print(json.dumps(manifest["injected_anomalies_summary"], indent=2))
