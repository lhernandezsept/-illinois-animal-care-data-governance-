# 03. Illinois Regulatory & Data Quality Rules: `clients` Table

* **Source File:** `portoflio_clients.csv`
* **Governing Statute:** Illinois Animal Welfare Act (`225 ILCS 605` / `8 Ill. Adm. Code § 25.120`).

1. **`CHK_CLI_EMERG_MISSING` (8 Ill. Adm. Code § 25.120):** Flags any record where `emergency_contact_name IS NULL` or `emergency_contact_phone IS NULL`.
2. **`CHK_CLI_EMERG_DUPLICATE`:** Flags records where `emergency_contact_phone = primary_phone`, which invalidates the secondary contact requirement.
3. **`CHK_CLI_OPTIN_EMAIL` (CAN-SPAM Governance):** Ensures no record enters Layer 2 (`vw_marketing_audience`) if `newsletter_opt_in = TRUE` while `email IS NULL` or malformed.
4. **`CHK_CLI_DATA_MINIMIZATION`:** Verifies that prohibited attributes (raw payment card numbers, SSNs, driver's license numbers, and plaintext portal passwords) are absent from the table schema.
