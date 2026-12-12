-- ============================================================================
-- File: 05_facility_play_blocks.sql
-- Project: Automated Data Quality & Governance Pipeline for Pet Care Operations
-- Purpose: Create and populate the 4th relational table (facility_play_blocks)
--          to map block_slot_id values to day-of-week designated play areas.
-- ============================================================================

CREATE TABLE IF NOT EXISTS facility_play_blocks (
    block_slot_id TEXT PRIMARY KEY,
    service_date DATE NOT NULL,
    day_of_week TEXT NOT NULL,
    time_window TEXT NOT NULL,
    designated_play_area TEXT NOT NULL,
    max_pet_capacity INT NOT NULL CHECK (max_pet_capacity > 0)
);

INSERT INTO facility_play_blocks (
    block_slot_id,
    service_date,
    day_of_week,
    time_window,
    designated_play_area,
    max_pet_capacity
)
SELECT DISTINCT ON (sb.block_slot_id)
    sb.block_slot_id,
    TO_DATE(SPLIT_PART(sb.block_slot_id, '-', 1), 'YYYYMMDD') AS service_date,
    TRIM(TO_CHAR(TO_DATE(SPLIT_PART(sb.block_slot_id, '-', 1), 'YYYYMMDD'), 'Day')) AS day_of_week,
    RIGHT(sb.block_slot_id, 4) AS time_window,
    CASE 
        WHEN sb.block_slot_id LIKE '%RUN-SM%' THEN 'Yard A - Small & Senior Play'
        WHEN EXTRACT(DOW FROM TO_DATE(SPLIT_PART(sb.block_slot_id, '-', 1), 'YYYYMMDD')) IN (1, 3, 5) 
            THEN 'Yard B - Supervised Social Group'
        WHEN EXTRACT(DOW FROM TO_DATE(SPLIT_PART(sb.block_slot_id, '-', 1), 'YYYYMMDD')) IN (2, 4) 
            THEN 'Yard C - High-Energy Agility Play'
        ELSE 'Yard D - Weekend Enrichment & Solo Runs'
    END AS designated_play_area,
    CASE 
        WHEN sb.block_slot_id LIKE '%RUN-SM%' THEN 8
        ELSE 12
    END AS max_pet_capacity
FROM service_bookings sb
WHERE sb.block_slot_id IS NOT NULL
ON CONFLICT (block_slot_id) DO NOTHING;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_bookings_play_block'
    ) THEN
        ALTER TABLE service_bookings
        ADD CONSTRAINT fk_bookings_play_block
        FOREIGN KEY (block_slot_id)
        REFERENCES facility_play_blocks (block_slot_id)
        ON DELETE RESTRICT;
    END IF;
END $$;
