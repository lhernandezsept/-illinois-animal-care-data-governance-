-- ============================================================================
-- 06. Service Billings Table DDL & Annual Financial Summary View
-- Governance Scope: PCI-DSS Scope Minimization, Chicago 10.25% Tax Rules,
--                   and 4-Layer RBAC/RLS Financial Isolation
-- ============================================================================

CREATE TABLE IF NOT EXISTS service_billings (
    invoice_id VARCHAR(16) PRIMARY KEY,
    client_id VARCHAR(12) NOT NULL REFERENCES clients(client_id) ON DELETE RESTRICT,
    pet_id VARCHAR(12) NOT NULL REFERENCES pets(pet_id) ON DELETE RESTRICT,
    service_date DATE NOT NULL,
    billing_month CHAR(7) NOT NULL,
    service_type VARCHAR(35) NOT NULL,
    enclosure_tier VARCHAR(20) NOT NULL,
    service_units INTEGER NOT NULL CHECK (service_units >= 1),
    base_unit_rate DECIMAL(8,2) NOT NULL CHECK (base_unit_rate >= 0),
    holiday_surcharge DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    med_care_addon DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    nutrition_topper_addon DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    subtotal_usd DECIMAL(10,2) NOT NULL CHECK (subtotal_usd >= 0),
    il_tax_usd DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    total_billed_usd DECIMAL(10,2) NOT NULL,
    net_collected_usd DECIMAL(10,2) NOT NULL CHECK (net_collected_usd >= 0),
    payment_status VARCHAR(15) NOT NULL CHECK (payment_status IN ('Paid', 'Pending', 'Refunded', 'Voided')),
    payment_method VARCHAR(20) NOT NULL,
    processor_ref_token VARCHAR(20) NOT NULL CHECK (processor_ref_token ~ '^TXN-[A-F0-9]{10}$'),
    CONSTRAINT chk_bil_arithmetic CHECK (ROUND(subtotal_usd + il_tax_usd, 2) = total_billed_usd),
    CONSTRAINT chk_bil_net_collected CHECK (
        (payment_status = 'Paid' AND net_collected_usd = total_billed_usd) OR
        (payment_status <> 'Paid' AND net_collected_usd = 0.00)
    )
);

-- Layer 4 Financial & Seasonality Summary View (store_manager)
DROP VIEW IF EXISTS vw_annual_revenue_summary;

CREATE VIEW vw_annual_revenue_summary AS
SELECT 
    sb.billing_month,
    sb.service_type,
    CASE 
        WHEN p.weight_lbs <= 25 THEN 'Small (<= 25 lbs)'
        WHEN p.weight_lbs <= 60 THEN 'Medium (26-60 lbs)'
        ELSE 'Large (> 60 lbs)'
    END AS weight_tier,
    COUNT(sb.invoice_id) AS total_invoices,
    COUNT(CASE WHEN sb.payment_status = 'Paid' THEN 1 END) AS paid_invoices,
    SUM(sb.service_units) AS total_service_units,
    SUM(sb.holiday_surcharge) AS holiday_surcharge_revenue_usd,
    SUM(sb.med_care_addon + sb.nutrition_topper_addon) AS care_and_topper_revenue_usd,
    SUM(sb.il_tax_usd) AS chicago_tax_collected_usd,
    SUM(sb.net_collected_usd) AS net_collected_revenue_usd
FROM service_billings sb
JOIN pets p ON sb.pet_id = p.pet_id
GROUP BY sb.billing_month, sb.service_type, weight_tier
ORDER BY sb.billing_month ASC, net_collected_revenue_usd DESC;

GRANT SELECT ON vw_annual_revenue_summary TO store_manager;
