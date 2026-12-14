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


-- ============================================================================
-- View 4: vw_partner_population_insights
-- Owner/Overseer: store_manager role (Daily Operational & Sponsor Reporting)
-- Purpose: Zero-PII daily population rollup for Store Manager oversight,
--          staffing forecasts, and external veterinary/sponsor partnerships.
-- ============================================================================
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'store_manager') THEN
        CREATE ROLE store_manager NOLOGIN;
    END IF;
END $$;

DROP VIEW IF EXISTS vw_partner_population_insights;

CREATE VIEW vw_partner_population_insights AS
SELECT 
    CURRENT_DATE AS snapshot_date,
    p.species,
    CASE 
        WHEN p.weight_lbs <= 25 THEN 'Small (<= 25 lbs)'
        WHEN p.weight_lbs <= 60 THEN 'Medium (26-60 lbs)'
        ELSE 'Large (> 60 lbs)'
    END AS weight_tier,
    CASE 
        WHEN p.date_of_birth IS NULL THEN 'Unknown'
        WHEN p.date_of_birth > CURRENT_DATE - INTERVAL '1 year' THEN 'Puppy (< 1 yr)'
        WHEN p.date_of_birth >= CURRENT_DATE - INTERVAL '7 years' THEN 'Adult (1-7 yrs)'
        ELSE 'Senior (> 7 yrs)'
    END AS life_stage,
    COUNT(DISTINCT p.pet_id) AS active_pet_count,
    COUNT(sb.booking_id) AS active_or_completed_bookings,
    COUNT(DISTINCT CASE 
        WHEN DATE(sb.scheduled_checkin::TIMESTAMP) = CURRENT_DATE 
        THEN sb.booking_id 
    END) AS todays_scheduled_checkins,
    ROUND(
        100.0 * COUNT(DISTINCT CASE 
            WHEN NULLIF(TRIM(p.rabies_exp_date), '')::DATE >= CURRENT_DATE 
                 AND p.distemper_verified IS TRUE 
            THEN p.pet_id 
        END) / NULLIF(COUNT(DISTINCT p.pet_id), 0), 1
    ) AS vaccine_compliance_pct,
    COUNT(DISTINCT CASE 
        WHEN NULLIF(TRIM(sb.med_administered_name), '') IS NOT NULL 
        THEN p.pet_id 
    END) AS pets_with_active_meds
FROM pets p
LEFT JOIN service_bookings sb 
    ON p.pet_id = sb.pet_id 
    AND sb.booking_status NOT IN ('Cancelled', 'No-Show')
WHERE p.archived_at IS NULL
GROUP BY p.species, weight_tier, life_stage
ORDER BY active_pet_count DESC;

GRANT SELECT ON vw_partner_population_insights TO store_manager;
