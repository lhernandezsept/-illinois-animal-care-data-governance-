CREATE TABLE IF NOT EXISTS service_checkout_board (
    checkout_id VARCHAR(20) PRIMARY KEY,
    service_date DATE NOT NULL,
    pet_id VARCHAR(20) NOT NULL,
    pet_name VARCHAR(50) NOT NULL,
    booking_id VARCHAR(20) NOT NULL,
    current_location VARCHAR(60) NOT NULL,
    assigned_staff_id VARCHAR(20) NOT NULL,
    assigned_staff_name VARCHAR(50) NOT NULL,
    belongings_meds_status VARCHAR(100) NOT NULL,
    billing_credit_gate VARCHAR(80) NOT NULL,
    pickup_release_mode VARCHAR(80) NOT NULL,
    sanitation_reset_status VARCHAR(50) NOT NULL,
    checkout_status VARCHAR(15) CHECK (checkout_status IN ('GREEN', 'YELLOW', 'RED', 'RELEASED')),
    front_desk_script TEXT NOT NULL
);

CREATE OR REPLACE VIEW vw_service_checkout_readiness AS
SELECT
    checkout_id,
    service_date,
    pet_id,
    pet_name,
    booking_id,
    current_location,
    assigned_staff_id,
    assigned_staff_name,
    belongings_meds_status,
    billing_credit_gate,
    pickup_release_mode,
    sanitation_reset_status,
    checkout_status,
    CASE
        WHEN checkout_status = 'RELEASED' THEN 'COMPLETED_HANDOFF'
        WHEN checkout_status = 'RED' THEN 'BLOCKED_HOLD_REQUIRED'
        WHEN checkout_status = 'YELLOW' THEN 'PACING_OR_PREP_ACTIVE'
        ELSE 'CLEARED_FOR_RELEASE'
    END AS front_desk_gate,
    front_desk_script
FROM service_checkout_board
ORDER BY
    CASE checkout_status
        WHEN 'RED' THEN 1
        WHEN 'YELLOW' THEN 2
        WHEN 'GREEN' THEN 3
        ELSE 4
    END,
    checkout_id;
