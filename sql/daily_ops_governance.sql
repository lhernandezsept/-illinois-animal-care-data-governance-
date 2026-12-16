CREATE TABLE IF NOT EXISTS daily_ops_log (
    log_id VARCHAR(20) PRIMARY KEY,
    service_date DATE NOT NULL,
    shift_window VARCHAR(10) NOT NULL,
    facility_zone VARCHAR(50) NOT NULL,
    service_type VARCHAR(30) NOT NULL,
    booking_id VARCHAR(20),
    pet_id VARCHAR(20),
    invoice_id VARCHAR(30),
    status VARCHAR(10) CHECK (status IN ('GREEN', 'YELLOW', 'RED')),
    ui_color_hex VARCHAR(10),
    blocker TEXT,
    owner VARCHAR(50),
    eta VARCHAR(30),
    customer_impact VARCHAR(5),
    units_produced INT NOT NULL,
    first_pass_units INT NOT NULL,
    rework_mins INT DEFAULT 0,
    copq_usd NUMERIC(10,2) DEFAULT 0.00
);

CREATE OR REPLACE VIEW vw_daily_ops_financial_impact AS
SELECT
    o.log_id,
    o.service_date,
    o.shift_window,
    o.facility_zone,
    o.service_type,
    o.booking_id,
    o.pet_id,
    p.pet_name,
    o.invoice_id,
    o.status,
    o.ui_color_hex,
    ROUND((o.first_pass_units::NUMERIC / NULLIF(o.units_produced, 0)) * 100, 1) AS fpy_pct,
    o.rework_mins,
    o.copq_usd,
    b.total_billed_usd,
    b.net_collected_usd,
    (COALESCE(b.net_collected_usd, 0) - o.copq_usd) AS net_margin_after_copq_usd,
    o.blocker,
    o.owner,
    o.eta
FROM daily_ops_log o
LEFT JOIN portfolio_pets p ON o.pet_id = p.pet_id
LEFT JOIN portfolio_service_billings b ON o.invoice_id = b.invoice_id;
