# Final evaluation

Generated on 2026-11-04 by etl/make_final_table.py from the result files of
steps 5 and 8. All numbers are read from those files or calculated from the
MIMIC-IV demo database. Nothing is typed by hand.

## Table 1: Coverage (answered questions)

| Question set | Ontology | Questions | Answered | Partly answered | Not answered | Data unavailable | Coverage |
|---|---|---|---|---|---|---|---|
| Development | v1 | 9 | 7 | 0 | 2 | 0 | 77.8% |
| Development | v2 | 9 | 9 | 0 | 0 | 0 | 100.0% |
| Held-out | v2 | 3 | 3 | 0 | 0 | 0 | 100.0% |
| All | v2 | 12 | 12 | 0 | 0 | 0 | 100.0% |

Coverage = answered / (all - data unavailable).

## Table 2: The three measures

| Question set | Ontology | Representable | Query correct (SQL = SPARQL) | Data complete | Data usable with gaps | Data available in total |
|---|---|---|---|---|---|---|
| Development | v1 | 7 of 9 | 7 of 9 | 5 of 9 | 4 of 9 | 9 of 9 |
| Development | v2 | 9 of 9 | 9 of 9 | 5 of 9 | 4 of 9 | 9 of 9 |
| Held-out | v2 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |

- Representable: the ontology has what the question needs, so a SPARQL query can be written.
- Query correct: the SPARQL result equals the SQL result after normalization. SQL was in turn
  checked against the raw files. A question without a SPARQL query is not counted as correct.
- Data complete: the source data holds what the question needs, for all records.
- Data usable with gaps: the data holds what the question needs, but part of the records cannot
  be used (Table 4). The answer is correct for the records that can. Both columns together give
  the questions for which the data is available.

## Table 3: Size of the ontology and the graph

| | Ontology v1 | Ontology v2 |
|---|---|---|
| Classes | 8 | 8 |
| Properties | 10 | 13 |
| Statements in the graph | 919,678 | 1,097,951 |

Changes from v1 to v2 (docs/ontology_changelog.md), all caused by failed development questions:

| ID | New property | Question | Cause |
|---|---|---|---|
| C1 | hasReferenceRangeLower | CQ8 | ontology gap |
| C2 | hasReferenceRangeUpper | CQ8 | ontology gap |
| C3 | hasHospitalExpiryStatus | CQ9 | ontology gap |

## Table 4: Limits of the source data (MIMIC-IV demo)

| Limit | Records | Share | Effect |
|---|---|---|---|
| Lab events without hadm_id | 28,420 of 107,727 | 26.4% | not linked to any admission (CQ3) |
| Medication records without hadm_id | 1,006 of 35,835 | 2.8% | not linked to any admission (CQ4) |
| Lab events without a numeric value | 12,481 of 107,727 | 11.6% | counted, not averaged (CQ5) |
| Lab events without both reference limits | 18,728 of 107,727 | 17.4% | cannot be judged (CQ8) |
| Lab events with a LOINC code (5 items) | 14,530 of 107,727 | 13.5% | alignment is partial (docs/lab_alignment.md) |

## How to read these results

- The nine development questions were used to shape ontology v2. Their 100 percent on v2 is
  therefore expected and is not independent evidence.
- The three held-out questions are the independent test. They were run for the first time on
  ontology v2. Their queries use no property added in v2, so ontology v1 gives the same answers
  (checked in tests/test_heldout_v2.py, not run on graph v1). They show that v2 works for
  questions it was not designed for, not an effect of the three changes.
- Three questions are a small sample. The result does not show that the ontology answers
  clinical questions in general.
- The queries, the checks and the ratings were prepared by the same author with the help of
  Claude. Review of the held-out questions by another person: none (see docs/heldout_decisions.md).
- All numbers come from the MIMIC-IV demo (100 patients). The full data may differ.
