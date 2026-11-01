# Runs the nine SQL ground-truth queries and shows how many rows each returns.
# Run from the project folder:   python etl\run_sql.py
# Input : database/demo.duckdb  and  queries/sql/CQ01.sql ... CQ09.sql

import duckdb

con = duckdb.connect("database/demo.duckdb", read_only=True)

for number in range(1, 10):
    name = f"CQ{number:02d}"
    sql = open(f"queries/sql/{name}.sql", encoding="utf-8").read()
    rows = con.execute(sql).fetchall()
    print(f"{name}: {len(rows)} rows")

con.close()
