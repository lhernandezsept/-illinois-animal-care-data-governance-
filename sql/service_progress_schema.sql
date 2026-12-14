-- CHISPA360 Live Pet Service Progress & Client Request Schema (2026)
-- Auditability Standard: ON DELETE RESTRICT preserves historical care & billing records

CREATE TABLE IF NOT EXISTS service_stage_templates (
    stage_template_id VARCHAR(20) PRIMARY KEY,
    service_type VARCHAR(20) NOT NULL CHECK (service_type IN ('DAYCARE', 'BOARDING', 'GROOMING', 'TRANSPORT')),
    step_order INTEGER NOT NULL CHECK (step_order BETWEEN 1 AND 5),
    stage_label VARCHAR(100) NOT NULL,
    completion_weight_pct INTEGER NOT NULL CHECK (completion_weight_pct BETWEEN 0 AND 100),
    allows_client_addons BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (service_type, step_order)
);

CREATE TABLE IF NOT EXISTS service_addons_catalog (
    addon_sku VARCHAR(30) PRIMARY KEY,
    addon_name VARCHAR(100) NOT NULL,
    applicable_services VARCHAR(100) NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price >= 0),
    max_allowed_step INTEGER NOT NULL CHECK (max_allowed_step BETWEEN 1 AND 5)
);

CREATE TABLE IF NOT EXISTS booking_progress_logs (
    progress_log_id VARCHAR(25) PRIMARY KEY,
    booking_id VARCHAR(25) NOT NULL,
    pet_id VARCHAR(25) NOT NULL,
    stage_template_id VARCHAR(20) NOT NULL REFERENCES service_stage_templates(stage_template_id) ON DELETE RESTRICT,
    stage_status VARCHAR(20) NOT NULL CHECK (stage_status IN ('PENDING', 'IN_PROGRESS', 'COMPLETED', 'SKIPPED')),
    completed_by_staff_id VARCHAR(25) NOT NULL,
    completed_at TIMESTAMPTZ,
    report_metrics_json JSONB,
    staff_care_note TEXT,
    media_url TEXT
);

CREATE TABLE IF NOT EXISTS client_live_requests (
    request_id VARCHAR(25) PRIMARY KEY,
    booking_id VARCHAR(25) NOT NULL,
    client_id VARCHAR(25) NOT NULL,
    pet_id VARCHAR(25) NOT NULL,
    request_type VARCHAR(25) NOT NULL CHECK (request_type IN ('PHOTO_UPDATE', 'ADD_ON_SERVICE', 'CARE_NOTE_UPDATE')),
    addon_sku VARCHAR(30) REFERENCES service_addons_catalog(addon_sku) ON DELETE RESTRICT,
    client_note_text TEXT,
    submitted_at_stage INTEGER NOT NULL CHECK (submitted_at_stage BETWEEN 1 AND 5),
    request_status VARCHAR(25) NOT NULL CHECK (request_status IN ('OPEN', 'APPROVED', 'FULFILLED', 'DECLINED_CUTOFF')),
    resolved_by_staff_id VARCHAR(25),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS service_billings (
    billing_id VARCHAR(25) PRIMARY KEY,
    booking_id VARCHAR(25) NOT NULL UNIQUE,
    client_id VARCHAR(25) NOT NULL,
    pet_id VARCHAR(25) NOT NULL,
    service_date DATE NOT NULL,
    service_type VARCHAR(20) NOT NULL,
    base_service_fee DECIMAL(10, 2) NOT NULL,
    addon_sku VARCHAR(30) REFERENCES service_addons_catalog(addon_sku) ON DELETE RESTRICT,
    addon_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    tax_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    total_billed DECIMAL(10, 2) NOT NULL,
    billing_status VARCHAR(30) NOT NULL
);

CREATE OR REPLACE VIEW vw_pet_active_progress AS
SELECT
    b.booking_id,
    b.pet_id,
    b.service_type,
    COALESCE(MAX(t.step_order) FILTER (WHERE l.stage_status IN ('COMPLETED', 'IN_PROGRESS')), 1) AS current_step,
    COALESCE(MAX(t.completion_weight_pct) FILTER (WHERE l.stage_status = 'COMPLETED'), 0) AS progress_pct,
    COUNT(r.request_id) FILTER (WHERE r.request_status = 'OPEN') AS open_request_count,
    b.total_billed,
    b.billing_status
FROM service_billings b
LEFT JOIN booking_progress_logs l ON b.booking_id = l.booking_id
LEFT JOIN service_stage_templates t ON l.stage_template_id = t.stage_template_id
LEFT JOIN client_live_requests r ON b.booking_id = r.booking_id
GROUP BY b.booking_id, b.pet_id, b.service_type, b.total_billed, b.billing_status;
