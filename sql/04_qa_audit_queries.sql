-- ============================================================================
-- File: 04_qa_audit_queries.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Run automated SQL quality checks to verify relational integrity, 
--          detect operational anomalies, and capture portfolio KPI metrics.
-- ============================================================================

-- 1. Referential Integrity Audit (Confirms 0 orphan rows)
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
SELECT 
    booking_id, client_id, pet_id, booking_status, scheduled_checkin, actual_arrival
FROM service_bookings
WHERE booking_status IN ('Checked In', 'Completed', 'In Progress')
  AND actual_arrival IS NULL;

-- 3. Cancellation Timestamp Completeness Check
SELECT 
    booking_id, client_id, pet_id, booking_status, cancelled_at, cancellation_reason
FROM service_bookings
WHERE booking_status = 'Cancelled'
  AND cancelled_at IS NULL;

-- 4. Governance Summary Metrics (Portfolio KPI Snapshot)
SELECT 
    (SELECT COUNT(*) FROM clients WHERE archived_at IS NULL) AS active_clients,
    (SELECT COUNT(*) FROM pets WHERE archived_at IS NULL) AS active_pets,
    (SELECT COUNT(*) FROM service_bookings) AS total_bookings,
    (SELECT COUNT(*) FROM service_bookings WHERE booking_status IN ('Cancelled', 'No-Show')) AS cancelled_or_noshow,
    (SELECT COUNT(*) FROM vw_active_shift_handoff) AS active_shift_handoffs,
    (SELECT COUNT(*) FROM vw_vaccine_compliance_audit) AS vaccine_compliance_flags,
    (SELECT COUNT(*) FROM vw_medication_and_handling_alerts) AS high_care_alerts;


-- 5. Long-Stay Finicky Eater & Weight-Loss Welfare Audit (8 Ill. Adm. Code § 25.120)
SELECT 
    p.pet_id,
    p.client_id,
    p.pet_name,
    p.species,
    p.weight_lbs AS baseline_weight_lbs,
    p.last_recorded_weight_lbs,
    p.weight_delta_pct,
    CASE 
        WHEN p.weight_delta_pct <= -5.0 THEN 'RED ALERT (>= 5% Loss — Vet/Owner Escalation)'
        WHEN p.weight_delta_pct <= -3.0 THEN 'YELLOW ALERT (>= 3% Loss — Quiet Dining & Topper Protocol)'
        ELSE 'Normal'
    END AS welfare_alert_tier
FROM pets p
WHERE p.archived_at IS NULL
  AND p.weight_delta_pct <= -3.0
ORDER BY p.weight_delta_pct ASC;
