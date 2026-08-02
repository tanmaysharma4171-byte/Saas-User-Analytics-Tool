-- int_user_funnel: one row per user with 1/0 flags for each funnel stage.
-- Stage order: signed_up -> activated -> subscribed -> retained_1mo
CREATE TABLE int_user_funnel AS
SELECT
    u.user_id,
    u.channel,
    u.signup_date,
    u.signup_month,
    1 AS signed_up,
    a.is_activated AS activated,
    CASE WHEN s.subscription_id IS NOT NULL THEN 1 ELSE 0 END AS subscribed,
    CASE
        WHEN s.subscription_id IS NOT NULL
             AND (s.status = 'active' OR julianday(s.end_date) - julianday(s.start_date) >= 30)
        THEN 1 ELSE 0
    END AS retained_1mo
FROM stg_users u
LEFT JOIN int_user_activation a ON a.user_id = u.user_id
LEFT JOIN stg_subscriptions s ON s.user_id = u.user_id;
