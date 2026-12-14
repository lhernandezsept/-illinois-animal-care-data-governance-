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

-- Trigger Function: Enforce sequential stop lock & auto-stamp route start/finish times
CREATE OR REPLACE FUNCTION fn_enforce_stop_sequence_and_telemetry()
RETURNS TRIGGER AS $$
DECLARE
    v_incomplete_prior INTEGER;
    v_max_seq INTEGER;
    v_exec_order INTEGER;
BEGIN
    IF OLD.actual_completed_at IS NULL AND NEW.actual_completed_at IS NOT NULL THEN
        SELECT COUNT(*) INTO v_incomplete_prior
        FROM transport_route_stops
        WHERE manifest_id = NEW.manifest_id
          AND stop_sequence < NEW.stop_sequence
          AND actual_completed_at IS NULL;

        IF v_incomplete_prior > 0 THEN
            RAISE EXCEPTION 'Sequence Lock Violation: Cannot complete Stop % on manifest % while % prior stop(s) remain incomplete.',
                NEW.stop_sequence, NEW.manifest_id, v_incomplete_prior;
        END IF;

        SELECT COALESCE(MAX(actual_execution_order), 0) + 1 INTO v_exec_order
        FROM transport_route_stops
        WHERE manifest_id = NEW.manifest_id;
        NEW.actual_execution_order := v_exec_order;

        SELECT MAX(stop_sequence) INTO v_max_seq
        FROM transport_route_stops
        WHERE manifest_id = NEW.manifest_id;

        IF NEW.stop_sequence = 1 THEN
            UPDATE transport_route_manifests
            SET route_started_at = COALESCE(route_started_at, NEW.actual_completed_at),
                route_status = 'IN_TRANSIT'
            WHERE manifest_id = NEW.manifest_id;
        END IF;

        IF NEW.stop_sequence = v_max_seq THEN
            UPDATE transport_route_manifests
            SET route_finished_at = NEW.actual_completed_at,
                route_status = 'COMPLETED'
            WHERE manifest_id = NEW.manifest_id;
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_enforce_stop_sequence_and_telemetry ON transport_route_stops;

CREATE TRIGGER trg_enforce_stop_sequence_and_telemetry
BEFORE UPDATE OF actual_completed_at ON transport_route_stops
FOR EACH ROW
EXECUTE FUNCTION fn_enforce_stop_sequence_and_telemetry();

-- Supervisor Sequence Override Audit Table (Layer 4 Exception Governance)
CREATE TABLE IF NOT EXISTS transport_sequence_overrides (
    override_id VARCHAR(25) PRIMARY KEY,
    manifest_id VARCHAR(25) NOT NULL REFERENCES transport_route_manifests(manifest_id) ON DELETE RESTRICT,
    bypassed_stop_sequence INTEGER NOT NULL CHECK (bypassed_stop_sequence >= 1),
    executed_stop_sequence INTEGER NOT NULL CHECK (executed_stop_sequence >= 1),
    reason_code VARCHAR(30) NOT NULL CHECK (
        reason_code IN ('TRAFFIC_CLOSURE', 'CLIENT_NO_ANSWER', 'PET_MEDICAL_PRIORITY', 'WEATHER_DETOUR')
    ),
    approved_by_staff_id VARCHAR(25) NOT NULL,
    audit_notes VARCHAR(250),
    approved_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION fn_enforce_stop_sequence_and_telemetry()
RETURNS TRIGGER AS $$
DECLARE
    v_incomplete_prior INTEGER;
    v_override_count INTEGER;
    v_max_seq INTEGER;
    v_exec_order INTEGER;
BEGIN
    IF OLD.actual_completed_at IS NULL AND NEW.actual_completed_at IS NOT NULL THEN
        SELECT COUNT(*) INTO v_incomplete_prior
        FROM transport_route_stops
        WHERE manifest_id = NEW.manifest_id
          AND stop_sequence < NEW.stop_sequence
          AND actual_completed_at IS NULL;

        IF v_incomplete_prior > 0 THEN
            SELECT COUNT(*) INTO v_override_count
            FROM transport_sequence_overrides
            WHERE manifest_id = NEW.manifest_id
              AND executed_stop_sequence = NEW.stop_sequence;

            IF v_override_count = 0 THEN
                RAISE EXCEPTION 'Sequence Lock Violation: Stop % on manifest % requires a supervisor record in transport_sequence_overrides before bypassing % prior stop(s).',
                    NEW.stop_sequence, NEW.manifest_id, v_incomplete_prior;
            END IF;

            UPDATE transport_route_manifests
            SET sequence_adherence_mode = 'OUT_OF_ORDER'
            WHERE manifest_id = NEW.manifest_id;
        END IF;

        SELECT COALESCE(MAX(actual_execution_order), 0) + 1 INTO v_exec_order
        FROM transport_route_stops
        WHERE manifest_id = NEW.manifest_id;
        NEW.actual_execution_order := v_exec_order;

        SELECT MAX(stop_sequence) INTO v_max_seq
        FROM transport_route_stops
        WHERE manifest_id = NEW.manifest_id;

        IF v_exec_order = 1 THEN
            UPDATE transport_route_manifests
            SET route_started_at = COALESCE(route_started_at, NEW.actual_completed_at),
                route_status = 'IN_TRANSIT'
            WHERE manifest_id = NEW.manifest_id;
        END IF;

        IF v_exec_order = v_max_seq THEN
            UPDATE transport_route_manifests
            SET route_finished_at = NEW.actual_completed_at,
                route_status = 'COMPLETED'
            WHERE manifest_id = NEW.manifest_id;
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
