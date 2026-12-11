# 01. Field Specifications: `clients` Table

* **Source File:** `portoflio_clients.csv`
* **Database Schema & Table:** `core.clients`
* **Table Grain:** One row per unique household / primary account holder (`client_id`).

| Column Name | Data Type | Nullable | Constraint / Format | Description & Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `client_id` | `VARCHAR(12)` | No | `PRIMARY KEY`, `^CLI-[0-9]{4,}$` | Unique synthetic system identifier for the client account (e.g., `CLI-1001`). |
| `full_name` | `VARCHAR(100)` | No | `NOT NULL` | Full legal name of the primary account holder responsible for care authorization and billing. |
| `email` | `VARCHAR(120)` | No | `UNIQUE`, valid email syntax | Primary email address used for authenticated portal login (`Layer 3`) and opt-in marketing (`Layer 2`). |
| `primary_phone` | `VARCHAR(15)` | No | `^[0-9]{3}-[0-9]{3}-[0-9]{4}$` | Primary 10-digit contact telephone number for urgent operational updates. |
| `city` | `VARCHAR(50)` | No | Title Case (e.g., `Chicago`) | Municipality of client residence; used for regional segmentation and service-area reporting. |
| `state` | `CHAR(2)` | No | `CHECK (state = 'IL')` | Two-letter state code establishing Illinois regulatory jurisdiction. |
| `zip_code` | `VARCHAR(10)` | No | `^[0-9]{5}(-[0-9]{4})?$` | 5-digit (or ZIP+4) Illinois postal code (e.g., `60641`). |
| `emergency_contact_name` | `VARCHAR(100)` | No | `NOT NULL` | Full name of the designated secondary emergency contact authorized under `8 Ill. Adm. Code § 25.120`. |
| `emergency_contact_phone` | `VARCHAR(15)` | No | `!= primary_phone` | 10-digit telephone number for the designated emergency agent. Must be distinct from `primary_phone`. |
| `vet_clinic_name` | `VARCHAR(100)` | No | `NOT NULL` | Name of the client's designated primary veterinary clinic for emergency medical routing. |
| `vet_auth_limit_usd` | `INTEGER` | No | `CHECK (vet_auth_limit_usd >= 0)` | Pre-authorized dollar ceiling (e.g., `250`, `500`, `1000` USD) approved for emergency veterinary care. |
| `newsletter_opt_in` | `BOOLEAN` | No | `DEFAULT FALSE` | Explicit marketing consent flag (`TRUE` / `FALSE`). Gates inclusion in `vw_marketing_audience`. |
| `created_at` | `TIMESTAMP` | No | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Timestamp recording initial client account creation for tenure tracking and audit lineage. |
