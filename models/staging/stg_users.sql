-- stg_users: light cleaning of raw signup/channel data
CREATE TABLE stg_users AS
SELECT
    CAST(user_id AS INTEGER)      AS user_id,
    datetime(signup_date)          AS signup_date,
    date(signup_date, 'start of month') AS signup_month,
    TRIM(channel)                  AS channel,
    CAST(cac_usd AS REAL)          AS cac_usd
FROM raw_users;
