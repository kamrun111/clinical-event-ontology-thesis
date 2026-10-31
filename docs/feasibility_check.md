# Feasibility check (MIMIC-IV demo)

| Question | What is counted | Cases | Result |
|---|---|---|---|
| CQ1 | admissions | 275 | OK |
| CQ2 | ICU stays that belong to a known admission | 140 | OK |
| CQ3 | admissions that have at least one lab event | 252 | OK |
| CQ4 | admissions with a medication record whose status starts with 'Not Given' | 153 | OK |
| CQ5 | lab test names that have at least one event | 424 | OK |
| CQ6 | ICU stays with at least one lab event during the stay | 139 | OK |
| CQ7 | admissions with an 'Administered' record before the first ICU stay began | 47 | OK |
| CQ8 | lab events with a value outside the reference range | 39091 | OK |
| CQ9 | admissions that ended in death in hospital and had an ICU stay | 15 | OK |
| H1 | patients with more than one admission | 48 | OK |
| H2 | admissions that have a lab event after the admission time | 245 | OK |
| H3 | ICU stays with a 'Delayed' medication record during the stay | 18 | OK |

## Extra facts

- H2: admissions whose first lab event is BEFORE the admission time: 40
- CQ7: admissions with more than one ICU stay: 9