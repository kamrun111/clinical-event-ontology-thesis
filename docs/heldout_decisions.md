# Decisions for the held-out questions H1 to H3

Written on 2026-11-02, before any of the three questions was run on the MIMIC-IV
demo data. The wording of the questions (docs/heldout_questions.md) is not
changed. This file fixes how the wording is read, like docs/query_decisions.md
does for CQ1 to CQ9. The SQL queries (queries/sql/H1.sql to H3.sql) and the
SPARQL queries (queries/sparql_v2/H1.rq to H3.rq) must both follow it.

## Status of the review

Review of the held-out questions by another person: none. The questions were
written by the author and were not reviewed by another person (see
docs/heldout_questions.md, field "Reviewer and date").

## Rules for this step

- Ontology v2 is frozen (tag v2-frozen). If a held-out question cannot be answered,
  that is recorded as a result. The ontology is not changed to fix it.
- The queries are written once. They are not rewritten after seeing a result,
  except for an error that is documented with its cause.
- The general rules of docs/query_decisions.md apply (status groups from
  etl/emar_status_mapping.csv after trimming, events without hadm_id belong to no
  admission, normalization of the protocol).

## Per question

| Question | Decision |
|---|---|
| H1 | The number is the number of admissions of the patient. One row per patient with at least two admissions: subject_id, admissions. |
| H2 | The first lab event of an admission is the lab event with the earliest charttime among the lab events of that admission. Lab events without hadm_id or without a time are not used. The time difference is in minutes (seconds divided by 60), not rounded, and a negative value is reported as it is. One row per admission with at least one timed lab event: hadm_id, minutes_to_first_lab. |
| H3 | "Delayed" is the status group delayed. "During the stay" means intime <= charttime <= outtime, both ends included, and the same hadm_id (same rule as CQ6). One row per ICU stay whose admission exists, also with count 0: stay_id, delayed_records. |

## What is expected from ontology v2

- H1 needs only the link from patient to admission.
- H2 needs the admission interval, the link from admission to its events, the
  event class and the event time. It also needs a subtraction of two timestamps.
  The ontology holds both times, so the information is there. Whether the query
  language and the tool can calculate the difference is part of the test.
- H3 needs the ICU stay interval, the link to events, the status and the time,
  like CQ6.
- None of the three needs one of the properties added in v2 (C1 to C3). The
  results therefore show whether the ontology works for questions it was not
  designed for. They do not show an effect of the three changes.

## Order of work

1. SQL queries and the check against the raw files (step 8D, part 1).
2. SPARQL queries, written without looking at the SQL results (part 2).
3. Comparison, status and rating of each question (part 3). The field "First run"
   in docs/heldout_questions.md is filled in at the end.

Correction on 2026-11-04: the section "Status of the review" said that the review
was "to be filled in by the author before submission". It now states the final
fact: no other person reviewed the questions. The rules and the decisions did not
change.
