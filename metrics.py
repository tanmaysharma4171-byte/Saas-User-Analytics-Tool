"""
metrics.py
Computes the five core KPI families from the mart layer:
  1. DAU/WAU/MAU
  2. Activation rate
  3. Funnel conversion (signup -> activated -> subscribed -> retained)
  4. Cohort retention (by signup month)
  5. Churn rate + MRR/ARR, and LTV vs CAC by channel

Writes:
  - metrics.json   (for the HTML dashboard)
  - exports/*.csv  (for a real BI tool: Power BI / Looker Studio / Tableau)
"""
import sqlite3
import json
import csv
import os

conn = sqlite3.connect("warehouse.db")
conn.row_factory = sqlite3.Row


def q(sql, params=()):
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


results = {}

# ---------- 1. DAU / WAU / MAU (as a daily time series) ----------
dau = q("""
    SELECT event_date AS date, COUNT(DISTINCT user_id) AS dau
    FROM fact_events
    GROUP BY event_date
    ORDER BY event_date
""")

# WAU/MAU computed per day as a trailing window over fact_events
wau_mau = q("""
    WITH days AS (SELECT DISTINCT event_date AS d FROM fact_events)
    SELECT
        d.d AS date,
        (SELECT COUNT(DISTINCT user_id) FROM fact_events
         WHERE event_date > date(d.d, '-6 days') AND event_date <= d.d) AS wau,
        (SELECT COUNT(DISTINCT user_id) FROM fact_events
         WHERE event_date > date(d.d, '-29 days') AND event_date <= d.d) AS mau
    FROM days d
    ORDER BY d.d
""")
dau_map = {r["date"]: r["dau"] for r in dau}
for r in wau_mau:
    r["dau"] = dau_map.get(r["date"], 0)
results["dau_wau_mau"] = wau_mau

# ---------- 2. Activation rate (overall + by channel) ----------
results["activation_rate_overall"] = q("""
    SELECT
        COUNT(*) AS signups,
        SUM(is_activated) AS activated,
        ROUND(1.0 * SUM(is_activated) / COUNT(*), 4) AS activation_rate
    FROM dim_users
""")[0]

results["activation_rate_by_channel"] = q("""
    SELECT
        channel,
        COUNT(*) AS signups,
        SUM(is_activated) AS activated,
        ROUND(1.0 * SUM(is_activated) / COUNT(*), 4) AS activation_rate
    FROM dim_users
    GROUP BY channel
    ORDER BY activation_rate DESC
""")

# ---------- 3. Funnel conversion ----------
results["funnel"] = q("""
    SELECT
        COUNT(*) AS signed_up,
        SUM(is_activated) AS activated,
        SUM(is_subscribed) AS subscribed,
        SUM(is_retained_1mo) AS retained_1mo
    FROM dim_users
""")[0]

results["funnel_by_channel"] = q("""
    SELECT
        channel,
        COUNT(*) AS signed_up,
        SUM(is_activated) AS activated,
        SUM(is_subscribed) AS subscribed,
        SUM(is_retained_1mo) AS retained_1mo
    FROM dim_users
    GROUP BY channel
    ORDER BY signed_up DESC
""")

# ---------- 4. Cohort retention (by signup month, active in later months) ----------
results["cohort_retention"] = q("""
    WITH cohorts AS (
        SELECT user_id, signup_month FROM dim_users
    ),
    activity_months AS (
        SELECT DISTINCT user_id, date(event_date, 'start of month') AS active_month
        FROM fact_events
    )
    SELECT
        c.signup_month,
        a.active_month,
        (CAST(strftime('%Y', a.active_month) AS INTEGER) - CAST(strftime('%Y', c.signup_month) AS INTEGER)) * 12
            + (CAST(strftime('%m', a.active_month) AS INTEGER) - CAST(strftime('%m', c.signup_month) AS INTEGER))
            AS month_index,
        COUNT(DISTINCT c.user_id) AS retained_users
    FROM cohorts c
    JOIN activity_months a ON a.user_id = c.user_id AND a.active_month >= c.signup_month
    GROUP BY c.signup_month, a.active_month
    ORDER BY c.signup_month, a.active_month
""")

results["cohort_sizes"] = q("""
    SELECT signup_month, COUNT(*) AS cohort_size
    FROM dim_users
    GROUP BY signup_month
    ORDER BY signup_month
""")

# ---------- 5a. Churn rate (monthly, of active subscribers) ----------
results["churn_overall"] = q("""
    SELECT
        COUNT(*) AS total_subscriptions,
        SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS churned,
        ROUND(1.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 4) AS churn_rate
    FROM fact_subscriptions
""")[0]

results["churn_by_channel"] = q("""
    SELECT
        channel,
        COUNT(*) AS total_subscriptions,
        SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS churned,
        ROUND(1.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 4) AS churn_rate
    FROM fact_subscriptions
    GROUP BY channel
    ORDER BY churn_rate DESC
""")

# ---------- 5b. MRR / ARR (current, i.e. active subscriptions only) ----------
results["mrr_arr"] = q("""
    SELECT
        ROUND(SUM(CASE WHEN status = 'active' THEN mrr_usd ELSE 0 END), 2) AS current_mrr,
        ROUND(SUM(CASE WHEN status = 'active' THEN mrr_usd ELSE 0 END) * 12, 2) AS current_arr
    FROM fact_subscriptions
""")[0]

results["mrr_by_channel"] = q("""
    SELECT
        channel,
        ROUND(SUM(CASE WHEN status = 'active' THEN mrr_usd ELSE 0 END), 2) AS current_mrr
    FROM fact_subscriptions
    GROUP BY channel
    ORDER BY current_mrr DESC
""")

# ---------- 5c. LTV vs CAC by channel ----------
results["ltv_cac_by_channel"] = q("""
    SELECT
        f.channel,
        ROUND(AVG(f.cac_usd), 2) AS avg_cac,
        ROUND(AVG(f.ltv_usd), 2) AS avg_ltv,
        ROUND(AVG(f.ltv_usd) / AVG(f.cac_usd), 2) AS ltv_cac_ratio,
        COUNT(*) AS paying_customers
    FROM fact_subscriptions f
    GROUP BY f.channel
    ORDER BY ltv_cac_ratio DESC
""")

# ---------- write outputs ----------
with open("metrics.json", "w") as f:
    json.dump(results, f, indent=2)

os.makedirs("exports", exist_ok=True)


def export_table_csv(table_name):
    rows = q(f"SELECT * FROM {table_name}")
    if not rows:
        return
    with open(f"exports/{table_name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


for t in ["dim_users", "fact_events", "fact_subscriptions"]:
    export_table_csv(t)

# also export the key metric tables for direct BI-tool import
for key in ["activation_rate_by_channel", "funnel_by_channel", "cohort_retention",
            "cohort_sizes", "churn_by_channel", "mrr_by_channel", "ltv_cac_by_channel",
            "dau_wau_mau"]:
    rows = results[key]
    if rows:
        with open(f"exports/metric_{key}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)

print("Metrics computed -> metrics.json")
print("BI-ready CSVs exported -> exports/")
print(json.dumps({
    "activation_rate_overall": results["activation_rate_overall"],
    "funnel": results["funnel"],
    "churn_overall": results["churn_overall"],
    "mrr_arr": results["mrr_arr"],
}, indent=2))
