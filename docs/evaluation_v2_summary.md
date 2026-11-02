# Evaluation summary (ontology v1 and v2)

Sources: results/evaluation_v1.csv, results/evaluation_v2.csv

## Development questions: v1 against v2

| Group | Questions | Answered | Partly answered | Not answered | Data unavailable | Coverage |
|---|---|---|---|---|---|---|
| Ontology v1 | 9 | 7 | 0 | 2 | 0 | 77.8% |
| Ontology v2 | 9 | 9 | 0 | 0 | 0 | 100.0% |

## Ontology v2: all questions

| Group | Questions | Answered | Partly answered | Not answered | Data unavailable | Coverage |
|---|---|---|---|---|---|---|
| All | 12 | 12 | 0 | 0 | 0 | 100.0% |
| Development | 9 | 9 | 0 | 0 | 0 | 100.0% |
| Held-out | 3 | 3 | 0 | 0 | 0 | 100.0% |
| L1 | 3 | 3 | 0 | 0 | 0 | 100.0% |
| L2 | 4 | 4 | 0 | 0 | 0 | 100.0% |
| L3 | 5 | 5 | 0 | 0 | 0 | 100.0% |

## Questions whose status changed between v1 and v2

- CQ8: not answered (v1) -> answered (v2)
- CQ9: not answered (v1) -> answered (v2)

The held-out questions were run for the first time on ontology v2. Their queries
use no property added in v2, so ontology v1 gives the same answers. This was
checked by tests/test_heldout_v2.py (the queries do not mention the new
properties). The queries were not run on graph v1.
