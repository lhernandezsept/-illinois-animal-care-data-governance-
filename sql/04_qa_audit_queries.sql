-- ============================================================================
-- File: 04_qa_audit_queries.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Run automated SQL quality checks to verify relational integrity, 
--          detect operational anomalies, and audit ALCOA+ completeness.
--
-- Governance & Auditability Rationale:
--   * Zero-Orphan Verification -> Confirms 100% referential integrity across 
--     all parent-child relationships.
--   * Operational Exception Detection -> Surfaces missing arrival timestamps, 
--     unlogged medication administrations, and expired compliance records.
-- ============================================================================

-- 1. Referential Integrity Audit (Should return 0 orphan rows)
SELECT 
    'Orphan Pets (No Client)' AS audit_check,
    COUNT(*) AS anomaly_count
FROM pets p
LEFT JOIN clients c ON p.client_id = c.client_id
WHERE c.client_id IS NULL

UNION ALL

SELECT 
    'Orphan Bookings (No Pet)' AS audit_check,
    COUNT(*) AS anomaly_count
FROM service_bookings sb
LEFT JOIN pets p ON sb.pet_id = p.pet_id
WHERE p.pet_id IS NULL;

-- 2. Operational Timestamp Completeness Check
-- Flags bookings marked active/completed without an actual arrival timestamp
SELECT 
    booking_id,
    client_id,
    pet_id,
    booking_status,
    scheduled_checkin,
    actual_arrival
FROM service_bookings
WHERE booking_status IN ('Checked In', 'Completed', 'In Progress')
  AND actual_arrival IS NULL;

-- 3. Medication Administration Audit Log
-- Flags scheduled medications missing an administration timestamp
SELECT 
    booking_id,
    pet_id,
    facility_zone,
    med_administered_name,
    med_schedule_label,
    med_administered_time
FROM service_bookings
WHERE med_administered_name IS NOT NULL
  AND med_administered_time IS NULL;

-- 4. Governance Summary Metrics (Portfolio KPI Snapshot)
SELECT 
    (SELECT COUNT(*) FROM clients WHERE archived_at IS NULL) AS active_clients,
    (SELECT COUNT(*) FROM pets WHERE archived_at IS NULL) AS active_pets,
    (SELECT COUNT(*) FROM service_bookings) AS total_bookings,
    (SELECT COUNT(*) FROM vw_vaccine_compliance_audit) AS vaccine_compliance_flags,
    (SELECT COUNT(*) FROM vw_medication_and_handling_alerts) AS high_care_alerts;

