-- dim_users: one row per user, the "who" dimension for the star schema
CREATE TABLE dim_users AS
SELECT
    u.user_id,
    u.signup_date,
    u.signup_month,
    u.channel,
    u.cac_usd,
    COALESCE(f.activated, 0)     AS is_activated,
    COALESCE(f.subscribed, 0)    AS is_subscribed,
    COALESCE(f.retained_1mo, 0)  AS is_retained_1mo
FROM stg_users u
LEFT JOIN int_user_funnel f ON f.user_id = u.user_id;
