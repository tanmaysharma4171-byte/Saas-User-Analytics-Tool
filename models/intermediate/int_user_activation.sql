-- int_user_activation: first "feature_used" event per user, and whether
-- it happened within 7 days of signup (our activation definition)
CREATE TABLE int_user_activation AS
SELECT
    u.user_id,
    u.signup_date,
    MIN(e.event_timestamp) AS first_feature_used_at,
    CASE
        WHEN MIN(e.event_timestamp) IS NOT NULL
             AND julianday(MIN(e.event_timestamp)) - julianday(u.signup_date) <= 7
        THEN 1 ELSE 0
    END AS is_activated
FROM stg_users u
LEFT JOIN stg_events e
    ON e.user_id = u.user_id AND e.event_name = 'feature_used'
GROUP BY u.user_id, u.signup_date;
