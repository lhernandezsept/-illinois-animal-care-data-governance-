# 03. Illinois Regulatory & Data Quality Rules: `pets` Table

* **Source File:** `portoflio_pets.csv`
* **Governing Statutes:** Illinois Animal Welfare Act (`225 ILCS 605` / `8 Ill. Adm. Code § 25.120`) & Illinois Animal Control Act.

1. **`CHK_PET_ORPHAN_FK`:** Verifies every `client_id` in `core.pets` resolves to an existing parent record in `core.clients`.
2. **`CHK_PET_RABIES_VALID` (Illinois Animal Control Act):** Flags any booking where `rabies_exp_date < DATE(scheduled_checkin)`.
3. **`CHK_PET_DISTEMPER_COMPLIANCE` (`8 Ill. Adm. Code § 25.120`):** Flags records where `distemper_verified = FALSE AND distemper_vet_exemption = FALSE`.
4. **`CHK_PET_GROUP_CONSENT` (`8 Ill. Adm. Code § 25.120`):** Flags any booking in `Group Daycare` or shared runs where `group_housing_consent = FALSE`.
5. **`CHK_PET_HANDLING_PARSE`:** Normalizes casing/whitespace on `handling_notes` and extracts structured safety badges (`BLIND_LEFT`, `DEAF`, `BARRIER_REACTIVE`, `MOBILITY_SUPPORT`, `ESCAPE_RISK`).
