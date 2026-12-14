# 02. Data Governance & Visibility Matrix: `pets` Table

* **Source File:** `portfolio_pets.csv`
* **Privacy Scope:** Illinois Animal Welfare Act (`8 Ill. Adm. Code § 25.120`) & Facility Privacy-by-Design Standards.

| Column Name | Data Classification | Layer 1: Public Website (`vw_public_calendar`) | Layer 2: Newsletter / CRM (`vw_marketing_audience`) | Layer 3: Owner Portal (`vw_owner_portal_self`) | Layer 4: Staff & QA Ops (`vw_staff_compliance_ops`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `pet_id` | Internal Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `client_id` | Foreign Key Identifier | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `pet_name` | Quasi-Identifier | **Hidden** | **Exposed** *(If `opt_in = TRUE`)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `public_display_token` | Masked Public Token | **Exposed** *(If `social_consent = TRUE`)* | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `species` | Non-Sensitive Attribute | **Exposed** | **Exposed** *(Segmentation)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `breed` | Non-Sensitive Attribute | **Hidden** | **Exposed** *(Segmentation)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `weight_lbs` | Operational / Safety | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |

| `last_recorded_weight_lbs` | Regulated Health / Welfare | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `weight_delta_pct` | Regulated Health / Welfare | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** *(Welfare Audit Gate)* |
| `date_of_birth` | Quasi-Identifier / Age | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** *(Aggregated to Life Stage in Partner View)* |
| `rabies_exp_date` | Regulated Health | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `distemper_verified` | Regulated Health | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `distemper_vet_exemption` | Regulated Health | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `group_housing_consent` | Regulated Consent | **Hidden** | **Hidden** | **Exposed** *(Editable)* | **Exposed** |
| `photo_social_consent` | Privacy / Consent | **Filter Gate Only** | **Hidden** | **Exposed** *(Editable)* | **Exposed** |
| `handling_notes` | Sensitive Care / Safety | **Hidden** | **Hidden** | **Hidden** *(Staff Safety Only)* | **Exposed** *(Parsed Badges)* |

---

### Store Manager Daily Operational & Partner Oversight (`store_manager`)
* **Authorized View:** `vw_partner_population_insights` (`GRANT SELECT ON vw_partner_population_insights TO store_manager`)
* **Governance Scope:** Oversees daily active check-ins (`todays_scheduled_checkins`), immunization compliance rates, weight-tier and life-stage cohort occupancy, and medication demand without accessing raw client PII (`email`, `primary_phone`, or payment records).
* **External Sharing Rule:** Approved for non-PII population rollups shared with veterinary partners, nutrition/wellness sponsors, and capacity planners.
