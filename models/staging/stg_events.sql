-- stg_events: light cleaning of raw event stream
CREATE TABLE stg_events AS
SELECT
    CAST(event_id AS INTEGER)  AS event_id,
    CAST(user_id AS INTEGER)   AS user_id,
    LOWER(TRIM(event_name))    AS event_name,
    datetime(event_timestamp)  AS event_timestamp,
    date(event_timestamp)      AS event_date,
    NULLIF(TRIM(feature_name), '') AS feature_name
FROM raw_events;
