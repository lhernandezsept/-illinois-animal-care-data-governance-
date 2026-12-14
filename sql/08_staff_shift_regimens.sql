-- CHISPA360 Staff Task, Sanitation Regimen & Manager Oversight Schema (2026)
-- Enforces Illinois 8 Ill. Adm. Code § 25.120 biosecurity & shift handoff accountability

CREATE TABLE IF NOT EXISTS staff_shift_regimens (
    item_id VARCHAR(25) PRIMARY KEY,
    service_date DATE NOT NULL DEFAULT CURRENT_DATE,
    shift_block VARCHAR(20) NOT NULL CHECK (shift_block IN ('AM_OPEN', 'MID_ROTATION', 'PM_CLOSE')),
    item_type VARCHAR(20) NOT NULL CHECK (item_type IN ('SANITATION', 'ALERT', 'TASK')),
    facility_zone VARCHAR(50) NOT NULL,
    assigned_staff_id VARCHAR(25) NOT NULL,
    assigned_by_manager_id VARCHAR(25) NOT NULL,
    pet_id VARCHAR(25),
    regimen_description VARCHAR(250) NOT NULL,
    item_status VARCHAR(20) NOT NULL DEFAULT 'PENDING' CHECK (item_status IN ('PENDING', 'COMPLETED', 'ESCALATED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    verified_at TIMESTAMPTZ,
    CHECK (
        (item_status = 'COMPLETED' AND verified_at IS NOT NULL)
        OR (item_status <> 'COMPLETED' AND verified_at IS NULL)
    )
);

-- Manager Oversight View: Live Shift Completion & Biosecurity Compliance Progress
CREATE OR REPLACE VIEW vw_manager_shift_compliance AS
SELECT
    service_date,
    shift_block,
    facility_zone,
    assigned_staff_id,
    COUNT(*) AS total_assigned_items,
    COUNT(*) FILTER (WHERE item_status = 'COMPLETED') AS completed_items,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE item_status = 'COMPLETED') / NULLIF(COUNT(*), 0), 1
    ) AS completion_pct,
    COUNT(*) FILTER (WHERE item_type = 'SANITATION' AND item_status = 'COMPLETED') AS sanitation_completed,
    COUNT(*) FILTER (WHERE item_type = 'SANITATION') AS sanitation_total,
    COUNT(*) FILTER (WHERE item_type = 'ALERT' AND item_status <> 'COMPLETED') AS open_urgent_alerts
FROM staff_shift_regimens
GROUP BY service_date, shift_block, facility_zone, assigned_staff_id
ORDER BY service_date DESC, facility_zone, assigned_staff_id;
