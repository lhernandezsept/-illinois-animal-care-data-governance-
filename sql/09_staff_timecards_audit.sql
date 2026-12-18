CREATE TABLE IF NOT EXISTS staff_timecards (
    timecard_id VARCHAR(20) PRIMARY KEY,
    staff_id VARCHAR(20) NOT NULL,
    staff_role VARCHAR(50) NOT NULL,
    service_date DATE NOT NULL,
    assigned_zone VARCHAR(60) NOT NULL,
    scheduled_start TIME NOT NULL,
    scheduled_end TIME NOT NULL,
    actual_clock_in TIME NOT NULL,
    actual_clock_out TIME,
    meal_break_mins INT DEFAULT 30 CHECK (meal_break_mins >= 20),
    total_paid_hours NUMERIC(5,2) NOT NULL,
    variance_mins INT DEFAULT 0,
    attendance_status VARCHAR(25) CHECK (attendance_status IN ('VERIFIED_ON_TIME', 'FLAG_LATE_ARRIVAL', 'FLAG_UNAPPROVED_OT', 'MISSING_PUNCH')),
    supervisor_verified_by VARCHAR(50),
    audit_notes TEXT
);

-- Cross-checks scheduled floor_shift_roster assignments against actual timecard punches
CREATE OR REPLACE VIEW vw_staff_attendance_compliance AS
SELECT
    r.service_date,
    r.zone_name,
    r.assigned_staff_id,
    t.staff_role,
    COUNT(r.pet_id) AS assigned_pets_count,
    t.scheduled_start,
    t.actual_clock_in,
    t.actual_clock_out,
    t.meal_break_mins,
    t.total_paid_hours,
    t.variance_mins,
    t.attendance_status,
    CASE
        WHEN t.timecard_id IS NULL THEN 'CRITICAL_UNVERIFIED_SHIFT'
        WHEN t.meal_break_mins < 20 AND t.total_paid_hours >= 7.5 THEN 'IL_MEAL_BREAK_VIOLATION'
        WHEN t.attendance_status <> 'VERIFIED_ON_TIME' THEN 'MANAGER_REVIEW_REQUIRED'
        ELSE 'COMPLIANT'
    END AS labor_governance_gate,
    t.supervisor_verified_by
FROM floor_shift_roster r
LEFT JOIN staff_timecards t
    ON r.assigned_staff_id = t.staff_id
    AND r.service_date = t.service_date
GROUP BY
    r.service_date, r.zone_name, r.assigned_staff_id, t.staff_role,
    t.timecard_id, t.scheduled_start, t.actual_clock_in, t.actual_clock_out,
    t.meal_break_mins, t.total_paid_hours, t.variance_mins,
    t.attendance_status, t.supervisor_verified_by;
