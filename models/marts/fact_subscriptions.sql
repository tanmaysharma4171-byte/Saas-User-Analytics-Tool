-- fact_subscriptions: the billing-grain fact table, one row per subscription,
-- denormalized with channel/CAC for LTV vs CAC analysis
CREATE TABLE fact_subscriptions AS
SELECT
    s.subscription_id,
    s.user_id,
    u.channel,
    u.cac_usd,
    s.plan,
    s.mrr_usd,
    s.start_date,
    s.end_date,
    s.status,
    CASE
        WHEN s.end_date IS NOT NULL
        THEN ROUND((julianday(s.end_date) - julianday(s.start_date)) / 30.0, 2)
        ELSE ROUND((julianday('2026-04-01') - julianday(s.start_date)) / 30.0, 2)
    END AS months_active,
    -- simple LTV = MRR * months active (revenue realized so far)
    ROUND(
        s.mrr_usd * CASE
            WHEN s.end_date IS NOT NULL
            THEN (julianday(s.end_date) - julianday(s.start_date)) / 30.0
            ELSE (julianday('2026-04-01') - julianday(s.start_date)) / 30.0
        END, 2
    ) AS ltv_usd
FROM stg_subscriptions s
JOIN stg_users u ON u.user_id = s.user_id;
