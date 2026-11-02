# ETL rules for graph v2

Written on 2026-11-02, before graph v2 is built. These are the rules for the three
properties added in ontology v2 (docs/ontology_changelog.md). All other rules are
the rules of docs/etl_rules.md and do not change. Graph v1 and its builder
(etl/build_graph.py) stay as they are.

- Builder: etl/build_graph_v2.py
- Ontology: ontology/ontology_v2.ttl (tag v2-frozen)
- Output: rdf_graphs/graph_v2.ttl (not committed to Git) and docs/etl_report_v2.md

## The three additions

| Change | Property | Subject | Source column | Value in the graph |
|---|---|---|---|---|
| C1 | ex:hasReferenceRangeLower | lab event | labevents.ref_range_lower | xsd:decimal |
| C2 | ex:hasReferenceRangeUpper | lab event | labevents.ref_range_upper | xsd:decimal |
| C3 | ex:hasHospitalExpiryStatus | admission | admissions.hospital_expire_flag | xsd:boolean |

## Rules

1. **Missing means omitted.** If ref_range_lower or ref_range_upper is empty, the
   property is not written for that lab event. No placeholder, no zero. This is
   the same rule as for the other values (docs/etl_rules.md).
2. **Each limit stands alone.** A lab event may have only the lower limit, only the
   upper limit, both, or none. Each limit is written when it is present, even if
   the other one is missing. The queries decide what to do with one-sided limits.
3. **Number format.** The limits are written like hasValue: a finite number as
   xsd:decimal without exponent. NaN and infinity are treated as missing.
4. **Death in the hospital.** hospital_expire_flag = 1 gives true. Any other number
   (in the data: 0) gives false. An empty flag gives no property. The flag is
   written for every admission, because the column is filled for all admissions.
5. **No other source is used.** deathtime and the other columns are not read.
6. **Nothing else changes.** All counts of graph v1 (patients, admissions, ICU
   stays, lab events, medication events, types, links) must stay the same in
   graph v2. Graph v2 contains every statement of graph v1.

## Counts that the report must show

The builder writes these counters in docs/etl_report_v2.md. The tests of step 8B
compare them with the database.

| Counter | Meaning |
|---|---|
| lab_events_with_lower_limit | lab events that got C1 |
| lab_events_with_upper_limit | lab events that got C2 |
| admissions_expired_true | admissions with hospital_expire_flag = 1 (expected 15) |
| admissions_expired_false | admissions with hospital_expire_flag = 0 |
| admissions_without_expiry_flag | admissions with an empty flag (expected 0) |

## What these rules do not do

- They do not decide which lab events count as "outside the range". That is the
  job of the query for CQ8 (docs/query_decisions.md: only events with a number
  and both limits can be judged).
- They do not add the date of death.
