# Gap analysis of ontology v1

Written on 2026-11-02, after the evaluation of ontology v1 (step 5) and before any
change to the ontology. Ontology v1 stays untouched (Git tag v1-frozen).

Evidence used:
- results/evaluation_v1.csv (status of each question)
- results/cq_comparison_v1.csv (SQL against SPARQL)
- results/raw_check_v1.csv (SQL against the raw files)
- results/gap_evidence_v1.txt (raw data, ETL and graph for CQ8 and CQ9)
- docs/evaluation_protocol.md (the list of causes)

## 1. Summary

Seven of the nine questions were answered. Two were not answered. For each of
them the cause is an ontology gap.

| Question | Status | Cause | Action |
|---|---|---|---|
| CQ8 | not answered | ontology gap | add C1 and C2 |
| CQ9 | not answered | ontology gap | add C3 |

A source-data limitation remains for CQ8 (section 2). It is not an ontology
problem and no change is made for it.

The causes follow the list of the protocol: ontology gap, mapping or
preprocessing choice, ETL or query bug, source-data limitation, unavailable
information. Only an ontology gap changes the ontology.

## 2. CQ8: lab results outside the reference range

Question: Which laboratory events had a numeric value outside the reference range
of the test, and what was the unit?

What is in the raw data:
- labevents has the columns ref_range_lower and ref_range_upper.
- 88,999 of 107,727 lab events have both limits. 18,728 (17.4 percent) miss at
  least one limit.
- SQL finds 39,091 events outside their range. The calculation from the raw files
  gives the same 39,091 events (results/raw_check_v1.csv).

What is in the graph:
- A lab event has type, time, value, unit and source. It has no limits.
- Example: labevent 1 has the value 1.4 in the raw data and in the graph. The raw
  limits 0.9 and 1.1 are not in the graph.
- Ontology v1 has 10 properties, none for reference limits.
  etl/build_graph.py never reads the two columns.

Checking the other causes:

| Cause | Result |
|---|---|
| ETL bug | No. The ETL follows docs/etl_rules.md. It did not read the columns because ontology v1 has no property to put them in. |
| Query bug | No. No SPARQL query can be written without the limits. The SQL query agrees with the raw files. |
| Mapping or preprocessing choice | No. There is no mapping step for these columns. |
| Ontology gap | **Yes.** The question is inside the scope (lab events) and the data exists. |
| Source-data limitation | Partly. The 17.4 percent of events without limits cannot be judged. The question already excludes them, so they do not make it unanswerable. This part stays after the change. |

Conclusion: ontology gap. Changes C1 and C2 (section 4).

## 3. CQ9: death in the hospital

Question: Which admissions ended with the death of the patient in the hospital and
also had an ICU stay?

What is in the raw data:
- admissions has the column hospital_expire_flag. 15 of 275 admissions have the
  value 1.
- SQL finds 15 admissions that died and have an ICU stay. The calculation from the
  raw files gives the same 15.

What is in the graph:
- An admission has its patient, its interval, its ICU stays and its events. It has
  nothing about death (example in results/gap_evidence_v1.txt).
- Ontology v1 has no property for death in the hospital.
  etl/build_graph.py never reads hospital_expire_flag.

Checking the other causes:

| Cause | Result |
|---|---|
| ETL bug | No. Same reason as for CQ8. |
| Query bug | No. No SPARQL query can be written. |
| Mapping or preprocessing choice | No. |
| Ontology gap | **Yes.** The data exists and the question is inside the scope. |
| Source-data limitation | No. The flag is filled for every admission. (The column deathtime is filled for only 15 admissions, but the question uses the flag.) |

Conclusion: ontology gap. Change C3 (section 4).

## 4. Proposed changes for ontology v2

Three new properties. No new class, no change to an existing class or property.

| ID | Property | Domain | Range | Source column | Rule for the graph builder |
|---|---|---|---|---|---|
| C1 | hasReferenceRangeLower | LabEvent | xsd:decimal | labevents.ref_range_lower | If the value is missing, the property is omitted (same rule as for the other missing values). |
| C2 | hasReferenceRangeUpper | LabEvent | xsd:decimal | labevents.ref_range_upper | Same as C1. |
| C3 | hasHospitalExpiryStatus | Admission | xsd:boolean | admissions.hospital_expire_flag | 1 becomes true, 0 becomes false. |

Why the limits belong to the lab event and not to the test type: in MIMIC the
limits are stored with each lab event row, and they can differ between events of
the same test.

Why a boolean for C3: the question needs only "died in the hospital or not". The
date of death (deathtime) is not added because no question needs it.

Size: ontology v1 has 8 classes and 10 properties. Ontology v2 has 8 classes and
13 properties.

Expected effect, to be tested in step 8:
- CQ8: a SPARQL query can compare hasValue with the two limits. Events without
  both limits are excluded because the properties are missing for them.
- CQ9: a SPARQL query can filter admissions with hasHospitalExpiryStatus true that
  have an ICU stay.
- CQ1 to CQ7: no change. They must give the same results as before.

## 5. Observations on CQ1 to CQ7 (no change)

These questions were answered. The points below are recorded for the discussion in
the thesis. They do not justify an ontology change, because no question failed
because of them.

- The identifiers (subject_id, hadm_id, stay_id) exist only inside the URIs. The
  SPARQL queries cut them out of the URI. Ontology v1 has no identifier property.
- 26.4 percent of lab events (CQ3) and 2.8 percent of medication records (CQ4) have
  no hadm_id. They are not linked to any admission and are not counted. This is a
  source-data limitation.
- CQ5 identifies a test by its label. Items with the same label are one test type.
- Lab events reach ICU stays only through the admission and the time window (CQ6).
  The ontology has no direct link between a lab event and an ICU stay.
- CQ7 depends on the manual mapping of event_txt to status groups. hasStatus is a
  text value, not a controlled vocabulary.
- CQ6 and CQ7 take a few minutes in RDFLib. This is a property of the tool, not of
  the ontology.

## 6. What is not changed

- Nothing for CQ1 to CQ7.
- Nothing for the three held-out questions (docs/heldout_questions.md). They are run
  for the first time in step 8, on ontology v2.
- Nothing beyond C1 to C3. A property is added only because a failed question
  needs it.

## 7. Limits of this analysis

- The queries, the checks and this analysis were prepared by one author. No other
  person has checked them (see also docs/query_decisions.md).
- The analysis covers nine development questions. Other questions may show other
  gaps. The held-out questions are the first test of this.
- The numbers come from the MIMIC-IV demo (100 patients). The full data may differ.

Correction on 2026-11-04: the first limit in section 7 said that the decisions were
reviewed by the thesis author and that a second reader should check them. It now
says plainly that no other person has checked the queries and the analysis. The
results of this document did not change.
