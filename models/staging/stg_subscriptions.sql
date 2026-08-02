-- stg_subscriptions: light cleaning of raw billing data
CREATE TABLE stg_subscriptions AS
SELECT
    CAST(subscription_id AS INTEGER) AS subscription_id,
    CAST(user_id AS INTEGER)         AS user_id,
    TRIM(plan)                       AS plan,
    CAST(mrr_usd AS REAL)            AS mrr_usd,
    datetime(start_date)             AS start_date,
    NULLIF(datetime(end_date), '')   AS end_date,
    TRIM(status)                     AS status
FROM raw_subscriptions;
