-- ============================================================================
-- File: 02_soft_deletes_and_checks.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Implement soft-delete lifecycle columns and domain validation rules.
--
-- Governance & Auditability Rationale:
--   * Soft-Delete Columns (archived_at) -> Supports the ON DELETE RESTRICT 
--     policy from 01 by allowing inactive clients and pets to be retired 
--     from active operations without destroying historical service_bookings.
--   * CHECK Constraints -> Blocks invalid financial authorization limits, 
--     impossible pet weights, and inverted check-in/check-out timestamps.
-- ============================================================================

-- 1. Add soft-delete audit timestamps to entity tables
ALTER TABLE clients
ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ DEFAULT NULL;

ALTER TABLE pets
ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ DEFAULT NULL;

-- 2. Enforce domain integrity checks matching exact Supabase columns
ALTER TABLE clients
ADD CONSTRAINT chk_valid_vet_auth_limit
CHECK (vet_auth_limit_usd >= 0);

ALTER TABLE pets
ADD CONSTRAINT chk_valid_pet_weight
CHECK (weight_lbs > 0);

ALTER TABLE service_bookings
ADD CONSTRAINT chk_valid_booking_window
CHECK (scheduled_checkout >= scheduled_checkin);

