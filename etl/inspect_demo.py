# Step 1: look at the MIMIC-IV demo data.
#
# Run from the project folder:   python etl\inspect_demo.py
#
# What it does:
#   1. loads the 5 demo files into a DuckDB database (database/demo.duckdb)
#   2. asks the database simple questions about the data
#   3. writes all answers into docs/inspection_report.md

import hashlib
import os
import duckdb

# Make sure the folders for the results exist
os.makedirs("database", exist_ok=True)
os.makedirs("docs", exist_ok=True)

# Open (or create) the database
con = duckdb.connect("database/demo.duckdb")

# The report is a list of text lines. We add to it step by step.
report = []


def add_title(text):
    report.append("")
    report.append(text)
    report.append("")


def add_table(sql):
    """Run a SQL question and add the answer as a small table to the report."""
    answer = con.execute(sql).fetchdf()
    report.append(answer.to_string(index=False))


def checksum(path):
    """Fingerprint of a file. Same file = same fingerprint."""
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


report.append("# Inspection report (MIMIC-IV demo)")


# =====================================================================
# 1. LOAD THE FIVE FILES INTO THE DATABASE
# =====================================================================
con.execute("DROP TABLE IF EXISTS admissions")
con.execute("DROP TABLE IF EXISTS icustays")
con.execute("DROP TABLE IF EXISTS labevents")
con.execute("DROP TABLE IF EXISTS emar")
con.execute("DROP TABLE IF EXISTS d_labitems")

con.execute("CREATE TABLE admissions AS SELECT * FROM read_csv_auto('data/raw/demo/admissions.csv.gz', sample_size=-1)")
con.execute("CREATE TABLE icustays   AS SELECT * FROM read_csv_auto('data/raw/demo/icustays.csv.gz', sample_size=-1)")
con.execute("CREATE TABLE labevents  AS SELECT * FROM read_csv_auto('data/raw/demo/labevents.csv.gz', sample_size=-1)")
con.execute("CREATE TABLE emar       AS SELECT * FROM read_csv_auto('data/raw/demo/emar.csv.gz', sample_size=-1)")
con.execute("CREATE TABLE d_labitems AS SELECT * FROM read_csv_auto('data/raw/demo/d_labitems.csv.gz', sample_size=-1)")

add_title("## Files and checksums (fingerprints of the files)")
report.append("admissions.csv.gz  " + checksum("data/raw/demo/admissions.csv.gz"))
report.append("icustays.csv.gz    " + checksum("data/raw/demo/icustays.csv.gz"))
report.append("labevents.csv.gz   " + checksum("data/raw/demo/labevents.csv.gz"))
report.append("emar.csv.gz        " + checksum("data/raw/demo/emar.csv.gz"))
report.append("d_labitems.csv.gz  " + checksum("data/raw/demo/d_labitems.csv.gz"))


# =====================================================================
# 2. HOW MANY ROWS DOES EACH TABLE HAVE?
# =====================================================================
add_title("## Number of rows")
add_table("""
    SELECT 'admissions' AS table_name, COUNT(*) AS rows FROM admissions
    UNION ALL SELECT 'icustays',   COUNT(*) FROM icustays
    UNION ALL SELECT 'labevents',  COUNT(*) FROM labevents
    UNION ALL SELECT 'emar',       COUNT(*) FROM emar
    UNION ALL SELECT 'd_labitems', COUNT(*) FROM d_labitems
""")


# =====================================================================
# 3. COLUMNS OF EACH TABLE
#    SUMMARIZE shows for every column: its type, smallest value,
#    largest value (for dates: first and last date) and the percent of
#    empty cells.
# =====================================================================
add_title("## admissions: columns, first/last value, % empty")
add_table("SELECT column_name, column_type, min, max, null_percentage FROM (SUMMARIZE admissions)")

add_title("## icustays: columns, first/last value, % empty")
add_table("SELECT column_name, column_type, min, max, null_percentage FROM (SUMMARIZE icustays)")

add_title("## labevents: columns, first/last value, % empty")
add_table("SELECT column_name, column_type, min, max, null_percentage FROM (SUMMARIZE labevents)")

add_title("## emar: columns, first/last value, % empty")
add_table("SELECT column_name, column_type, min, max, null_percentage FROM (SUMMARIZE emar)")

add_title("## d_labitems: columns, first/last value, % empty")
add_table("SELECT column_name, column_type, min, max, null_percentage FROM (SUMMARIZE d_labitems)")


# =====================================================================
# 4. EMAR: WHICH STATUS VALUES EXIST?
#    (Administered, Not Given, Delayed ... and how often)
# =====================================================================
add_title("## emar status values (column event_txt)")
add_table("""
    SELECT event_txt, COUNT(*) AS how_often
    FROM emar
    GROUP BY event_txt
     ORDER BY how_often DESC, event_txt
""")


# =====================================================================
# 5. LAB EVENTS THAT BELONG TO NO ADMISSION (hadm_id is empty)
# =====================================================================
add_title("## Lab events without an admission")
add_table("""
    SELECT COUNT(*) AS all_lab_events,
           COUNT(*) FILTER (WHERE hadm_id IS NULL) AS without_hadm_id
    FROM labevents
""")


# =====================================================================
# 6. LOINC CODES: DOES d_labitems HAVE A LOINC COLUMN?
# =====================================================================
add_title("## LOINC codes")
columns_of_d_labitems = con.execute("DESCRIBE d_labitems").fetchdf()["column_name"].tolist()
report.append("Columns of d_labitems: " + ", ".join(columns_of_d_labitems))

has_loinc = False
for name in columns_of_d_labitems:
    if "loinc" in name.lower():
        has_loinc = True

if has_loinc:
    report.append("RESULT: d_labitems HAS a LOINC column.")
else:
    report.append("RESULT: d_labitems has NO LOINC column.")


# =====================================================================
# 7. ICU STAYS: HOW MANY ADMISSIONS HAVE ONE?
# =====================================================================
add_title("## ICU stays")
add_table("""
    SELECT (SELECT COUNT(DISTINCT hadm_id) FROM admissions) AS admissions,
           (SELECT COUNT(DISTINCT hadm_id) FROM icustays)   AS admissions_with_icu_stay
""")


# =====================================================================
# SAVE THE REPORT
# =====================================================================
open("docs/inspection_report.md", "w", encoding="utf-8").write("\n".join(report))
con.close()
print("Done. See docs/inspection_report.md")
