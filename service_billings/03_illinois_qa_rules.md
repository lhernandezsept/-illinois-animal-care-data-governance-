# 03. Illinois Regulatory & Financial QA Rules: `service_billings` Table

* **Source File:** `portfolio_service_billings.csv`
* **Governing Standards:** Illinois Retail/Service Tax Compliance (Chicago `10.25%` composite rate on tangible grooming/nutrition goods), PCI-DSS Data Minimization, and `8 Ill. Adm. Code § 25.120`.

1. **`CHK_BIL_ORPHAN_FK`:** Verifies every `client_id` and `pet_id` in `core.service_billings` resolves to active parent records in `core.clients` and `core.pets`.
2. **`CHK_BIL_ENCLOSURE_WEIGHT_MATCH`:** Cross-checks `enclosure_tier` (`CRATE-SM-STK`, `RUN-SM-01`) against `core.pets.weight_lbs <= 25.0` to verify no oversized dog was billed into a small enclosure.
3. **`CHK_BIL_ARITHMETIC_INTEGRITY`:** Confirms `ROUND(subtotal_usd + il_tax_usd, 2) = total_billed_usd` and enforces `net_collected_usd = 0.00` whenever `payment_status IN ('Pending', 'Refunded', 'Voided')`.
4. **`CHK_BIL_PCI_TOKEN_HYGIENE`:** Validates `processor_ref_token` matches `^TXN-[A-F0-9]{10}$` and rejects any Luhn-valid credit card number pattern in text fields.
5. **`CHK_BIL_TOPPER_CONSENT_AUDIT`:** Flags rows where `nutrition_topper_addon > 0` to confirm intake palatability consent was documented for finicky/weight-loss animals (`weight_delta_pct <= -3.0%`).
