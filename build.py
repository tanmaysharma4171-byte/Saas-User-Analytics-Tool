"""
build.py
Loads raw CSVs into an untouched "raw" layer, then runs the SQL model
files in models/staging -> models/intermediate -> models/marts, in that
order -- mirroring how a dbt project builds a DAG, without needing the
dbt binary (which needs network access to install).

Each .sql file is expected to do `CREATE TABLE <name> AS SELECT ...`
matching its filename.

"""
import sqlite3
import csv
import os

DB_PATH = "warehouse.db"


def load_raw(conn):
    raw_files = {
        "raw_users": "raw/users.csv",
        "raw_events": "raw/events.csv",
        "raw_subscriptions": "raw/subscriptions.csv",
    }
    for table, path in raw_files.items():
        with open(path) as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            cols = reader.fieldnames
        conn.execute(f"DROP TABLE IF EXISTS {table}")
        col_defs = ", ".join(f'"{c}" TEXT' for c in cols)
        conn.execute(f"CREATE TABLE {table} ({col_defs})")
        placeholders = ", ".join("?" for _ in cols)
        conn.executemany(
            f"INSERT INTO {table} VALUES ({placeholders})",
            [[r[c] for c in cols] for r in rows],
        )
        print(f"Loaded {len(rows)} rows into {table} (raw schema)")


def run_models(conn, folder):
    files = sorted(f for f in os.listdir(folder) if f.endswith(".sql"))
    for fname in files:
        table_name = fname.replace(".sql", "")
        conn.execute(f"DROP TABLE IF EXISTS {table_name}")
        with open(os.path.join(folder, fname)) as f:
            sql = f.read()
        conn.executescript(sql)
        count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"Built {table_name} ({count} rows) <- {folder}/{fname}")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)

    print("\n--- Loading raw layer ---")
    load_raw(conn)

    print("\n--- Running staging models ---")
    run_models(conn, "models/staging")

    print("\n--- Running intermediate models ---")
    run_models(conn, "models/intermediate")

    print("\n--- Running mart models ---")
    run_models(conn, "models/marts")

    conn.commit()
    conn.close()
    print("\nWarehouse build complete -> warehouse.db")


if __name__ == "__main__":
    main()
