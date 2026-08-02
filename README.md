# SaaS Product Analytics Dashboard

An end-to-end raw-events → warehouse → dbt-style models → metrics → BI pipeline,
built with synthetic data (500 users, 3 months, 5 channels).

## What's here

```
generate_data.py      Generates synthetic raw data (signups, events, billing)
raw/                  Raw CSVs: users.csv, events.csv, subscriptions.csv (the "audit trail")
build.py              Loads raw CSVs into SQLite, then runs the SQL models below in order
models/
  staging/            1:1 cleaned versions of raw tables (stg_users, stg_events, stg_subscriptions)
  intermediate/       Business logic: activation flag, funnel stage flags per user
  marts/              Star schema: dim_users, fact_events, fact_subscriptions
metrics.py            Computes all KPIs from the mart layer -> metrics.json + exports/*.csv
warehouse.db          The SQLite "warehouse" (raw + staging + intermediate + mart, all in one file)
dashboard.html         Standalone interactive dashboard (KPI cards, funnel, cohort heatmap, LTV/CAC)
narrative.md           The business write-up: funnel leak, channel to invest in, retention lift -> ARR
exports/               CSVs ready to import into Power BI / Looker Studio / Tableau
```

## Why SQLite instead of Postgres/BigQuery, and plain SQL instead of dbt

This was built in a sandboxed environment with no network access, so a real
Postgres/BigQuery connection and a `pip install dbt-core` weren't options.
The substitutes preserve the same architecture and logic:

- **SQLite** (`warehouse.db`) stands in for Postgres/BigQuery — same SQL, same
  raw/staging/mart layering, just a single-file engine instead of a client-server one.
- **Plain `.sql` files run in dependency order by `build.py`** stand in for dbt —
  each file is a `CREATE TABLE ... AS SELECT`, organized in the same
  `staging -> intermediate -> marts` folders a real dbt project would use.
  Porting these to an actual dbt project later is mostly copy-paste: each
  `.sql` file becomes a dbt model (drop the `CREATE TABLE x AS`, dbt adds
  that itself from the filename).

## How to reproduce

```bash
python3 generate_data.py   # writes raw/*.csv
python3 build.py           # builds warehouse.db through all model layers
python3 metrics.py         # computes KPIs -> metrics.json, exports/*.csv
```

Then open `dashboard.html` in a browser — it reads the metrics inline, no server needed.

## Key modeling decisions (worth knowing before you present this)

- **Activation** = used a core feature within 7 days of signup.
- **Retained (30d+)** = subscription is still active, or lasted 30+ days before cancelling.
- **LTV** here is *realized* LTV to date (MRR × months active so far), not a
  predictive lifetime estimate — with only 3 months of data, a predictive
  model would be mostly guesswork. Flag this if presenting to stakeholders.
- **Churn rate** = cancelled subscriptions ÷ total subscriptions started in the window
  (a simple ratio, not a proper monthly cohort-based churn curve — reasonable
  for a 3-month dataset, but revisit as more history accumulates).
