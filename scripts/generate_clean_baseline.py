from datetime import datetime, timedelta
import hashlib
import random
from faker import Faker
import pandas as pd

fake = Faker("en_US")
Faker.seed(2026)
random.seed(2026)

BASE_DATE = datetime(2026, 12, 1, 7, 0)
CHI_LOCALES = [("Chicago", "60641"), ("Chicago", "60618"), ("Evanston", "60201"), ("Oak Park", "60302")]

# 1. CLIENTS (120 rows)
clients = []
for i in range(1, 121):
    p_phone = f"{random.choice(['312', '773', '872'])}-{fake.numerify('###-####')}"
    e_phone = f"{random.choice(['312', '773', '872'])}-{fake.numerify('###-####')}"
    while e_phone == p_phone:
        e_phone = f"{random.choice(['312', '773', '872'])}-{fake.numerify('###-####')}"
    city, zip_code = random.choice(CHI_LOCALES)
    clients.append({
        "client_id": f"CLI-{1000 + i}",
        "full_name": fake.name(),
        "email": fake.unique.email(),
        "primary_phone": p_phone,
        "city": city,
        "state": "IL",
        "zip_code": zip_code,
        "emergency_agent_name": fake.name(),
        "emergency_agent_phone": e_phone,
        "vet_clinic_name": f"{fake.last_name()} Animal Hospital",
        "vet_auth_limit_usd": random.choice([250, 500, 1000]),
        "newsletter_opt_in": random.choice([True, False]),
        "created_at": (BASE_DATE - timedelta(days=random.randint(30, 730))).isoformat(),
    })

df_clients = pd.DataFrame(clients)
df_clients.to_csv("data/clean/porfolio_clients.csv", index=False)
print(f"Saved data/clean/porfolio_clients.csv ({len(df_clients)} rows)")

# 2. PETS (190 rows, linked to df_clients)
BREEDS = [
    ("Canine", "Golden Retriever", 68.0),
    ("Canine", "French Bulldog", 23.0),
    ("Canine", "German Shepherd", 82.0),
    ("Canine", "Chihuahua", 9.5),
    ("Canine", "Labrador Mix", 55.0),
    ("Feline", "Domestic Shorthair", 11.0),
    ("Feline", "Maine Coon", 18.0),
]

CLEAN_NOTES = [
    "Standard intake - friendly with staff",
    "Blind left eye - approach from right",
    "Deaf - use gentle floor tap and visual hand signals",
    "Barrier reactive - cover kennel front during walk-bys",
    "Mobility support - use low-entry mat and ramp",
    "Double-latch protocol - agile jumper",
]

pets = []
pets_by_client = {c["client_id"]: [] for c in clients}

for i in range(1, 191):
    pet_id = f"PET-{2000 + i}"
    owner = clients[(i - 1) // 2] if i <= 120 else random.choice(clients)
    species, breed, avg_wt = random.choice(BREEDS)
    weight_lbs = max(5.0, round(avg_wt + random.uniform(-4.0, 5.0), 1))
    token_hash = hashlib.sha256(pet_id.encode()).hexdigest()[:6].upper()
    pet_name = fake.first_name()
    distemper_ok = random.choices([True, False], weights=[0.95, 0.05])[0]
    cohort = random.choices(["puppy", "adult", "senior"], weights=[0.15, 0.65, 0.20], k=1)[0]
    age_days = random.randint(60, 364) if cohort == "puppy" else (random.randint(365, 2555) if cohort == "adult" else random.randint(2556, 5475))
    dob_iso = (BASE_DATE - timedelta(days=age_days)).date().isoformat()
    wt_delta = random.uniform(-0.055, -0.015) if random.random() < 0.15 else random.uniform(-0.01, 0.015)
    last_wt = round(weight_lbs * (1 + wt_delta), 1)
    wt_delta_pct = round((last_wt - weight_lbs) / weight_lbs * 100, 2)

    pet_rec = {
        "pet_id": pet_id,
        "client_id": owner["client_id"],
        "pet_name": pet_name,
        "public_display_token": f"PT-{token_hash} ({pet_name})",
        "species": species,
        "breed": breed,
        "weight_lbs": weight_lbs,
        "last_recorded_weight_lbs": last_wt,
        "weight_delta_pct": wt_delta_pct,
        "date_of_birth": dob_iso,
        "rabies_exp_date": (BASE_DATE + timedelta(days=random.randint(60, 700))).date().isoformat(),
        "distemper_verified": distemper_ok,
        "distemper_vet_exemption": not distemper_ok,
        "group_housing_consent": random.choices([True, False], weights=[0.8, 0.2])[0],
        "photo_social_consent": random.choice([True, False]),
        "handling_notes": random.choice(CLEAN_NOTES),
    }
    pets.append(pet_rec)
    pets_by_client[owner["client_id"]].append(pet_rec)

df_pets = pd.DataFrame(pets)
df_pets.to_csv("data/clean/portfolio_pets.csv", index=False)

# 3. SERVICE BOOKINGS (300 rows, multi-pet family groups + admin cutoff)
STATUS_CUTOFF_DT = datetime(2026, 12, 10, 14, 30)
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
MEDS = [
    ("Trazodone 50mg", "PO", "AM/PM Pre-Event", 30),
    ("Gabapentin 100mg", "PO", "BID (Every 12h)", 45),
    ("Apoquel 16mg", "PO", "SID (Morning)", 20),
]

bookings = []
used_slots = set()
b_idx, g_idx = 1, 1

while len(bookings) < 300:
    client = random.choice(clients)
    fam = pets_by_client[client["client_id"]]
    if not fam:
        continue

    if len(fam) > 1 and random.random() < 0.70:
        booked_pets = fam
        grp_id = f"GRP-{40000 + g_idx}"
        g_idx += 1
    else:
        booked_pets = [random.choice(fam)]
        grp_id = None

    checkin = BASE_DATE + timedelta(days=random.randint(0, 29), hours=random.choice([7, 8, 9, 10, 12, 13, 14]))
    all_consented = all(p["group_housing_consent"] for p in booked_pets)
    elig_srv = [s for s in SERVICES if not ("Group" in s[0] and not all_consented)]
    srv_name, hrs, hex_col, zones = random.choice(elig_srv)

    checkout = checkin + timedelta(days=random.randint(1, 4)) if srv_name == "Overnight Boarding" else checkin + timedelta(hours=hrs)
    is_past = checkin.timestamp() < STATUS_CUTOFF_DT.timestamp()
    status = "Completed" if is_past else "Scheduled"
    arrival = (checkin + timedelta(minutes=random.randint(-10, 10))).isoformat() if is_past else None

    for p in booked_pets:
        if len(bookings) >= 300:
            break
        elig_st = [st for st in STATIONS if st["zone"] in zones and p["weight_lbs"] <= st["max_lbs"]]
        chosen_st, slot_id = None, None
        for st in random.sample(elig_st, len(elig_st)):
            key = f"{checkin.strftime('%Y%m%d')}-{st['station_id']}-{checkin.strftime('%H%M')}"
            if st["station_id"] == "YARD-GRP-A" or key not in used_slots:
                used_slots.add(key)
                chosen_st, slot_id = st, key
                break
        if not chosen_st:
            continue

        if random.random() < 0.30:
            m_name, m_route, m_sched, m_off = random.choice(MEDS)
            ref_t = datetime.fromisoformat(arrival) if arrival else checkin
            m_time = (ref_t + timedelta(minutes=m_off)).isoformat()
        else:
            m_name, m_route, m_sched, m_time = None, None, None, None

        bookings.append({
            "booking_id": f"SRV-{30000 + b_idx}",
            "booking_group_id": grp_id,
            "is_multi_pet_booking": grp_id is not None,
            "block_slot_id": slot_id,
            "pet_id": p["pet_id"],
            "client_id": client["client_id"],
            "station_id": chosen_st["station_id"],
            "facility_zone": chosen_st["zone"],
            "service_type": srv_name,
            "booking_status": status,
            "scheduled_checkin": checkin.isoformat(),
            "actual_arrival": arrival,
            "scheduled_checkout": checkout.isoformat(),
            "med_administered_name": m_name,
            "med_administered_route": m_route,
            "med_schedule_label": m_sched,
            "med_administered_time": m_time,
            "ui_color_hex": hex_col,
        })
        b_idx += 1

df_bookings = pd.DataFrame(bookings)

# Simulate operational attrition (~4% Cancelled with timestamp, ~2% No-Show)
df_bookings["cancelled_at"] = ""
df_bookings["cancellation_reason"] = ""
np.random.seed(42)
sample_idx = np.random.choice(df_bookings.index, size=18, replace=False)
reasons = [
    "Client travel schedule change",
    "Expired rabies vaccine flagged at pre-check",
    "Pet acute illness - rescheduled",
    "Weather advisory - client requested cancellation"
]
for i, idx in enumerate(sample_idx[:12]):
    df_bookings.loc[idx, "booking_status"] = "Cancelled"
    df_bookings.loc[idx, "actual_arrival"] = ""
    df_bookings.loc[idx, "med_administered_time"] = ""
    checkin_dt = pd.to_datetime(df_bookings.loc[idx, "scheduled_checkin"], errors="coerce")
    if pd.notnull(checkin_dt):
        df_bookings.loc[idx, "cancelled_at"] = (checkin_dt - pd.Timedelta(hours=24)).isoformat()
    df_bookings.loc[idx, "cancellation_reason"] = reasons[i % len(reasons)]

for idx in sample_idx[12:]:
    df_bookings.loc[idx, "booking_status"] = "No-Show"
    df_bookings.loc[idx, "actual_arrival"] = ""
    df_bookings.loc[idx, "med_administered_time"] = ""
    df_bookings.loc[idx, "cancellation_reason"] = "No-show - unconfirmed arrival past check-in window"
df_bookings.to_csv("data/clean/porfolio_service_bookings.csv", index=False)
print(f"Saved data/clean/portfolio_pets.csv ({len(df_pets)} rows)")
print(f"Saved data/clean/porfolio_service_bookings.csv ({len(df_bookings)} rows)")
