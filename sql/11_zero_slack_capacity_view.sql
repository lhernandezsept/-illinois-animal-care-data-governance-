CREATE TABLE IF NOT EXISTS ops_zero_slack_capacity (
    capacity_id VARCHAR(20) PRIMARY KEY,
    service_date DATE NOT NULL,
    shift_window VARCHAR(10) NOT NULL,
    receiving_zone VARCHAR(50) NOT NULL,
    donor_zone VARCHAR(50) NOT NULL,
    flex_staff_id VARCHAR(20) NOT NULL,
    utilization_pct NUMERIC(5,1) NOT NULL,
    flex_strategy VARCHAR(40) NOT NULL,
    burst_duration_mins INT NOT NULL,
    upstream_pacing_applied VARCHAR(5) NOT NULL,
    backlog_cleared_units INT DEFAULT 0,
    overtime_avoided_usd NUMERIC(10,2) DEFAULT 0.00,
    governance_status VARCHAR(25) NOT NULL
);

CREATE OR REPLACE VIEW vw_zero_slack_capacity_filter AS
SELECT
    capacity_id,
    service_date,
    shift_window,
    receiving_zone,
    donor_zone,
    flex_staff_id,
    utilization_pct,
    flex_strategy,
    burst_duration_mins,
    upstream_pacing_applied,
    backlog_cleared_units,
    overtime_avoided_usd,
    CASE
        WHEN utilization_pct >= 95.0 THEN 'HIGH_UTILIZATION_ZERO_SLACK'
        ELSE 'BALANCED_MICRO_BURST'
    END AS capacity_filter_bucket,
    governance_status
FROM ops_zero_slack_capacity
ORDER BY utilization_pct DESC, overtime_avoided_usd DESC;
