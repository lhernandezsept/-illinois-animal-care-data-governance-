CREATE TABLE IF NOT EXISTS ops_fpy_bottlenecks (
    metric_id VARCHAR(20) PRIMARY KEY,
    service_date DATE NOT NULL,
    shift_window VARCHAR(10) NOT NULL,
    facility_zone VARCHAR(50) NOT NULL,
    workflow_stage VARCHAR(60) NOT NULL,
    booking_id VARCHAR(20),
    assigned_staff_id VARCHAR(20),
    units_inspected INT NOT NULL,
    first_pass_units INT NOT NULL,
    fpy_pct NUMERIC(5,1) NOT NULL,
    is_bottleneck BOOLEAN NOT NULL,
    bottleneck_type VARCHAR(40) NOT NULL,
    queue_delay_mins INT DEFAULT 0,
    rework_mins INT DEFAULT 0,
    copq_usd NUMERIC(10,2) DEFAULT 0.00,
    resolution_action TEXT,
    governance_tier VARCHAR(10) CHECK (governance_tier IN ('GREEN', 'YELLOW', 'RED'))
);

-- Filter-ready view isolating active bottlenecks and sub-90% FPY workflows
CREATE OR REPLACE VIEW vw_fpy_and_bottleneck_filter AS
SELECT
    metric_id,
    service_date,
    shift_window,
    facility_zone,
    workflow_stage,
    booking_id,
    assigned_staff_id,
    units_inspected,
    first_pass_units,
    fpy_pct,
    is_bottleneck,
    bottleneck_type,
    queue_delay_mins,
    rework_mins,
    copq_usd,
    CASE
        WHEN fpy_pct < 85.0 OR governance_tier = 'RED' THEN 'CRITICAL_BOTTLENECK_CAPA'
        WHEN fpy_pct < 95.0 OR is_bottleneck = TRUE THEN 'WATCH_DONOR_FLEX'
        ELSE 'OPTIMAL_FIRST_PASS'
    END AS workflow_filter_bucket,
    resolution_action
FROM ops_fpy_bottlenecks
ORDER BY is_bottleneck DESC, fpy_pct ASC, queue_delay_mins DESC;
