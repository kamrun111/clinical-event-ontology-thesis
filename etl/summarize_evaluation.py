# Step 5: summary of results/evaluation_v1.csv (counts and coverage).
#
# Run from the project folder:   python etl\summarize_evaluation.py
# Input : results/evaluation_v1.csv
# Output: printed table and docs/evaluation_v1_summary.md
#
# Coverage = answered questions / (all questions - questions with the
# status "data unavailable"), as defined in docs/evaluation_protocol.md.

import csv

rows = list(csv.DictReader(open("results/evaluation_v1.csv", encoding="utf-8")))

STATUSES = ["answered", "partly answered", "not answered", "data unavailable"]


def count_status(selected_rows):
    counts = {}
    for status in STATUSES:
        counts[status] = 0
    for row in selected_rows:
        counts[row["status"]] += 1
    return counts


def coverage(counts):
    total = sum(counts.values())
    denominator = total - counts["data unavailable"]
    if denominator == 0:
        return None
    return counts["answered"] / denominator


lines = ["# Evaluation of ontology v1 (summary)", ""]
lines.append("Source: results/evaluation_v1.csv")
lines.append("")
lines.append("| Group | Questions | Answered | Partly answered | Not answered | Data unavailable | Coverage |")
lines.append("|---|---|---|---|---|---|---|")

groups = [("All", rows)]
for level in ["L1", "L2", "L3"]:
    groups.append((level, [r for r in rows if r["level"] == level]))

for name, selected in groups:
    counts = count_status(selected)
    share = coverage(counts)
    if share is None:
        share_text = "-"
    else:
        share_text = f"{share * 100:.1f}%"
    lines.append(f"| {name} | {len(selected)} | {counts['answered']} | {counts['partly answered']} | "
                 f"{counts['not answered']} | {counts['data unavailable']} | {share_text} |")

lines.append("")
lines.append("Not answered or partly answered:")
for row in rows:
    if row["status"] in ("not answered", "partly answered"):
        lines.append(f"- {row['question']}: {row['status']}. {row['data_note']}")

text = "\n".join(lines) + "\n"
print(text)
open("docs/evaluation_v1_summary.md", "w", encoding="utf-8").write(text)
print("Written: docs/evaluation_v1_summary.md")
