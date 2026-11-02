# Change log: ontology v1 to v2

Written on 2026-11-02, before ontology v2 exists. It lists every change between
ontology v1 (Git tag v1-frozen) and ontology v2 (Git tag v2-frozen, created at
the end of step 7). Each change comes from a failed development question
(docs/gap_analysis.md). Nothing is added for any other reason.

## Overview

| ID | Change | Type | Question | Evidence |
|---|---|---|---|---|
| C1 | New property hasReferenceRangeLower | datatype property | CQ8 | docs/gap_analysis.md, section 2 |
| C2 | New property hasReferenceRangeUpper | datatype property | CQ8 | docs/gap_analysis.md, section 2 |
| C3 | New property hasHospitalExpiryStatus | datatype property | CQ9 | docs/gap_analysis.md, section 3 |

Size: ontology v1 has 8 classes and 10 properties. Ontology v2 has 8 classes and
13 properties.

## C1: hasReferenceRangeLower

- Problem: CQ8 asks for lab results outside the reference range. Ontology v1 has
  no place for the lower limit, so the question was not answered.
- Change: add the datatype property ex:hasReferenceRangeLower.
- Domain: ex:LabEvent. Range: xsd:decimal.
- Label: "has reference range lower". Comment: "The lower limit of the reference
  range of a lab event (ref_range_lower). Not set when the limit is empty."
- Source: labevents.ref_range_lower.
- Rule for the graph builder: a number becomes an xsd:decimal. An empty value
  means the property is left out (same rule as for the other missing values).
- Why on the lab event and not on the event type: MIMIC stores the limits with
  each lab event, and they can differ between events of the same test.
- Expected effect: CQ8 can be written in SPARQL (step 8).
- Risk: 18,728 of 107,727 lab events (17.4 percent) have no limit and will not
  carry this property.

## C2: hasReferenceRangeUpper

- Problem: same as C1, for the upper limit.
- Change: add the datatype property ex:hasReferenceRangeUpper.
- Domain: ex:LabEvent. Range: xsd:decimal.
- Label: "has reference range upper". Comment: "The upper limit of the reference
  range of a lab event (ref_range_upper). Not set when the limit is empty."
- Source: labevents.ref_range_upper.
- Rule for the graph builder: same as C1.
- Expected effect: together with C1, CQ8 can compare hasValue with both limits.
- Risk: same as C1.

## C3: hasHospitalExpiryStatus

- Problem: CQ9 asks for admissions that ended with the death of the patient in the
  hospital. Ontology v1 has no place for this information, so the question was
  not answered.
- Change: add the datatype property ex:hasHospitalExpiryStatus.
- Domain: ex:Admission. Range: xsd:boolean.
- Label: "has hospital expiry status". Comment: "True if the patient died during
  this admission, false if not (hospital_expire_flag)."
- Source: admissions.hospital_expire_flag.
- Rule for the graph builder: 1 becomes true, 0 becomes false. In the demo the
  flag is 1 for 15 of 275 admissions.
- Expected effect: CQ9 can be written in SPARQL (step 8).
- Why a boolean and not the time of death: the question needs only "died or not".
  The column deathtime is not used because no question needs it.

## Not changed

- No new class and no change to an existing class.
- No change to any of the ten properties of v1, including their domain and range.
- No change for CQ1 to CQ7. They must give the same results as before (step 8).
- No change for the held-out questions. They are run for the first time in step 8.

## Versions

| Version | Git tag | File | Status |
|---|---|---|---|
| 1.0 | v1-frozen | ontology/ontology_v1.ttl | frozen, not changed |
| 2.0 | v2-frozen | ontology/ontology_v2.ttl | created in step 7B, frozen in step 7D |
