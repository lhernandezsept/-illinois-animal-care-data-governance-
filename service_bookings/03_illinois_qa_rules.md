# 03. Illinois Regulatory & Data Quality Rules: `service_bookings` Table

* **Source File:** `portoflio_service_bookings.csv`
* **Governing Standards:** Illinois Animal Welfare Act (`8 Ill. Adm. Code § 25.120`), ALCOA+ Chronological Integrity, and Facility Capacity Rules.

1. **`CHK_SRV_ORPHAN_FK`:** Verifies that both `pet_id` and `client_id` resolve to valid records in `core.pets` and `core.clients`, and that `pet.client_id = booking.client_id`.
2. **`CHK_SRV_MISSING_ARRIVAL`:** Flags records where `booking_status = 'Completed'` while `actual_arrival IS NULL`.
3. **`CHK_SRV_CHRONOLOGY_STAY`:** Flags impossible stay durations where `scheduled_checkout <= scheduled_checkin` or `actual_arrival > scheduled_checkout`.
4. **`CHK_SRV_MED_CHRONOLOGY` (ALCOA+ Temporal Integrity):** Flags records where `med_administered_time < actual_arrival` (medication logged prior to animal arriving on-site).
5. **`CHK_SRV_MED_ROUTE_COMPLETE`:** Flags records where `med_administered_name IS NOT NULL` while `med_administered_route IS NULL`.
6. **`CHK_SRV_ENCLOSURE_WEIGHT`:** Joins `core.pets` to flag animals exceeding physical station weight limits (e.g., `weight_lbs > 25.0` assigned to `RUN-SM-01`).
7. **`CHK_SRV_SLOT_COLLISION`:** Flags duplicate `block_slot_id` assignments on single-capacity stations (`RUN-LG-01`, `RUN-LG-02`, `RUN-SM-01`, `GROOM-01`).
