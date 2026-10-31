\# Evaluation protocol



Written on 2026-10-31, before the first test run. Do not change the rules in

sections 3 to 6 after the first run. If a rule must change, add a dated note at

the end of this file and explain why.



\## 1. Purpose



This file fixes how every competency question (CQ) is judged, so the results do

not depend on my mood or on what the first run happens to show.



\## 2. Data



\- MIMIC-IV Clinical Database Demo, version and source in README.md

\- Tables: admissions, icustays, labevents, emar, d\_labitems

\- File checksums and data profile: docs/inspection\_report.md



\## 3. Status of a competency question



Each CQ gets exactly one status.



| Status | Meaning |

|---|---|

| Answered | The SPARQL result on the ontology graph equals the SQL result after normalization (section 5). |

| Partly answered | SPARQL returns part of the correct result, or only part of the question can be expressed in the ontology. |

| Not answered | The question cannot be expressed in the ontology, or the SPARQL result differs and the cause is the ontology. |

| Data unavailable | The source data does not contain the needed information. These questions are excluded from the coverage denominator. |



\## 4. Three separate measures



1\. Representability: can the ontology express what the question asks?

2\. Query correctness: does the SPARQL query return the same result as SQL?

3\. Data availability: does the source data contain the information at all?



A failure in one measure must not be blamed on another. Every non-answered

question gets one cause from section 7.



\## 5. How results are compared



SQL (DuckDB) gives the ground truth. SPARQL (RDFLib) result is compared with it

after these rules are applied to both sides.



\- Timestamps: text in the form YYYY-MM-DD HH:MM:SS. MIMIC dates are shifted by

&#x20; the data provider and have no time zone.

\- Numbers: compared with a tolerance of 0.000001. Counts are compared as

&#x20; exact integers.

\- IDs: compared as text (subject\_id, hadm\_id, stay\_id, itemid).

\- Text: leading and trailing spaces removed. Upper and lower case is kept.

\- Empty values: all empty values are treated as the same "no value".

\- Order: both results are sorted before comparing, unless the question asks

&#x20; for an order. Then the order must match exactly.

\- Duplicates: results are compared as lists of rows, so a duplicated row on one

&#x20; side is a difference.



\## 6. Empty results



A zero-row result is not automatically a failure.



\- SQL and SPARQL both return zero rows: counts as answered, but is marked

&#x20; "empty" and checked by hand to confirm that zero is the expected result.

\- Only one of them returns zero rows: this is a difference and is investigated.



\## 7. Cause of a gap



Each question that is not fully answered gets exactly one cause.



1\. Ontology gap: a class or property is missing or too coarse.

2\. Mapping or preprocessing choice: the ontology could express it, but my

&#x20;  mapping of the source data lost the information.

3\. ETL or query bug: the graph or a query is wrong.

4\. Source-data limitation: the information exists, but in a poor form

&#x20;  (for example missing hadm\_id).

5\. Unavailable information: the data does not contain it at all.



Only cause 1 can lead to a change of the ontology (section 9).



\## 8. Known data issues and fixed handling rules



These come from docs/inspection\_report.md. The same rule is used in SQL and in

SPARQL.



\- Lab events without hadm\_id (26.4 percent): these events belong to a patient

&#x20; but to no admission. Questions about admissions use only events with a

&#x20; hadm\_id. Every such question states this.

\- emar status: event\_txt has about 45 different values. Whitespace is trimmed

&#x20; first. Every value is assigned to administration, delay, not given or other

&#x20; in a mapping table (docs/emar\_status\_mapping.md, written in step 2). Empty

&#x20; values become "unknown".

\- Lab values: numeric questions use valuenum. Rows without valuenum are

&#x20; excluded and their number is reported.

\- LOINC: d\_labitems has no LOINC column. Only the few lab items used in the

&#x20; questions get a LOINC code, entered by hand and checked on loinc.org. The

&#x20; mapping is a documented choice of this thesis.

\- ICU link: a lab event belongs to an ICU stay only if it has the same hadm\_id

&#x20; and intime <= charttime <= outtime.

\- Dates: the dates (years 2110 to 2202) are shifted and not real.



\## 9. Rules for changing the ontology



\- Ontology v1 is frozen with the Git tag v1-frozen before the first test run.

\- After the first run, v2 may change only what an ontology gap (cause 1)

&#x20; requires. Every change gets an ID (C1, C2, ...) with the question, the reason,

&#x20; and the state before and after.

\- ETL and query bugs are fixed in the code. They are logged but are not

&#x20; ontology changes.

\- Fixing the graph or a query to make a test pass is not allowed unless the

&#x20; cause is a bug.



\## 10. Held-out questions



\- docs/heldout\_questions.md is written now but not run until step 8.

\- Their wording is not changed after seeing any result.

\- The first result of each held-out question is recorded in the run log.



\## 11. Reporting



\- Coverage = answered / (all questions minus data unavailable).

\- Partly answered is reported separately and never counted as answered.

\- The three measures of section 4 are reported separately.

\- Development and held-out questions are reported separately.



\## 12. Run log



| Date | Git commit | Ontology | Answered | Partly | Not answered | Data unavailable |

|---|---|---|---|---|---|---|

| | | | | | | |

