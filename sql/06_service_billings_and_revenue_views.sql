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

-- ============================================================================
-- Layer 4 Multi-Pet Household LTV & Year 2 Loyalty View (store_manager)
-- Purpose: Identifies households booking > 1 distinct pet and quantifies
--          shared-run family boarding discount eligibility for Year 2 planning.
-- ============================================================================
DROP VIEW IF EXISTS vw_multi_pet_households;

CREATE VIEW vw_multi_pet_households AS
WITH household_agg AS (
    SELECT 
        sb.client_id,
        COUNT(DISTINCT sb.pet_id) AS distinct_pets_booked,
        STRING_AGG(DISTINCT sb.pet_id, ', ' ORDER BY sb.pet_id) AS pet_ids,
        COUNT(sb.invoice_id) AS total_invoices,
        SUM(sb.service_units) AS total_service_units,
        SUM(CASE WHEN sb.service_type = 'Overnight Boarding' THEN sb.net_collected_usd ELSE 0 END) AS boarding_spend_usd,
        SUM(sb.net_collected_usd) AS total_net_spend_usd
    FROM service_billings sb
    WHERE sb.payment_status = 'Paid'
    GROUP BY sb.client_id
    HAVING COUNT(DISTINCT sb.pet_id) > 1
),
same_day_stays AS (
    SELECT 
        client_id,
        COUNT(*) AS concurrent_multi_pet_dates
    FROM (
        SELECT client_id, service_date
        FROM service_billings
        WHERE payment_status = 'Paid'
        GROUP BY client_id, service_date
        HAVING COUNT(DISTINCT pet_id) > 1
    ) sub
    GROUP BY client_id
)
SELECT 
    h.client_id,
    c.first_name || ' ' || c.last_name AS client_name,
    c.newsletter_opt_in,
    h.distinct_pets_booked,
    h.pet_ids,
    h.total_invoices,
    h.total_service_units,
    COALESCE(s.concurrent_multi_pet_dates, 0) AS concurrent_multi_pet_dates,
    h.boarding_spend_usd,
    h.total_net_spend_usd,
    CASE 
        WHEN h.distinct_pets_booked >= 4 THEN 'Commercial / Rescue B2B Partner (Excluded from Retail Loyalty)'
        WHEN h.total_net_spend_usd >= 4500 OR h.distinct_pets_booked = 3 THEN 'Platinum Family Tier (10% 2nd+ Pet Boarding + Go-Home Fresh Wash)'
        ELSE 'Gold Residential Family Tier (5% 2nd-Pet Shared-Run + 1-on-1 Enrichment Walk)'
    END AS year_2_loyalty_tier,
    ROUND(
        CASE 
            WHEN h.distinct_pets_booked >= 4 THEN 0.00
            WHEN h.total_net_spend_usd >= 4500 OR h.distinct_pets_booked = 3 THEN (h.boarding_spend_usd * 0.10) + (h.distinct_pets_booked * 11.50 * 2)
            ELSE (h.boarding_spend_usd * 0.05) + (h.distinct_pets_booked * 7.50 * 2)
        END, 2
    ) AS est_annual_hybrid_perk_cost_usd
FROM household_agg h
JOIN clients c ON h.client_id = c.client_id
LEFT JOIN same_day_stays s ON h.client_id = s.client_id
WHERE c.archived_at IS NULL
ORDER BY h.total_net_spend_usd DESC;

GRANT SELECT ON vw_multi_pet_households TO store_manager;
