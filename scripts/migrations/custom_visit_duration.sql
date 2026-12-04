ALTER TABLE trip_pois
    ADD COLUMN IF NOT EXISTS custom_visit_duration_minutes INTEGER;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'trip_pois_custom_visit_duration_range'
    ) THEN
        ALTER TABLE trip_pois
            ADD CONSTRAINT trip_pois_custom_visit_duration_range
            CHECK (
                custom_visit_duration_minutes IS NULL
                OR custom_visit_duration_minutes BETWEEN 5 AND 480
            );
    END IF;
END $$;

ALTER TABLE user_conversation_states
    ADD COLUMN IF NOT EXISTS pending_poi_id INTEGER;