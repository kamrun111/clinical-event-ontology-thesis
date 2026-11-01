\# emar status mapping



Written on 2026-11-01, before the graph builder and before any test.

The data is in etl/emar\_status\_mapping.csv. The SQL queries and the graph

builder both read that file, so both use exactly the same groups.



\## Why a mapping is needed



emar.event\_txt has 43 different texts plus empty values. Many are not medication

doses (flushes, infusion stops, assessments). The questions CQ4, CQ7 and H3

need to tell doses given, delayed and not given apart from the rest. The

result is stored in the property hasStatus (decision D2 in

docs/ontology\_design.md).



\## Rules



1\. Leading and trailing spaces are removed first (the data has "Delayed " and

&#x20;  " in Other Location").

2\. Each text belongs to exactly one group.

3\. Empty or missing text becomes "unknown". Nothing is invented.

4\. A text that is not in the mapping file becomes "other" and is counted in a

&#x20;  warning. This must not happen with the demo data.

5\. If a text says both delayed and something else (for example "Delayed

&#x20;  Administered"), delay takes precedence: the group is "delayed".



\## Groups



| Group | Meaning | Texts | Records in the demo |

|---|---|---|---|

| administered | a dose was given or applied | 7 | 23,500 |

| delayed | the record is a delay (any text starting with "Delayed") | 7 | 222 |

| not\_given | a dose that should have been given or applied was not | 5 | 3,682 |

| other | everything else (flush, confirm, assess, infusion start, stop, restart, rate change, removal, reconciliation, location only) | 24 | 8,120 |

| unknown | the status text is empty | - | 311 |



\## Choices that can be questioned



These are mapping choices (cause category 2 in the evaluation protocol), not

facts.



\- "administered" is narrow: only texts with "Administered" or "Applied". Infusion

&#x20; records such as "Started" and "Restarted" are in "other", because they mark

&#x20; the start of an infusion, not a single dose.

\- "Delayed Administered" is "delayed", not "administered". Therefore CQ7

&#x20; (administered before the ICU stay) does not count it, and H3 (delayed) does.

\- "Hold Dose", "Not Applied" and "Not Started" are "not\_given", because a dose

&#x20; was planned and did not happen.

\- Negations of other actions ("Not Flushed", "Not Confirmed", "Not Stopped",

&#x20; "Not Removed", "Not Assessed", "Infusion Reconciliation Not Done") are "other".

\- Flushes are "other", because they are not a medication dose.

\- "in Other Location" alone says only where the record was made, so it is "other".

