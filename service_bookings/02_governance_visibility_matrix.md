# 02. Data Governance & Visibility Matrix: `service_bookings` Table

* **Source File:** `portoflio_service_bookings.csv`
* **Privacy & UI Scope:** Front-End Block Schedule Isolation & Clinical/Care Confidentiality (`225 ILCS 115` / `8 Ill. Adm. Code Part 25`).

| Column Name | Data Classification | Layer 1: Public Website (`vw_public_calendar`) | Layer 2: Newsletter / CRM (`vw_marketing_audience`) | Layer 3: Owner Portal (`vw_owner_portal_self`) | Layer 4: Staff & QA Ops (`vw_staff_compliance_ops`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `booking_id` | Internal Identifier | **Exposed** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `booking_group_id` | Household Grouping ID | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `is_multi_pet_booking` | Operational Flag | **Hidden** | **Exposed** *(Segmentation)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `block_slot_id` | UI Grid Composite Key | **Exposed** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `pet_id` | Foreign Key Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `client_id` | Foreign Key Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `station_id` | Facility Resource | **Exposed** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `facility_zone` | Facility Resource | **Exposed** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `service_type` | Service Metadata | **Exposed** | **Exposed** *(Last Service)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `booking_status` | Operational Lifecycle | **Filtered** *(!= Cancelled)* | **Filter Gate** *(Completed)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `scheduled_checkin` | Schedule Timestamp | **Exposed** | **Aggregated** *(Max Date)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `actual_arrival` | Operational Log | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `scheduled_checkout` | Schedule Timestamp | **Exposed** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `med_administered_name` | Regulated Care / Meds | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `med_administered_route` | Regulated Care / Meds | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `med_schedule_label` | Regulated Care / Meds | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `med_administered_time` | Regulated Care / Meds | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `ui_color_hex` | UI Presentation Metadata | **Exposed** | **Hidden** | **Exposed** | **Exposed** |

---

### Store Manager Daily Operational & Partner Oversight (`store_manager`)
* **Authorized View:** `vw_partner_population_insights` (`GRANT SELECT ON vw_partner_population_insights TO store_manager`)
* **Governance Scope:** Oversees daily active check-ins (`todays_scheduled_checkins`), immunization compliance rates, weight-tier occupancy, and medication demand without accessing raw client PII (`email`, `primary_phone`, or payment records).
* **External Sharing Rule:** Approved for non-PII population rollups shared with veterinary partners, nutrition/wellness sponsors, and capacity planners.
