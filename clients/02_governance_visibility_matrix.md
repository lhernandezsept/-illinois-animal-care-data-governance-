# 02. Data Governance & Visibility Matrix: `clients` Table

* **Source File:** `portoflio_clients.csv`
* **Privacy Scope:** Illinois Veterinary Confidentiality principles (`225 ILCS 115/25.17(e)`) & CAN-SPAM Act.

| Column Name | Data Classification | Layer 1: Public Website (`vw_public_calendar`) | Layer 2: Newsletter / CRM (`vw_marketing_audience`) | Layer 3: Owner Portal (`vw_owner_portal_self`) | Layer 4: Staff & QA Ops (`vw_staff_compliance_ops`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `client_id` | Internal Identifier | **Hidden** | **Exposed** *(Join Key)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `full_name` | Confidential PII | **Hidden** | **Masked** *(First Name Only)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `email` | Confidential PII | **Hidden** | **Exposed** *(If `opt_in = TRUE`)* | **Exposed** *(RLS Self Only)* | **Exposed** |
| `primary_phone` | Confidential PII | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `city` | Quasi-Identifier | **Hidden** | **Exposed** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `state` | Quasi-Identifier | **Hidden** | **Exposed** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `zip_code` | Quasi-Identifier | **Hidden** | **Exposed** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `emergency_agent_name` | Regulated Contact PII | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `emergency_agent_phone` | Regulated Contact PII | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `vet_clinic_name` | Operational / Care | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `vet_auth_limit_usd` | Financial Authorization | **Hidden** | **Hidden** | **Exposed** *(RLS Self Only)* | **Exposed** |
| `newsletter_opt_in` | Compliance / Consent | **Hidden** | **Filter Gate Only** | **Exposed** *(Editable)* | **Exposed** |
| `created_at` | System Metadata | **Hidden** | **Hidden** | **Hidden** | **Exposed** |
