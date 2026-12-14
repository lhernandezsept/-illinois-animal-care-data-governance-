-- CHISPA360 Daily Pet Transport Route Optimization & Driver Dispatch Schema (2026)
-- Anchored at Portage Park Facility Depot (Chicago, IL 60641)

CREATE TABLE IF NOT EXISTS transport_route_manifests (
    manifest_id VARCHAR(25) PRIMARY KEY,
    service_date DATE NOT NULL,
    driver_staff_id VARCHAR(25) NOT NULL,
    vehicle_id VARCHAR(20) NOT NULL,
    shift_window VARCHAR(20) NOT NULL CHECK (shift_window IN ('AM_PICKUP', 'PM_DROPOFF')),
    route_status VARCHAR(20) NOT NULL CHECK (route_status IN ('LOCKED', 'IN_TRANSIT', 'COMPLETED')),
    depot_name VARCHAR(100) NOT NULL DEFAULT 'Portage Park Facility (4800 W Irving Park Rd)',
    total_est_miles DECIMAL(6, 2) NOT NULL,
    total_est_minutes INTEGER NOT NULL,
    locked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS transport_route_stops (
    stop_id VARCHAR(25) PRIMARY KEY,
    manifest_id VARCHAR(25) NOT NULL REFERENCES transport_route_manifests(manifest_id) ON DELETE RESTRICT,
    booking_id VARCHAR(25) NOT NULL,
    pet_id VARCHAR(25) NOT NULL,
    stop_sequence INTEGER NOT NULL CHECK (stop_sequence >= 1),
    stop_type VARCHAR(20) NOT NULL CHECK (stop_type IN ('PICKUP', 'FACILITY_DEPOT', 'DROPOFF')),
    neighborhood VARCHAR(50) NOT NULL,
    street_address VARCHAR(150) NOT NULL,
    zip_code VARCHAR(10) NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    species_crate_type VARCHAR(30) NOT NULL,
    handling_flag VARCHAR(100),
    scheduled_eta VARCHAR(20) NOT NULL,
    actual_completed_at TIMESTAMPTZ,
    cabin_temp_f INTEGER DEFAULT 69,
    UNIQUE (manifest_id, stop_sequence)
);

-- Layer 4 Driver Dispatch View (Enforces sequential stop locking)
CREATE OR REPLACE VIEW vw_driver_locked_manifest AS
SELECT
    m.manifest_id,
    m.service_date,
    m.driver_staff_id,
    m.vehicle_id,
    m.shift_window,
    m.route_status,
    s.stop_sequence,
    s.stop_type,
    s.pet_id,
    s.neighborhood,
    s.street_address,
    s.zip_code,
    s.species_crate_type,
    s.handling_flag,
    s.scheduled_eta,
    s.actual_completed_at,
    CASE WHEN s.actual_completed_at IS NOT NULL THEN 'COMPLETED' ELSE 'LOCKED_NEXT' END AS stop_state
FROM transport_route_manifests m
JOIN transport_route_stops s ON m.manifest_id = s.manifest_id
ORDER BY m.manifest_id, s.stop_sequence;
