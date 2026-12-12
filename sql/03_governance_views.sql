-- ============================================================================
-- File: 03_governance_views.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Surface clean, role-based operational views for daily shift handoffs.
--
-- Governance & Auditability Rationale:
--   * Active Record Filtering -> Excludes soft-deleted records 
--     (WHERE archived_at IS NULL) so front-line staff only schedule active 
--     clients and pets while preserving full history in base tables.
--   * Clinical & Safety Visibility -> Combines handling notes, vaccine status, 
--     medication schedules, and vet authorization limits into one view.
-- ============================================================================

DROP VIEW IF EXISTS vw_active_shift_handoff;
CREATE VIEW vw_active_shift_handoff AS
SELECT 
    sb.booking_id,
    sb.booking_group_id,
    sb.facility_zone,
    sb.station_id,
    sb.service_type,
    sb.booking_status,
    sb.scheduled_checkin,
    sb.scheduled_checkout,
    sb.actual_arrival,
    sb.med_administered_name,
    sb.med_administered_route,
    sb.med_schedule_label,
    sb.med_administered_time,
    p.pet_id,
    p.pet_name,
    p.species,
    p.breed,
    p.weight_lbs,
    p.rabies_exp_date,
    p.distemper_verified,
    p.handling_notes,
    c.client_id,
    c.full_name AS client_name,
    c.primary_phone,
    c.emergency_agent_name,
    c.emergency_agent_phone,
    c.vet_clinic_name,
    c.vet_auth_limit_usd
FROM service_bookings sb
JOIN pets p 
    ON sb.pet_id = p.pet_id
JOIN clients c 
    ON sb.client_id = c.client_id
WHERE c.archived_at IS NULL
  AND p.archived_at IS NULL;

-- ============================================================================
-- View 2: vw_medication_and_handling_alerts
-- Purpose: Isolate high-risk pets requiring active medication or special 
--          behavioral/disability handling during the current shift.
-- ============================================================================
CREATE OR REPLACE VIEW vw_medication_and_handling_alerts AS
SELECT 
    sb.booking_id,
    sb.facility_zone,
    sb.station_id,
    sb.booking_status,
    p.pet_id,
    p.pet_name,
    p.species,
    p.weight_lbs,
    p.handling_notes,
    sb.med_administered_name,
    sb.med_administered_route,
    sb.med_schedule_label,
    sb.med_administered_time,
    c.full_name AS client_name,
    c.emergency_agent_name,
    c.emergency_agent_phone,
    c.vet_clinic_name,
    c.vet_auth_limit_usd
FROM service_bookings sb
JOIN pets p 
    ON sb.pet_id = p.pet_id
JOIN clients c 
    ON sb.client_id = c.client_id
WHERE c.archived_at IS NULL
  AND p.archived_at IS NULL
  AND (
      sb.med_administered_name IS NOT NULL 
      OR p.handling_notes IS NOT NULL
  );

-- ============================================================================
-- View 3: vw_vaccine_compliance_audit
-- Purpose: Flag active pets with expired rabies vaccinations or unverified 
--          distemper records before check-in.
-- ============================================================================
CREATE OR REPLACE VIEW vw_vaccine_compliance_audit AS
SELECT 
    p.pet_id,
    p.pet_name,
    p.species,
    p.rabies_exp_date,
    p.distemper_verified,
    CASE 
        WHEN NULLIF(TRIM(p.rabies_exp_date), '') IS NULL THEN 'MISSING RABIES DATE'
        WHEN NULLIF(TRIM(p.rabies_exp_date), '')::DATE < CURRENT_DATE THEN 'EXPIRED RABIES'
        WHEN p.distemper_verified IS NOT TRUE THEN 'DISTEMPER UNVERIFIED'
        ELSE 'COMPLIANT'
    END AS compliance_status,
    c.client_id,
    c.full_name AS client_name,
    c.primary_phone
FROM pets p
JOIN clients c 
    ON p.client_id = c.client_id
WHERE c.archived_at IS NULL
  AND p.archived_at IS NULL
  AND (
      NULLIF(TRIM(p.rabies_exp_date), '') IS NULL
      OR NULLIF(TRIM(p.rabies_exp_date), '')::DATE < CURRENT_DATE 
      OR p.distemper_verified IS NOT TRUE
  );

