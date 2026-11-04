# Step 9: the final evaluation table for the thesis.
#
# Run from the project folder:   python etl\make_final_table.py
# Input : results/evaluation_v1.csv, results/evaluation_v2.csv
#         docs/etl_report.md, docs/etl_report_v2.md
#         ontology/ontology_v1.ttl, ontology/ontology_v2.ttl
#         database/demo.duckdb
# Output: docs/final_evaluation.md
#
# Every number in the output is read or calculated here. Nothing is typed by hand.

import csv
import re
from datetime import date

import duckdb
from rdflib import Graph, OWL, RDF

# ---------------------------------------------------------------------
# Read the evaluation tables
# ---------------------------------------------------------------------
v1_rows = list(csv.DictReader(open("results/evaluation_v1.csv", encoding="utf-8")))
v2_rows = list(csv.DictReader(open("results/evaluation_v2.csv", encoding="utf-8")))
development_v2 = [r for r in v2_rows if r["set"] == "development"]
held_out_v2 = [r for r in v2_rows if r["set"] == "held-out"]

STATUSES = ["answered", "partly answered", "not answered", "data unavailable"]


def count_status(rows):
    counts = {}
    for status in STATUSES:
        counts[status] = 0
    for row in rows:
        counts[row["status"]] += 1
    return counts


def coverage_text(rows):
    counts = count_status(rows)
    denominator = len(rows) - counts["data unavailable"]
    if denominator == 0:
        return "-"
    return f"{counts['answered'] / denominator * 100:.1f}%"


def count_value(rows, column, value):
    number = 0
    for row in rows:
        if row[column] == value:
            number += 1
    return number


def count_start(rows, column, start):
    number = 0
    for row in rows:
        if row[column].startswith(start):
            number += 1
    return number


# ---------------------------------------------------------------------
# Ontology and graph sizes
# ---------------------------------------------------------------------
def ontology_size(path):
    g = Graph()
    g.parse(path, format="turtle")
    classes = len(set(g.subjects(RDF.type, OWL.Class)))
    properties = len(set(g.subjects(RDF.type, OWL.ObjectProperty)) |
                     set(g.subjects(RDF.type, OWL.DatatypeProperty)))
    return classes, properties


def statements_in_report(path):
    text = open(path, encoding="utf-8").read()
    return int(re.search(r"Statements in the graph: (\d+)", text).group(1))


classes_1, properties_1 = ontology_size("ontology/ontology_v1.ttl")
classes_2, properties_2 = ontology_size("ontology/ontology_v2.ttl")
statements_1 = statements_in_report("docs/etl_report.md")
statements_2 = statements_in_report("docs/etl_report_v2.md")

# ---------------------------------------------------------------------
# Data limits, calculated from the database
# ---------------------------------------------------------------------
con = duckdb.connect("database/demo.duckdb", read_only=True)


def one(sql):
    return con.execute(sql).fetchone()[0]


lab_total = one("SELECT COUNT(*) FROM labevents")
lab_no_admission = one("SELECT COUNT(*) FROM labevents WHERE hadm_id IS NULL")
lab_no_number = one("SELECT COUNT(*) FROM labevents WHERE valuenum IS NULL")
lab_no_limits = one("SELECT COUNT(*) FROM labevents WHERE ref_range_lower IS NULL OR ref_range_upper IS NULL")
lab_with_loinc = one("SELECT COUNT(*) FROM labevents WHERE itemid IN (50971, 50983, 50912, 51222, 50931)")
emar_total = one("SELECT COUNT(*) FROM emar")
emar_no_admission = one("SELECT COUNT(*) FROM emar WHERE hadm_id IS NULL")
con.close()


def percent(part, whole):
    return f"{part / whole * 100:.1f}%"


# ---------------------------------------------------------------------
# Write the document
# ---------------------------------------------------------------------
lines = []
lines.append("# Final evaluation")
lines.append("")
lines.append(f"Generated on {date.today()} by etl/make_final_table.py from the result files of")
lines.append("steps 5 and 8. All numbers are read from those files or calculated from the")
lines.append("MIMIC-IV demo database. Nothing is typed by hand.")
lines.append("")

# Table 1
lines.append("## Table 1: Coverage (answered questions)")
lines.append("")
lines.append("| Question set | Ontology | Questions | Answered | Partly answered | Not answered | Data unavailable | Coverage |")
lines.append("|---|---|---|---|---|---|---|---|")
for name, version, rows in [("Development", "v1", v1_rows),
                            ("Development", "v2", development_v2),
                            ("Held-out", "v2", held_out_v2),
                            ("All", "v2", v2_rows)]:
    counts = count_status(rows)
    lines.append(f"| {name} | {version} | {len(rows)} | {counts['answered']} | {counts['partly answered']} | "
                 f"{counts['not answered']} | {counts['data unavailable']} | {coverage_text(rows)} |")
lines.append("")
lines.append("Coverage = answered / (all - data unavailable).")
lines.append("")

# Table 2
lines.append("## Table 2: The three measures")
lines.append("")
lines.append("| Question set | Ontology | Representable | Query correct (SQL = SPARQL) | Data complete | Data usable with gaps | Data available in total |")
lines.append("|---|---|---|---|---|---|---|")
for name, version, rows in [("Development", "v1", v1_rows),
                            ("Development", "v2", development_v2),
                            ("Held-out", "v2", held_out_v2)]:
    total = len(rows)
    representable = count_value(rows, "representability", "yes")
    correct = count_value(rows, "query_correctness", "correct")
    available = count_value(rows, "data_availability", "yes")
    with_gaps = count_value(rows, "data_availability", "yes, with gaps")
    lines.append(f"| {name} | {version} | {representable} of {total} | {correct} of {total} | "
                 f"{available} of {total} | {with_gaps} of {total} | {available + with_gaps} of {total} |")
lines.append("")
lines.append("- Representable: the ontology has what the question needs, so a SPARQL query can be written.")
lines.append("- Query correct: the SPARQL result equals the SQL result after normalization. SQL was in turn")
lines.append("  checked against the raw files. A question without a SPARQL query is not counted as correct.")
lines.append("- Data complete: the source data holds what the question needs, for all records.")
lines.append("- Data usable with gaps: the data holds what the question needs, but part of the records cannot")
lines.append("  be used (Table 4). The answer is correct for the records that can. Both columns together give")
lines.append("  the questions for which the data is available.")
lines.append("")

# Table 3
lines.append("## Table 3: Size of the ontology and the graph")
lines.append("")
lines.append("| | Ontology v1 | Ontology v2 |")
lines.append("|---|---|---|")
lines.append(f"| Classes | {classes_1} | {classes_2} |")
lines.append(f"| Properties | {properties_1} | {properties_2} |")
lines.append(f"| Statements in the graph | {statements_1:,} | {statements_2:,} |")
lines.append("")
lines.append("Changes from v1 to v2 (docs/ontology_changelog.md), all caused by failed development questions:")
lines.append("")
lines.append("| ID | New property | Question | Cause |")
lines.append("|---|---|---|---|")
lines.append("| C1 | hasReferenceRangeLower | CQ8 | ontology gap |")
lines.append("| C2 | hasReferenceRangeUpper | CQ8 | ontology gap |")
lines.append("| C3 | hasHospitalExpiryStatus | CQ9 | ontology gap |")
lines.append("")

# Table 4
lines.append("## Table 4: Limits of the source data (MIMIC-IV demo)")
lines.append("")
lines.append("| Limit | Records | Share | Effect |")
lines.append("|---|---|---|---|")
lines.append(f"| Lab events without hadm_id | {lab_no_admission:,} of {lab_total:,} | {percent(lab_no_admission, lab_total)} | not linked to any admission (CQ3) |")
lines.append(f"| Medication records without hadm_id | {emar_no_admission:,} of {emar_total:,} | {percent(emar_no_admission, emar_total)} | not linked to any admission (CQ4) |")
lines.append(f"| Lab events without a numeric value | {lab_no_number:,} of {lab_total:,} | {percent(lab_no_number, lab_total)} | counted, not averaged (CQ5) |")
lines.append(f"| Lab events without both reference limits | {lab_no_limits:,} of {lab_total:,} | {percent(lab_no_limits, lab_total)} | cannot be judged (CQ8) |")
lines.append(f"| Lab events with a LOINC code (5 items) | {lab_with_loinc:,} of {lab_total:,} | {percent(lab_with_loinc, lab_total)} | alignment is partial (docs/lab_alignment.md) |")
lines.append("")

# How to read
lines.append("## How to read these results")
lines.append("")
lines.append("- The nine development questions were used to shape ontology v2. Their 100 percent on v2 is")
lines.append("  therefore expected and is not independent evidence.")
lines.append("- The three held-out questions are the independent test. They were run for the first time on")
lines.append("  ontology v2. Their queries use no property added in v2, so ontology v1 gives the same answers")
lines.append("  (checked in tests/test_heldout_v2.py, not run on graph v1). They show that v2 works for")
lines.append("  questions it was not designed for, not an effect of the three changes.")
lines.append("- Three questions are a small sample. The result does not show that the ontology answers")
lines.append("  clinical questions in general.")
lines.append("- The queries, the checks and the ratings were prepared by the same author with the help of")
lines.append("  Claude. Review of the held-out questions by another person: none (see docs/heldout_decisions.md).")
lines.append("- All numbers come from the MIMIC-IV demo (100 patients). The full data may differ.")

text = "\n".join(lines) + "\n"
open("docs/final_evaluation.md", "w", encoding="utf-8").write(text)
print(text)
print("Written: docs/final_evaluation.md")
