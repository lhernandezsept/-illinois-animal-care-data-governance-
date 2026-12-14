# 01. Field Specifications: `pets` Table

* **Source File:** `portfolio_pets.csv`
* **Database Schema & Table:** `core.pets`
* **Table Grain:** One row per individual animal (`pet_id`), linked to a parent household via `client_id` (`core.clients`).

| Column Name | Data Type | Nullable | Constraint / Format | Description & Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `pet_id` | `VARCHAR(12)` | No | `PRIMARY KEY`, `^PET-[0-9]{4,}$` | Unique synthetic system identifier for the animal (e.g., `PET-2001`). |
| `client_id` | `VARCHAR(12)` | No | `FOREIGN KEY` -> `core.clients(client_id)` | Links the pet to its legal owner/household account (`1:N` relationship). |
| `pet_name` | `VARCHAR(50)` | No | `NOT NULL` | Animal's call name used in owner portal, staff shift sheets, and opt-in marketing. |
| `public_display_token` | `VARCHAR(65)` | No | `^PT-[A-F0-9]{6} \(.+\)$` | Privacy-safe display label combining a 6-character SHA-256 hash prefix and pet name (e.g., `PT-8F3A9C (Biscuit)`). |
| `species` | `VARCHAR(20)` | No | `CHECK (species IN ('Canine', 'Feline'))` | Taxonomic species classification governing housing zones and vaccine rules. |
| `breed` | `VARCHAR(60)` | No | `NOT NULL` | Primary breed or mix descriptor used for size estimation and care planning. |
| `weight_lbs` | `DECIMAL(5,1)` | No | `CHECK (weight_lbs >= 1.0)` | Current body weight in pounds (`lbs`). Enforces physical enclosure weight limits (`RUN-SM-01 <= 25.0 lbs`). |

| `last_recorded_weight_lbs` | `DECIMAL(5,1)` | Yes | `CHECK (last_recorded_weight_lbs >= 1.0)` | Most recent scale check during extended boarding stays; compared against `weight_lbs` to monitor finicky eaters. |
| `weight_delta_pct` | `DECIMAL(5,2)` | Yes | `((last - baseline) / baseline) * 100` | Percentage weight variance from baseline (`<= -3.0%` triggers Yellow Alert feeding protocol; `<= -5.0%` triggers Red Alert escalation). |
| `date_of_birth` | `DATE` | No | ISO-8601 (`YYYY-MM-DD`), `<= CURRENT_DATE` | Animal's birth date used to derive zero-PII veterinary life-stage cohorts (`Puppy < 1 yr`, `Adult 1-7 yrs`, `Senior > 7 yrs`) for partner reporting and senior-care zoning. |
| `rabies_exp_date` | `DATE` | No | ISO-8601 (`YYYY-MM-DD`) | Expiration date of current rabies vaccination certificate required under Illinois law. |
| `distemper_verified` | `BOOLEAN` | No | `NOT NULL` | Indicates verified proof of current Distemper vaccination (`DHPP` for canines / `FVRCP` for felines). |
| `distemper_vet_exemption` | `BOOLEAN` | No | `DEFAULT FALSE` | Indicates a signed written veterinary medical exemption on file when `distemper_verified = FALSE` (`8 Ill. Adm. Code § 25.120`). |
| `group_housing_consent` | `BOOLEAN` | No | `DEFAULT FALSE` | Prior written owner consent for shared runs or communal playgroups (must be retained 12 months in Illinois). |
| `photo_social_consent` | `BOOLEAN` | No | `DEFAULT FALSE` | Explicit owner permission to display `public_display_token` on public schedule boards (`Layer 1`). |
| `handling_notes` | `TEXT` | Yes | Objective safety/care text | Free-text accessibility, sensory, or behavioral handling instructions (e.g., `Blind left eye - approach from right`). |
