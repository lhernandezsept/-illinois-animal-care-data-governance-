-- ============================================================================
-- File: 02_soft_deletes_and_checks.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Implement soft-delete lifecycle columns and domain validation rules.
--
-- Governance & Auditability Rationale:
--   * Soft-Delete Columns (archived_at) -> Supports the ON DELETE RESTRICT 
--     policy from 01 by allowing inactive clients and pets to be retired 
--     from active operations without destroying historical service_bookings.
--   * CHECK Constraints -> Blocks invalid financial or temporal entries 
--     (e.g., negative billing amounts) at the database layer.
-- ============================================================================

-- 1. Add soft-delete audit timestamps to entity tables
ALTER TABLE clients
ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ DEFAULT NULL;

ALTER TABLE pets
ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ DEFAULT NULL;

-- 2. Enforce domain integrity checks on transactional bookings
ALTER TABLE service_bookings
ADD CONSTRAINT chk_valid_booking_amount
CHECK (total_amount >= 0);

ALTER TABLE service_bookings
ADD CONSTRAINT chk_valid_service_dates
CHECK (end_time >= start_time);

