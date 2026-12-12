-- ============================================================================-- File: 01_constraints_and_keys.sql
-- Purpose: Enforce relational integrity across clients, pets, and bookings.
-- Governance Note: Uses ON DELETE RESTRICT on bookings to preserve historical 
--                  financial and operational audit trails.
-- ============================================================================
-- 1. Set Primary Keys on each table
ALTER TABLE clients 
ADD PRIMARY KEY (client_id);

ALTER TABLE pets 
ADD PRIMARY KEY (pet_id);

ALTER TABLE service_bookings 
ADD PRIMARY KEY (booking_id);

-- 2. Link pets to clients
ALTER TABLE pets
ADD CONSTRAINT fk_pets_client
FOREIGN KEY (client_id) 
REFERENCES clients (client_id)
ON DELETE CASCADE;

-- 3. Link service_bookings to clients and pets
ALTER TABLE service_bookings
ADD CONSTRAINT fk_bookings_client
FOREIGN KEY (client_id) 
REFERENCES clients (client_id)
ON DELETE RESTRICT;

ALTER TABLE service_bookings
ADD CONSTRAINT fk_bookings_pet
FOREIGN KEY (pet_id) 
REFERENCES pets (pet_id)
ON DELETE RESTRICT;

-- ============================================================================
-- File: 01_constraints_and_keys.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Enforce relational integrity across clients, pets, and bookings.
--
-- Governance & Auditability Rationale:
--   * service_bookings (invoices, care logs, timestamps) -> ON DELETE RESTRICT
--     Impact: High — Protects the historical ledger, preserves immutable 
--     audit trails (ALCOA+ Enduring/Original), and forces soft-delete 
--     workflows instead of accidental erasure of transactional records.
--
--   * pets (dependent profile records) -> ON DELETE CASCADE
--     Impact: Controlled — Automatically removes non-transactional pet 
--     profiles only if no service_bookings exist (blocked by RESTRICT otherwise).
-- ============================================================================

-- 1. Set Primary Keys
ALTER TABLE clients 
ADD PRIMARY KEY (client_id);

ALTER TABLE pets 
ADD PRIMARY KEY (pet_id);

ALTER TABLE service_bookings 
ADD PRIMARY KEY (booking_id);

-- 2. Link pets to clients
ALTER TABLE pets
ADD CONSTRAINT fk_pets_client
FOREIGN KEY (client_id) 
REFERENCES clients (client_id)
ON DELETE CASCADE;

-- 3. Link service_bookings to clients and pets (High Auditability)
ALTER TABLE service_bookings
ADD CONSTRAINT fk_bookings_client
FOREIGN KEY (client_id) 
REFERENCES clients (client_id)
ON DELETE RESTRICT;

ALTER TABLE service_bookings
ADD CONSTRAINT fk_bookings_pet
FOREIGN KEY (pet_id) 
REFERENCES pets (pet_id)
ON DELETE RESTRICT;





































