# Query decisions for CQ1 to CQ9

Written on 2026-11-01, before the first comparison of SQL and SPARQL. They fix how
the wording of each question is read. The SQL queries (queries/sql/) and the SPARQL
queries (queries/sparql/) must both follow this file. The questions
(docs/competency_questions.md) keep their wording.

## All questions

- SQL runs on database/demo.duckdb, SPARQL on rdf_graphs/graph_v1.ttl together with
  ontology/ontology_v1.ttl (frozen).
- Status groups come from etl/emar_status_mapping.csv, after trimming the text.
- A lab or medication event without hadm_id belongs to no admission and is not
  counted in any per-admission or per-stay result.
- Results are compared after the normalization of docs/evaluation_protocol.md.

## Per question

| Question | Decision |
|---|---|
| CQ1 | One row per admission: subject_id, hadm_id, admittime. |
| CQ2 | One row per ICU stay whose admission exists: hadm_id, stay_id, intime, outtime. |
| CQ3 | One row per admission with at least one lab event: hadm_id, count. Admissions with no lab event are not listed. |
| CQ4 | "Not given" = status group not_given. One row per admission with at least one such record: hadm_id, count. |
| CQ5 | The test name is the trimmed label of the lab item. Items with the same label form one test type; items without a label are left out. The count includes events without a number. The average uses only events with a number; a name with no number has no average. |
| CQ6 | A lab event is in a stay if it has the same hadm_id and intime <= charttime <= outtime (both ends included). One row per ICU stay, also with count 0. |
| CQ7 | "Administered" = status group administered ("Delayed Administered" is in group delayed and is not counted). "Before" is strict: charttime < start. With several ICU stays, the earliest intime is used. One row per admission that has an ICU stay, also with count 0. |
| CQ8 | Only events with a number and both reference limits can be judged. Outside = below the lower or above the upper limit. One row per lab event: labevent_id, value, unit, lower, upper. |
| CQ9 | Death in the hospital = hospital_expire_flag = 1. One row per admission that also has an ICU stay: hadm_id, subject_id. |

## Known points

- CQ5 groups by name, not by item. Two items with the same name (for example in
  different fluids) are merged. The graph can do the same through the label.
- CQ8 and CQ9 need information that ontology v1 has no property for (reference
  limits, death in hospital). Whether this makes them "not answered" is decided by
  the test, not here.
