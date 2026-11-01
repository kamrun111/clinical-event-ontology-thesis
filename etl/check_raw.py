# Step 4D: check the SQL answers against the raw CSV files.
#
# Run from the project folder:   python etl\check_raw.py
#
# What it does:
#   For each question CQ01 ... CQ09 the answer is calculated a third time,
#   directly from the raw files data/raw/demo/*.csv.gz with plain Python
#   (csv module and simple loops - no DuckDB, no SQL, no RDF).
#   Then it is compared with the result of the SQL query in queries/sql/.
#
# Why it helps: step 4C showed that SQL and SPARQL agree. If the raw
# calculation also agrees with SQL, then all three agree, and a shared
# mistake in the database load or in the graph is unlikely.
# CQ08 and CQ09 have no SPARQL query, but the raw check still works for them.
#
# The rules of every question are in docs/query_decisions.md.

import csv
import gzip
import os
from collections import Counter

import duckdb


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def read_table(name):
    """Read data/raw/demo/<name>.csv.gz. Every row is a dictionary of texts."""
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


# ---------------------------------------------------------------------
# Read the raw files
# ---------------------------------------------------------------------
admissions = read_table("admissions")
icustays = read_table("icustays")
labevents = read_table("labevents")
emar = read_table("emar")
d_labitems = read_table("d_labitems")

status_group = {}
for row in csv.DictReader(open("etl/emar_status_mapping.csv", encoding="utf-8")):
    status_group[row["status_text"]] = row["status_group"]

# Admissions that exist
admission_ids = set()
for a in admissions:
    admission_ids.add(a["hadm_id"])

# ICU stays whose admission exists
stays = []
for s in icustays:
    if s["hadm_id"] in admission_ids:
        stays.append(s)

# Lab events grouped by admission
labs_of_admission = {}
for l in labevents:
    if l["hadm_id"] != "":
        labs_of_admission.setdefault(l["hadm_id"], []).append(l)


def to_number(text):
    """Text -> number, or None when the text is empty."""
    text = text.strip()
    if text == "":
        return None
    return float(text)


# ---------------------------------------------------------------------
# The nine answers, calculated from the raw rows
# ---------------------------------------------------------------------
answers = {}

# CQ1: subject_id, hadm_id, admittime
rows = []
for a in admissions:
    rows.append((a["subject_id"], a["hadm_id"], a["admittime"]))
answers["CQ01"] = rows

# CQ2: hadm_id, stay_id, intime, outtime
rows = []
for s in stays:
    rows.append((s["hadm_id"], s["stay_id"], s["intime"], s["outtime"]))
answers["CQ02"] = rows

# CQ3: hadm_id, number of lab events (only admissions with at least one)
rows = []
for hadm_id in labs_of_admission:
    if hadm_id in admission_ids:
        rows.append((hadm_id, len(labs_of_admission[hadm_id])))
answers["CQ03"] = rows

# CQ4: hadm_id, number of "not_given" records
not_given = Counter()
for e in emar:
    group = status_group.get(e["event_txt"].strip())
    if group == "not_given" and e["hadm_id"] in admission_ids:
        not_given[e["hadm_id"]] += 1
rows = []
for hadm_id in not_given:
    rows.append((hadm_id, not_given[hadm_id]))
answers["CQ04"] = rows

# CQ5: label, number of events, average of the numbers
label_of_item = {}
for d in d_labitems:
    if d["label"].strip() != "":
        label_of_item[d["itemid"]] = d["label"].strip()
event_count = Counter()
number_sum = Counter()
number_count = Counter()
for l in labevents:
    label = label_of_item.get(l["itemid"])
    if label is None:
        continue
    event_count[label] += 1
    number = to_number(l["valuenum"])
    if number is not None:
        number_sum[label] += number
        number_count[label] += 1
rows = []
for label in event_count:
    if number_count[label] > 0:
        average = number_sum[label] / number_count[label]
    else:
        average = None
    rows.append((label, event_count[label], average))
answers["CQ05"] = rows

# CQ6: stay_id, number of lab events inside the stay (both ends included)
rows = []
for s in stays:
    inside = 0
    for l in labs_of_admission.get(s["hadm_id"], []):
        if l["charttime"] != "" and s["intime"] <= l["charttime"] <= s["outtime"]:
            inside += 1
    rows.append((s["stay_id"], inside))
answers["CQ06"] = rows

# CQ7: hadm_id, number of administered records before the first ICU start
first_start = {}
for s in stays:
    if s["hadm_id"] not in first_start or s["intime"] < first_start[s["hadm_id"]]:
        first_start[s["hadm_id"]] = s["intime"]
before = Counter()
for e in emar:
    group = status_group.get(e["event_txt"].strip())
    if group == "administered" and e["hadm_id"] in first_start:
        if e["charttime"] != "" and e["charttime"] < first_start[e["hadm_id"]]:
            before[e["hadm_id"]] += 1
rows = []
for hadm_id in first_start:
    rows.append((hadm_id, before[hadm_id]))
answers["CQ07"] = rows

# CQ8: lab events with a number and both limits, outside the limits
rows = []
for l in labevents:
    value = to_number(l["valuenum"])
    lower = to_number(l["ref_range_lower"])
    upper = to_number(l["ref_range_upper"])
    if value is None or lower is None or upper is None:
        continue
    if value < lower or value > upper:
        rows.append((l["labevent_id"], l["valuenum"], l["valueuom"],
                     l["ref_range_lower"], l["ref_range_upper"]))
answers["CQ08"] = rows

# CQ9: admissions with an ICU stay and death in the hospital
admissions_with_icu = set()
for s in stays:
    admissions_with_icu.add(s["hadm_id"])
rows = []
for a in admissions:
    if a["hospital_expire_flag"].strip() == "1" and a["hadm_id"] in admissions_with_icu:
        rows.append((a["hadm_id"], a["subject_id"]))
answers["CQ09"] = rows


# ---------------------------------------------------------------------
# Compare with the SQL queries
# ---------------------------------------------------------------------
con = duckdb.connect("database/demo.duckdb", read_only=True)
lines = ["question,result,raw_rows,sql_rows"]
all_ok = True

for number in range(1, 10):
    name = f"CQ{number:02d}"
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
open("results/raw_check_v1.csv", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print()
if all_ok:
    print("All nine answers calculated from the raw files equal the SQL answers.")
else:
    print("At least one answer differs. Do not change anything; send me this output.")
print("Summary: results/raw_check_v1.csv")
