# Step 1: look at the MIMIC-IV demo data.
# Run from the project folder:   python etl\inspect_demo.py
# Input : the 5 demo files in data/raw/demo
# Output: database/demo.duckdb  and  docs/inspection_report.md

import hashlib
import os
import duckdb

DATA_FOLDER = "data/raw/demo"
TABLES = ["admissions", "icustays", "labevents", "emar", "d_labitems"]

os.makedirs("database", exist_ok=True)
os.makedirs("docs", exist_ok=True)

con = duckdb.connect("database/demo.duckdb")
report = ["# Inspection report (MIMIC-IV demo)", ""]


# ---------------------------------------------------------------
# 1. Load every file into the database and write its checksum
# ---------------------------------------------------------------
report.append("## Files and checksums")
report.append("")

for table in TABLES:
    # find the file: compressed (.csv.gz) or plain (.csv)
    path = f"{DATA_FOLDER}/{table}.csv.gz"
    if not os.path.exists(path):
        path = f"{DATA_FOLDER}/{table}.csv"

    # copy the file into the database
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv_auto('{path}', sample_size=-1)")

    # checksum = fingerprint of the file (proves which data we used)
    checksum = hashlib.sha256(open(path, "rb").read()).hexdigest()
    report.append(f"- {table}: {path}  SHA-256 {checksum}")

report.append("")


# ---------------------------------------------------------------
# 2. For every table: how many rows, which columns, how much is empty
# ---------------------------------------------------------------
columns = {}   # remember the column names of each table for later

for table in TABLES:
    rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    report.append(f"## {table} ({rows} rows)")
    report.append("")

    columns[table] = []
    for name, col_type, *_ in con.execute(f"DESCRIBE {table}").fetchall():
        columns[table].append(name)
        empty = con.execute(f'SELECT COUNT(*) FROM {table} WHERE "{name}" IS NULL').fetchone()[0]
        report.append(f"- {name} ({col_type}): {empty} empty = {100 * empty / rows:.1f}%")

        # for date columns also show the first and last date
        if "TIMESTAMP" in col_type:
            first, last = con.execute(f'SELECT MIN("{name}"), MAX("{name}") FROM {table}').fetchone()
            report.append(f"    dates from {first} to {last}")
    report.append("")


# ---------------------------------------------------------------
# 3. emar: which status values exist? (given, delayed, not given ...)
# ---------------------------------------------------------------
report.append("## emar status values")
report.append("")

if "event_txt" in columns["emar"]:
    for value, count in con.execute(
        "SELECT event_txt, COUNT(*) FROM emar GROUP BY event_txt ORDER BY 2 DESC"
    ).fetchall():
        report.append(f"- {value}: {count}")
else:
    report.append("No column event_txt. Columns are: " + ", ".join(columns["emar"]))
report.append("")


# ---------------------------------------------------------------
# 4. labevents: how many cannot be linked to an admission?
# ---------------------------------------------------------------
report.append("## Lab events without an admission")
report.append("")

total, without = con.execute(
    "SELECT COUNT(*), COUNT(*) FILTER (WHERE hadm_id IS NULL) FROM labevents"
).fetchone()
report.append(f"- {without} of {total} lab events have no hadm_id ({100 * without / total:.1f}%)")
report.append("")


# ---------------------------------------------------------------
# 5. LOINC: does d_labitems contain LOINC codes?
# ---------------------------------------------------------------
report.append("## LOINC codes")
report.append("")

loinc_columns = [c for c in columns["d_labitems"] if "loinc" in c.lower()]
if loinc_columns:
    col = loinc_columns[0]
    items, with_code = con.execute(f'SELECT COUNT(*), COUNT("{col}") FROM d_labitems').fetchone()
    report.append(f"- column {col} exists: {with_code} of {items} lab items have a code")
else:
    report.append("- NO LOINC column. Columns are: " + ", ".join(columns["d_labitems"]))
report.append("")


# ---------------------------------------------------------------
# 6. ICU: how many admissions have an ICU stay?
# ---------------------------------------------------------------
report.append("## ICU stays")
report.append("")

adm, adm_icu = con.execute(
    "SELECT (SELECT COUNT(DISTINCT hadm_id) FROM admissions),"
    "       (SELECT COUNT(DISTINCT hadm_id) FROM icustays)"
).fetchone()
report.append(f"- {adm} admissions, {adm_icu} of them have an ICU stay")
report.append("")


# ---------------------------------------------------------------
# Save the report
# ---------------------------------------------------------------
open("docs/inspection_report.md", "w", encoding="utf-8").write("\n".join(report))
con.close()
print("Done. See docs/inspection_report.md")