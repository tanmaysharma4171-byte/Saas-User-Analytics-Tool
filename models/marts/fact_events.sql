-- fact_events: the event-grain fact table, one row per raw event,
-- denormalized with channel/signup_date for easy slicing in BI tools
CREATE TABLE fact_events AS
SELECT
    e.event_id,
    e.user_id,
    e.event_name,
    e.event_timestamp,
    e.event_date,
    e.feature_name,
    u.channel,
    u.signup_month
FROM stg_events e
JOIN stg_users u ON u.user_id = e.user_id;
