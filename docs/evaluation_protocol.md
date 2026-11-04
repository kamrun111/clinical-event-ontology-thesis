# Evaluation protocol

Written on 2026-10-31, before the first test run. Do not change the rules in
sections 3 to 6 after the first run. If a rule must change, add a dated note at
the end of this file and explain why.

## 1. Purpose

This file fixes how every competency question (CQ) is judged, so the results do
not depend on my mood or on what the first run happens to show.

## 2. Data

- MIMIC-IV Clinical Database Demo, version and source in README.md
- Tables: admissions, icustays, labevents, emar, d_labitems
- File checksums and data profile: docs/inspection_report.md

## 3. Status of a competency question

Each CQ gets exactly one status.

| Status           | Meaning                                                                                                              |
| ---------------- | -------------------------------------------------------------------------------------------------------------------- |
| Answered         | The SPARQL result on the ontology graph equals the SQL result after normalization (section 5).                       |
| Partly answered  | SPARQL returns part of the correct result, or only part of the question can be expressed in the ontology.            |
| Not answered     | The question cannot be expressed in the ontology, or the SPARQL result differs and the cause is the ontology.        |
| Data unavailable | The source data does not contain the needed information. These questions are excluded from the coverage denominator. |

## 4. Three separate measures

1. Representability: can the ontology express what the question asks?
2. Query correctness: does the SPARQL query return the same result as SQL?
3. Data availability: does the source data contain the information at all?

A failure in one measure must not be blamed on another. Every non-answered
question gets one cause from section 7.

## 5. How results are compared

SQL (DuckDB) gives the ground truth. SPARQL (RDFLib) result is compared with it
after these rules are applied to both sides.

- Timestamps: text in the form YYYY-MM-DD HH:MM:SS. MIMIC dates are shifted by
  the data provider and have no time zone.
- Numbers: compared with a tolerance of 0.000001. Counts are compared as
  exact integers.
- IDs: compared as text (subject_id, hadm_id, stay_id, itemid).
- Text: leading and trailing spaces removed. Upper and lower case is kept.
- Empty values: all empty values are treated as the same "no value".
- Order: both results are sorted before comparing, unless the question asks
  for an order. Then the order must match exactly.
- Duplicates: results are compared as lists of rows, so a duplicated row on one
  side is a difference.

## 6. Empty results

A zero-row result is not automatically a failure.

- SQL and SPARQL both return zero rows: counts as answered, but is marked
  "empty" and checked by hand to confirm that zero is the expected result.
- Only one of them returns zero rows: this is a difference and is investigated.

## 7. Cause of a gap

Each question that is not fully answered gets exactly one cause.

1. Ontology gap: a class or property is missing or too coarse.
2. Mapping or preprocessing choice: the ontology could express it, but my
   mapping of the source data lost the information.
3. ETL or query bug: the graph or a query is wrong.
4. Source-data limitation: the information exists, but in a poor form
   (for example missing hadm_id).
5. Unavailable information: the data does not contain it at all.

Only cause 1 can lead to a change of the ontology (section 9).

## 8. Known data issues and fixed handling rules

These come from docs/inspection_report.md. The same rule is used in SQL and in
SPARQL.

- Lab events without hadm_id (26.4 percent): these events belong to a patient
  but to no admission. Questions about admissions use only events with a
  hadm_id. Every such question states this.
- emar status: event_txt has about 45 different values. Whitespace is trimmed
  first. Every value is assigned to administration, delay, not given or other
  in a mapping table (docs/emar_status_mapping.md, written in step 2). Empty
  values become "unknown".
- Lab values: numeric questions use valuenum. Rows without valuenum are
  excluded and their number is reported.
- LOINC: d_labitems has no LOINC column. Only the few lab items used in the
  questions get a LOINC code, entered by hand and checked on loinc.org. The
  mapping is a documented choice of this thesis.
- ICU link: a lab event belongs to an ICU stay only if it has the same hadm_id
  and intime <= charttime <= outtime.
- Dates: the dates (years 2110 to 2202) are shifted and not real.

## 9. Rules for changing the ontology

- Ontology v1 is frozen with the Git tag v1-frozen before the first test run.
- After the first run, v2 may change only what an ontology gap (cause 1)
  requires. Every change gets an ID (C1, C2, ...) with the question, the reason,
  and the state before and after.
- ETL and query bugs are fixed in the code. They are logged but are not
  ontology changes.
- Fixing the graph or a query to make a test pass is not allowed unless the
  cause is a bug.

## 10. Held-out questions

- docs/heldout_questions.md is written now but not run until step 8.
- Their wording is not changed after seeing any result.
- The first result of each held-out question is recorded in the run log.

## 11. Reporting

- Coverage = answered / (all questions minus data unavailable).
- Partly answered is reported separately and never counted as answered.
- The three measures of section 4 are reported separately.
- Development and held-out questions are reported separately.

## 12. Run log

| Date       | Git commit | Ontology | Questions                      | Answered | Partly | Not answered | Data unavailable |
| ---------- | ---------- | -------- | ------------------------------ | -------- | ------ | ------------ | ---------------- |
| 2026-11-02 | 02fe70e    | v1       | CQ1 to CQ9                     | 7        | 0      | 2 (CQ8, CQ9) | 0                |
| 2026-11-02 | 640725d    | v2       | CQ1 to CQ9                     | 9        | 0      | 0            | 0                |
| 2026-11-02 | 317ab4d    | v2       | H1 to H3 (held-out, first run) | 3        | 0      | 0            | 0                |

All runs on the MIMIC-IV demo 2.2. Details: docs/final_evaluation.md and
docs/heldout_questions.md.

## Notes

- 2026-11-04: Formatting of this file repaired (heading marks, underscores, line
  breaks). The wording of all rules is unchanged. Run log filled in.
