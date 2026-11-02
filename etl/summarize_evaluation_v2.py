# Step 8: summary of results/evaluation_v2.csv and comparison with v1.
#
# Run from the project folder:   python etl\summarize_evaluation_v2.py
# Input : results/evaluation_v1.csv  (development questions on ontology v1, step 5)
#         results/evaluation_v2.csv  (development and held-out questions on v2)
# Output: printed tables and docs/evaluation_v2_summary.md
#
# Coverage = answered questions / (all questions - questions with the
# status "data unavailable"), as defined in docs/evaluation_protocol.md.

import csv

v1_rows = list(csv.DictReader(open("results/evaluation_v1.csv", encoding="utf-8")))
v2_rows = list(csv.DictReader(open("results/evaluation_v2.csv", encoding="utf-8")))

STATUSES = ["answered", "partly answered", "not answered", "data unavailable"]


def count_status(rows):
    counts = {}
    for status in STATUSES:
        counts[status] = 0
    for row in rows:
        counts[row["status"]] += 1
    return counts


def coverage_text(counts):
    total = sum(counts.values())
    denominator = total - counts["data unavailable"]
    if denominator == 0:
        return "-"
    return f"{counts['answered'] / denominator * 100:.1f}%"


def table_line(name, rows):
    counts = count_status(rows)
    return (f"| {name} | {len(rows)} | {counts['answered']} | {counts['partly answered']} | "
            f"{counts['not answered']} | {counts['data unavailable']} | {coverage_text(counts)} |")


HEADER = ["| Group | Questions | Answered | Partly answered | Not answered | Data unavailable | Coverage |",
          "|---|---|---|---|---|---|---|"]

development = [r for r in v2_rows if r["set"] == "development"]
held_out = [r for r in v2_rows if r["set"] == "held-out"]

lines = ["# Evaluation summary (ontology v1 and v2)", ""]
lines.append("Sources: results/evaluation_v1.csv, results/evaluation_v2.csv")
lines.append("")

lines.append("## Development questions: v1 against v2")
lines.append("")
lines.extend(HEADER)
lines.append(table_line("Ontology v1", v1_rows))
lines.append(table_line("Ontology v2", development))
lines.append("")

lines.append("## Ontology v2: all questions")
lines.append("")
lines.extend(HEADER)
lines.append(table_line("All", v2_rows))
lines.append(table_line("Development", development))
lines.append(table_line("Held-out", held_out))
for level in ["L1", "L2", "L3"]:
    lines.append(table_line(level, [r for r in v2_rows if r["level"] == level]))
lines.append("")

lines.append("## Questions whose status changed between v1 and v2")
lines.append("")
v1_status = {}
for row in v1_rows:
    v1_status[row["question"]] = row["status"]
changed = 0
for row in development:
    if v1_status[row["question"]] != row["status"]:
        lines.append(f"- {row['question']}: {v1_status[row['question']]} (v1) -> {row['status']} (v2)")
        changed += 1
if changed == 0:
    lines.append("- none")
lines.append("")
lines.append("The held-out questions were run for the first time on ontology v2. Their queries")
lines.append("use no property added in v2, so ontology v1 gives the same answers. This was")
lines.append("checked by tests/test_heldout_v2.py (the queries do not mention the new")
lines.append("properties). The queries were not run on graph v1.")

text = "\n".join(lines) + "\n"
print(text)
open("docs/evaluation_v2_summary.md", "w", encoding="utf-8").write(text)
print("Written: docs/evaluation_v2_summary.md")
