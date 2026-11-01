# Lab alignment with LOINC

Written on 2026-11-01, before the graph builder and before any test.

## Why

The demo has no LOINC column in d_labitems (docs/inspection_report.md). The
alignment is therefore a small manual mapping of five lab items, as a
lightweight alignment with a standard vocabulary. It is a documented choice of
this thesis, not information from the data. The codes are stored with the
property hasLOINCCode on the event type of each item.

## Selection rule

Items that are frequent, have a number in at least 99 percent of their events,
have exactly one unit, and have a clear LOINC counterpart. The five items
below were chosen from docs/top_lab_items.txt.

## Mapping

| itemid | MIMIC label | Fluid | Category | Unit in data | Events | LOINC code | LOINC name |
|---|---|---|---|---|---|---|---|
| 50971 | Potassium | Blood | Chemistry | mEq/L | 3,022 | 2823-3 | Potassium [Moles/volume] in Serum or Plasma |
| 50983 | Sodium | Blood | Chemistry | mEq/L | 3,007 | 2951-2 | Sodium [Moles/volume] in Serum or Plasma |
| 50912 | Creatinine | Blood | Chemistry | mg/dL | 3,003 | 2160-0 | Creatinine [Mass/volume] in Serum or Plasma |
| 51222 | Hemoglobin | Blood | Hematology | g/dL | 2,787 | 718-7 | Hemoglobin [Mass/volume] in Blood |
| 50931 | Glucose | Blood | Chemistry | mg/dL | 2,711 | 2345-7 | Glucose [Mass/volume] in Serum or Plasma |

## Checks of the codes

Checked on loinc.org on 2026-11-01 by the author. For each code the page was opened
and the long common name, the status, the component, property and system, and the
example unit were compared with the MIMIC item. All five codes are active and match.

| LOINC code | Long common name | Status | System | Example unit | Unit in MIMIC |
|---|---|---|---|---|---|
| 2823-3 | Potassium [Moles/volume] in Serum or Plasma | Active | serum or plasma | mmol/L | mEq/L |
| 2951-2 | Sodium [Moles/volume] in Serum or Plasma | Active | serum or plasma | mmol/L | mEq/L |
| 2160-0 | Creatinine [Mass/volume] in Serum or Plasma | Active | serum or plasma | mg/dL | mg/dL |
| 718-7 | Hemoglobin [Mass/volume] in Blood | Active | whole blood | g/dL | g/dL |
| 2345-7 | Glucose [Mass/volume] in Serum or Plasma | Active | serum or plasma | mg/dL | mg/dL |

Notes:
- For potassium and sodium, mEq/L and mmol/L are numerically equal (single charge).
- MIMIC gives only "Blood" for the specimen. The match to serum or plasma
  (chemistry items) and whole blood (hematology item) is a judgement.
- The page of 718-7 notes that this code is the one included in the CBC panel,
  which fits the MIMIC hematology item.

## Coverage (reported in the final table)

- Items with a code: 5 of the 1,622 rows of d_labitems.
- Events with a code: 14,530 of 107,727 lab events (13.5 percent).
- All other lab items have no LOINC code. Medication names are free text and
  are not aligned.

## Limits

- MIMIC gives "Blood" and does not say serum, plasma or whole blood. The match
  to the LOINC system is a judgement.
- The alignment shows that the ontology can carry standard codes. It does not
  show that all lab items can be aligned.
- LOINC is copyright (c) Regenstrief Institute, Inc. See https://loinc.org/license.
  The thesis must follow the LOINC license terms and state the required
  acknowledgement.
