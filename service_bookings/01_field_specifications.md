# 01. Field Specifications: `service_bookings` Table

* **Source File:** `portoflio_service_bookings.csv`
* **Database Schema & Table:** `core.service_bookings`
* **Table Grain:** One row per individual pet service reservation (`booking_id`), optionally grouped into a household reservation via `booking_group_id`.

| Column Name | Data Type | Nullable | Constraint / Format | Description & Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `booking_id` | `VARCHAR(12)` | No | `PRIMARY KEY`, `^SRV-[0-9]{5,}$` | Unique synthetic identifier for the individual pet reservation (e.g., `SRV-30001`). |
| `booking_group_id` | `VARCHAR(12)` | Yes | `^GRP-[0-9]{5,}$` | Shared household identifier linking multi-pet family reservations booked together (`NULL` for single-pet bookings). |
| `is_multi_pet_booking` | `BOOLEAN` | No | `NOT NULL` | Flag indicating whether the reservation belongs to a multi-pet household group (`booking_group_id IS NOT NULL`). |
| `block_slot_id` | `VARCHAR(30)` | No | `YYYYMMDD-STATION-HHMM` | Deterministic composite key used by the front-end calendar grid to snap events into station swimlanes and detect collisions. |
| `pet_id` | `VARCHAR(12)` | No | `FOREIGN KEY` -> `core.pets(pet_id)` | Links the reservation to the specific animal receiving care. |
| `client_id` | `VARCHAR(12)` | No | `FOREIGN KEY` -> `core.clients(client_id)` | Links the reservation to the financially responsible household account. |
| `station_id` | `VARCHAR(15)` | No | e.g., `RUN-LG-01`, `YARD-GRP-A` | Specific physical kennel run, play yard, or grooming table assigned to the booking. |
| `facility_zone` | `VARCHAR(30)` | No | e.g., `Boarding - Large`, `Group Daycare` | Operational zone grouping stations by service type and enclosure size. |
| `service_type` | `VARCHAR(40)` | No | e.g., `Overnight Boarding`, `Full Groom & Bath` | Specific animal care service booked (`Overnight Boarding`, `Full-Day Group Play`, `Half-Day Daycare`, `Full Groom & Bath`). |
| `booking_status` | `VARCHAR(20)` | No | `Completed`, `Scheduled`, `No-Show`, `Cancelled` | Operational lifecycle status governed by the admin-customizable `status_cutoff_dt`. |
| `scheduled_checkin` | `TIMESTAMP` | No | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Planned arrival date and time snapped to discrete facility intake hours. |
| `actual_arrival` | `TIMESTAMP` | Yes | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Recorded physical check-in timestamp (`NULL` for future `Scheduled` bookings or `No-Show` records). |
| `scheduled_checkout` | `TIMESTAMP` | No | `> scheduled_checkin` | Expected departure timestamp (`+2h` to `+8h` for day services; `+1` to `+4` days for overnight boarding). |
| `med_administered_name` | `VARCHAR(60)` | Yes | `NULL` if no meds | Name and strength of scheduled owner-supplied medication administered during stay (e.g., `Trazodone 50mg`). |
| `med_administered_route` | `VARCHAR(10)` | Yes | `PO`, `SQ`, `Topical`, `Otic` | Administration route required whenever `med_administered_name IS NOT NULL`. |
| `med_schedule_label` | `VARCHAR(30)` | Yes | e.g., `BID (Every 12h)` | Admin-customizable dosing schedule tag (`AM/PM Pre-Event`, `BID`, `SID`). |
| `med_administered_time` | `TIMESTAMP` | Yes | `>= actual_arrival` | Timestamp when staff administered the scheduled medication. Must occur after physical arrival. |
| `ui_color_hex` | `CHAR(7)` | No | `^#[0-9A-Fa-f]{6}$` | Pre-computed hex color code used by front-end swimlane cards to distinguish service categories. |
