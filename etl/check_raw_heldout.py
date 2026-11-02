# Step 8D: check the SQL answers of H1, H2 and H3 against the raw CSV files.
#
# Run from the project folder:   python etl\check_raw_heldout.py
#
# Same idea as etl/check_raw.py: the three answers are calculated directly from
# data/raw/demo/*.csv.gz with plain Python (csv module and simple loops - no
# DuckDB, no SQL, no RDF) and compared with the SQL queries in queries/sql/.
# The rules of the questions are in docs/heldout_decisions.md.

import csv
import gzip
import os
from collections import Counter
from datetime import datetime

import duckdb


def read_table(name):
    path = f"data/raw/demo/{name}.csv.gz"
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def normalize_value(value):
    """Same rules as in tests/test_cq.py (docs/evaluation_protocol.md)."""
    if value is None:
        return ""
    text = str(value).strip()
    if text == "":
        return ""
    if len(text) == 19 and text[10] in "T ":
        return text.replace("T", " ")
    try:
        return format(float(text), ".6f")
    except ValueError:
        return text


def normalize_rows(rows):
    result = []
    for row in rows:
        result.append(tuple(normalize_value(v) for v in row))
    result.sort()
    return result


def to_datetime(text):
    return datetime.strptime(text.strip()[:19], "%Y-%m-%d %H:%M:%S")


admissions = read_table("admissions")
icustays = read_table("icustays")
labevents = read_table("labevents")
emar = read_table("emar")

status_group = {}
for row in csv.DictReader(open("etl/emar_status_mapping.csv", encoding="utf-8")):
    status_group[row["status_text"]] = row["status_group"]

admission_ids = set()
admit_time = {}
for a in admissions:
    admission_ids.add(a["hadm_id"])
    admit_time[a["hadm_id"]] = a["admittime"]

answers = {}

# H1: patients with more than one admission (subject_id, number of admissions)
per_patient = Counter()
for a in admissions:
    per_patient[a["subject_id"]] += 1
rows = []
for subject_id in per_patient:
    if per_patient[subject_id] > 1:
        rows.append((subject_id, per_patient[subject_id]))
answers["H1"] = rows

# H2: minutes from the admission time to the first lab event (hadm_id, minutes)
first_lab = {}
for l in labevents:
    hadm_id = l["hadm_id"]
    if hadm_id == "" or hadm_id not in admission_ids or l["charttime"] == "":
        continue
    if hadm_id not in first_lab or l["charttime"] < first_lab[hadm_id]:
        first_lab[hadm_id] = l["charttime"]
rows = []
for hadm_id in first_lab:
    seconds = (to_datetime(first_lab[hadm_id]) - to_datetime(admit_time[hadm_id])).total_seconds()
    rows.append((hadm_id, seconds / 60))
answers["H2"] = rows

# H3: delayed records during each ICU stay (stay_id, count), both ends included
delayed_of_admission = {}
for e in emar:
    if status_group.get(e["event_txt"].strip()) == "delayed" and e["charttime"] != "":
        delayed_of_admission.setdefault(e["hadm_id"], []).append(e["charttime"])
rows = []
for s in icustays:
    if s["hadm_id"] not in admission_ids:
        continue
    inside = 0
    for charttime in delayed_of_admission.get(s["hadm_id"], []):
        if s["intime"] <= charttime <= s["outtime"]:
            inside += 1
    rows.append((s["stay_id"], inside))
answers["H3"] = rows

# Compare with SQL
con = duckdb.connect("database/demo.duckdb", read_only=True)
lines = ["question,result,raw_rows,sql_rows"]
all_ok = True
for name in ["H1", "H2", "H3"]:
    sql_text = open(f"queries/sql/{name}.sql", encoding="utf-8").read()
    sql_rows = normalize_rows(con.execute(sql_text).fetchall())
    raw_rows = normalize_rows(answers[name])
    if sql_rows == raw_rows:
        result = "match"
    else:
        result = "DIFFERS"
        all_ok = False
    lines.append(f"{name},{result},{len(raw_rows)},{len(sql_rows)}")
    print(f"{name}: raw {len(raw_rows)} rows, SQL {len(sql_rows)} rows -> {result}")
    if raw_rows:
        print(f"      first raw row: {raw_rows[0]}")
    if result == "DIFFERS":
        only_raw = list((Counter(raw_rows) - Counter(sql_rows)).elements())
        only_sql = list((Counter(sql_rows) - Counter(raw_rows)).elements())
        print(f"      only in raw: {len(only_raw)} rows, e.g. {only_raw[:3]}")
        print(f"      only in SQL: {len(only_sql)} rows, e.g. {only_sql[:3]}")
con.close()

os.makedirs("results", exist_ok=True)
open("results/raw_check_heldout_v2.csv", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print()
if all_ok:
    print("All three answers calculated from the raw files equal the SQL answers.")
else:
    print("At least one answer differs. Do not change anything; send me this output.")
print("Summary: results/raw_check_heldout_v2.csv")
