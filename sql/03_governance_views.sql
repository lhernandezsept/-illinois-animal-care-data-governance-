-- ============================================================================
-- File: 03_governance_views.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Surface clean, role-based operational views for daily shift handoffs.
--
-- Governance & Auditability Rationale:
--   * Active Record Filtering -> Excludes soft-deleted records 
--     (WHERE archived_at IS NULL) so front-line staff only schedule active 
--     clients and pets while preserving full history in base tables.
--   * Standardized Shift Handoff -> Joins relational tables into a single 
--     read-only view to eliminate manual cross-referencing errors.
-- ============================================================================

CREATE OR REPLACE VIEW vw_active_shift_handoff AS
SELECT 
    sb.booking_id,
    sb.start_time,
    sb.end_time,
    sb.service_type,
    sb.status AS booking_status,
    p.pet_id,
    p.pet_name,
    p.species,
    p.special_notes AS care_and_medical_alerts,
    c.client_id,
    c.full_name AS client_name,
    c.phone AS emergency_contact
FROM service_bookings sb
JOIN pets p 
    ON sb.pet_id = p.pet_id
JOIN clients c 
    ON sb.client_id = c.client_id
WHERE c.archived_at IS NULL
  AND p.archived_at IS NULL;

