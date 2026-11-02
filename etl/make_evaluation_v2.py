# Step 8: writes results/evaluation_v2.csv (the rating of the 12 questions on ontology v2).
#
# Run from the project folder:   python etl\make_evaluation_v2.py
# Then run:                      python etl\summarize_evaluation_v2.py
#
# The ratings are the ones agreed for step 8: the evidence is in
# results/cq_comparison_v2.csv, results/raw_check_v1.csv (SQL equals the raw files),
# results/heldout_comparison_v2.csv and results/raw_check_heldout_v2.csv.

import csv
import os

dev = "cq_comparison_v2.csv: match; raw_check_v1.csv: match"
held = "heldout_comparison_v2.csv: match; raw_check_heldout_v2.csv: match"

header = ["question", "set", "level", "status", "representability",
          "query_correctness", "data_availability", "data_note", "evidence"]

rows = [
    ["CQ1", "development", "L1", "answered", "yes", "correct", "yes", "", dev],
    ["CQ2", "development", "L1", "answered", "yes", "correct", "yes",
     "Only 128 of 275 admissions have an ICU stay; the others correctly give no row.", dev],
    ["CQ3", "development", "L2", "answered", "yes", "correct", "yes, with gaps",
     "26.4% of lab events have no hadm_id and cannot be counted for any admission.", dev],
    ["CQ4", "development", "L2", "answered", "yes", "correct", "yes, with gaps",
     "2.8% of medication records have no hadm_id and cannot be counted for any admission.", dev],
    ["CQ5", "development", "L2", "answered", "yes", "correct", "yes, with gaps",
     "11.6% of lab events have no number; they are counted but not averaged.", dev],
    ["CQ6", "development", "L3", "answered", "yes", "correct", "yes",
     "Lab events are linked to ICU stays only through admission and time window.", dev],
    ["CQ7", "development", "L3", "answered", "yes", "correct", "yes",
     "Status groups come from the manual mapping of event_txt.", dev],
    ["CQ8", "development", "L3", "answered", "yes", "correct", "yes, with gaps",
     "Answered with ontology v2 (C1, C2). 17.4% of lab events have no limits and are excluded. 39,091 events outside the range.", dev],
    ["CQ9", "development", "L3", "answered", "yes", "correct", "yes",
     "Answered with ontology v2 (C3). 15 admissions.", dev],
    ["H1", "held-out", "L1", "answered", "yes", "correct", "yes",
     "48 patients. Uses no property added in v2.", held],
    ["H2", "held-out", "L2", "answered", "yes", "correct", "yes",
     "252 admissions. Both timestamps are in the graph. SPARQL 1.1 cannot subtract timestamps, "
     "so the query uses an RDFLib extension and a conversion into minutes "
     "(limit of the query language and the tool, not of the ontology).", held],
    ["H3", "held-out", "L3", "answered", "yes", "correct", "yes",
     "140 ICU stays. Delayed statuses come from the manual mapping of event_txt.", held],
]

os.makedirs("results", exist_ok=True)
with open("results/evaluation_v2.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)

print(f"Written: results/evaluation_v2.csv ({len(rows)} questions)")
