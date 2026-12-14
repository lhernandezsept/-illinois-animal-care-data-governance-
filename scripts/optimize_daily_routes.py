import csv
import math
from datetime import datetime, timedelta
from itertools import permutations
from pathlib import Path

DEPOT = {
    "name": "Portage Park Facility Depot",
    "address": "4800 W Irving Park Rd",
    "zip": "60641",
    "lat": 41.9538,
    "lon": -87.7645,
}

AVG_CHICAGO_MPH = 18.0  # Accounts for local arterial & I-90/94 morning traffic
STOP_DWELL_MINS = 5     # Curbside pickup & crate secure time

def haversine_miles(lat1, lon1, lat2, lon2):
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)) * 1.28  # 1.28x Manhattan grid factor

in_path = Path("data/transport_samples/daily_transport_bookings_2026_12_14.csv")
with open(in_path, mode="r", encoding="utf-8") as f:
    stops = [r for r in csv.DictReader(f) if r["rabies_verified"] == "TRUE"]

# Exact TSP solver for morning wave (guarantees global optimal driving sequence)
best_order = None
best_miles = float("inf")

for perm in permutations(stops):
    dist = 0.0
    cur_lat, cur_lon = DEPOT["lat"], DEPOT["lon"]
    for s in perm:
        slat, slon = float(s["latitude"]), float(s["longitude"])
        dist += haversine_miles(cur_lat, cur_lon, slat, slon)
        cur_lat, cur_lon = slat, slon
    dist += haversine_miles(cur_lat, cur_lon, DEPOT["lat"], DEPOT["lon"])
    if dist < best_miles:
        best_miles = dist
        best_order = perm

start_dt = datetime(2026, 12, 14, 7, 30)
cur_dt = start_dt
cur_lat, cur_lon = DEPOT["lat"], DEPOT["lon"]
manifest_rows = []

for seq, s in enumerate(best_order, start=1):
    slat, slon = float(s["latitude"]), float(s["longitude"])
    leg_miles = round(haversine_miles(cur_lat, cur_lon, slat, slon), 2)
    drive_mins = max(3, round((leg_miles / AVG_CHICAGO_MPH) * 60))
    cur_dt += timedelta(minutes=drive_mins)
    eta_str = cur_dt.strftime("%I:%M %p")
    cur_dt += timedelta(minutes=STOP_DWELL_MINS)
    cur_lat, cur_lon = slat, slon

    manifest_rows.append({
        "manifest_id": "MAN-2026-1214-AM",
        "driver_staff_id": "STF-15",
        "vehicle_id": "VAN-02",
        "stop_sequence": seq,
        "stop_type": "PICKUP",
        "booking_id": s["booking_id"],
        "pet_id": s["pet_id"],
        "pet_name": s["pet_name"],
        "neighborhood": s["neighborhood"],
        "street_address": s["street_address"],
        "zip_code": s["zip_code"],
        "latitude": s["latitude"],
        "longitude": s["longitude"],
        "crate_type": s["crate_type"],
        "handling_flag": s["handling_flag"],
        "leg_miles": leg_miles,
        "scheduled_eta": eta_str,
    })

# Final return leg to Portage Park Facility Depot
return_miles = round(haversine_miles(cur_lat, cur_lon, DEPOT["lat"], DEPOT["lon"]), 2)
return_mins = max(3, round((return_miles / AVG_CHICAGO_MPH) * 60))
cur_dt += timedelta(minutes=return_mins)
total_mins = int((cur_dt - start_dt).total_seconds() // 60)

manifest_rows.append({
    "manifest_id": "MAN-2026-1214-AM",
    "driver_staff_id": "STF-15",
    "vehicle_id": "VAN-02",
    "stop_sequence": len(manifest_rows) + 1,
    "stop_type": "FACILITY_DEPOT",
    "booking_id": "ALL_WAVE_1",
    "pet_id": "DEPOT",
    "pet_name": "Facility Unload",
    "neighborhood": "Portage Park",
    "street_address": DEPOT["address"],
    "zip_code": DEPOT["zip"],
    "latitude": DEPOT["lat"],
    "longitude": DEPOT["lon"],
    "crate_type": "All Crates Unloaded",
    "handling_flag": "Verify intake scan & hydration",
    "leg_miles": return_miles,
    "scheduled_eta": cur_dt.strftime("%I:%M %p"),
})

out_path = Path("data/transport_samples/locked_driver_manifest_2026_12_14.csv")
with open(out_path, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
    writer.writeheader()
    writer.writerows(manifest_rows)

print(f"OPTIMIZED ROUTE LOCKED: {round(best_miles, 2)} total miles | {total_mins} mins total loop (Max Crate Time <= 60m: {total_mins <= 60})")
for r in manifest_rows:
    print(f"  Stop {r['stop_sequence']}: {r['scheduled_eta']} | {r['neighborhood']} ({r['street_address']}) -> {r['pet_name']} [{r['leg_miles']} mi]")
