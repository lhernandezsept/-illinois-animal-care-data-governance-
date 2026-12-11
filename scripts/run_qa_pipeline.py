import json
import re
import pandas as pd

# 1. INGEST RAW DIRTY TABLES & MANIFEST
df_clients = pd.read_csv("dirty_clients_n120_v2.csv")
df_pets = pd.read_csv("dirty_pets_n190_v2.csv")
df_bookings = pd.read_csv("dirty_service_bookings_n320_30d_v2.csv")

with open("dirty_qa_manifest.json", "r") as f:
    manifest = json.load(f)

# 2. CLEAN & PARSE FREE-TEXT HANDLING NOTES INTO SAFETY BADGES
def clean_handling_text(val):
    if pd.isna(val) or not str(val).strip():
        return "Standard intake - no special notes"
    cleaned = re.sub(r"\s+", " ", str(val)).strip()
    cleaned = re.sub(r"\s*!+\s*$", "", cleaned)
    return cleaned.capitalize()

def extract_safety_badges(val):
    if pd.isna(val) or not str(val).strip():
        return "NONE"
    text = str(val).upper()
    badges = []
    if "BLIND" in text:
        badges.append("BLIND_LEFT" if "LEFT" in text or "L EYE" in text else "VISUAL_IMPAIRMENT")
    if "DEAF" in text or "HEARING" in text:
        badges.append("DEAF")
    if "BARRIER" in text or "REACTIVE" in text:
        badges.append("BARRIER_REACTIVE")
    if "MOBILITY" in text or "LIFT" in text:
        badges.append("MOBILITY_SUPPORT")
    if "ESCAPE" in text or "DOUBLE-LATCH" in text:
        badges.append("ESCAPE_RISK")
    return "|".join(badges) if badges else "NONE"

df_pets["handling_notes_clean"] = df_pets["handling_notes"].apply(clean_handling_text)
df_pets["safety_badges"] = df_pets["handling_notes"].apply(extract_safety_badges)

# 3. SINGLE-TABLE & CROSS-TABLE ILLINOIS QA FLAGS
# A. Clients QA Flags
df_clients["chk_cli_emerg_invalid"] = (
    df_clients["emergency_agent_phone"].isna()
    | (df_clients["emergency_agent_phone"] == df_clients["primary_phone"])
)
df_clients["chk_cli_optin_bad_email"] = (
    df_clients["newsletter_opt_in"]
    & ~df_clients["email"].fillna("").str.contains("@")
)

# B. Pets QA Flags
df_pets["chk_pet_distemper_noncompliant"] = (
    ~df_pets["distemper_verified"] & ~df_pets["distemper_vet_exemption"]
)

# C. Bookings & Cross-Table QA Flags (Bookings JOIN Pets)
merged = df_bookings.merge(
    df_pets[["pet_id", "rabies_exp_date", "group_housing_consent", "weight_lbs", "safety_badges"]],
    on="pet_id",
    how="left",
)

rabies_dt = pd.to_datetime(merged["rabies_exp_date"])
checkin_dt = pd.to_datetime(merged["scheduled_checkin"]).dt.normalize()
med_dt = pd.to_datetime(merged["med_administered_time"])
arr_dt = pd.to_datetime(merged["actual_arrival"])

merged["chk_pet_rabies_expired"] = rabies_dt.lt(checkin_dt)
merged["chk_srv_missing_arrival"] = (
    (merged["booking_status"] == "Completed") & merged["actual_arrival"].isna()
)
merged["chk_srv_med_before_arrival"] = (
    merged["med_administered_time"].notna()
    & merged["actual_arrival"].notna()
    & med_dt.lt(arr_dt)
)
merged["chk_srv_med_missing_route"] = (
    merged["med_administered_name"].notna() & merged["med_administered_route"].isna()
)
merged["chk_pet_unconsented_group"] = (
    (merged["facility_zone"] == "Group Daycare") & ~merged["group_housing_consent"]
)
merged["chk_srv_weight_violation"] = (
    (merged["station_id"] == "RUN-SM-01") & merged["weight_lbs"].gt(25.0)
)
merged["chk_srv_slot_collision"] = (
    (merged["station_id"] != "YARD-GRP-A")
    & merged.duplicated(subset=["block_slot_id"], keep=False)
)

# Master QA Quarantine Flag
qa_cols = [c for c in merged.columns if c.startswith("chk_")]
merged["is_qa_quarantined"] = merged[qa_cols].any(axis=1)

# 4. VERIFY 100% RECALL AGAINST DIRTY_QA_MANIFEST.JSON
detected_counts = {
    "clients_missing_or_dup_emergency_phone": int(df_clients["chk_cli_emerg_invalid"].sum()),
    "clients_optin_invalid_email": int(df_clients["chk_cli_optin_bad_email"].sum()),
    "pets_expired_rabies": int(merged["chk_pet_rabies_expired"].sum()),
    "pets_noncompliant_distemper": int(df_pets["chk_pet_distemper_noncompliant"].sum()),
    "bookings_completed_missing_arrival": int(merged["chk_srv_missing_arrival"].sum()),
    "bookings_med_before_arrival": int(merged["chk_srv_med_before_arrival"].sum()),
    "bookings_unconsented_group_play": int(merged["chk_pet_unconsented_group"].sum()),
    "bookings_small_run_weight_violation": int(merged["chk_srv_weight_violation"].sum()),
    "bookings_single_station_slot_collisions": int(merged["chk_srv_slot_collision"].sum()),
}

expected_counts = manifest["injected_anomalies_summary"]
for rule_key, expected_val in expected_counts.items():
    detected_val = detected_counts[rule_key]
    assert detected_val == expected_val, f"Recall mismatch on {rule_key}: {detected_val} != {expected_val}"

# 5. EXPORT QA-ENRICHED TABLES FOR LAYER 1-4 VIEWS
df_clients.to_csv("qa_clients_flagged.csv", index=False)
df_pets.to_csv("qa_pets_flagged.csv", index=False)
merged.to_csv("qa_service_bookings_flagged.csv", index=False)

print("100% QA DETECTION RECALL VERIFIED ACROSS ALL 9 ANOMALY TYPES!")
print(f"Total bookings quarantined for Illinois/Operational review: {merged['is_qa_quarantined'].sum()} / {len(merged)}")
print("Sample parsed safety badges:", df_pets[df_pets["safety_badges"] != "NONE"][["pet_name", "safety_badges"]].head(5).to_dict(orient="records"))
