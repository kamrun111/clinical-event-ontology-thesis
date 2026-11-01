\# Lab alignment with LOINC



Written on 2026-11-01, before the graph builder and before any test.



\## Why



The demo has no LOINC column in d\_labitems (docs/inspection\_report.md). The

alignment is therefore a small manual mapping of five lab items, as a

lightweight alignment with a standard vocabulary. It is a documented choice of

this thesis, not information from the data. The codes are stored with the

property hasLOINCCode on the event type of each item.



\## Selection rule



Items that are frequent, have a number in at least 99 percent of their events,

have exactly one unit, and have a clear LOINC counterpart. The five items

below were chosen from docs/top\_lab\_items.txt.



\## Mapping



| itemid | MIMIC label | Fluid | Category | Unit in data | Events | LOINC code | LOINC name |

|---|---|---|---|---|---|---|---|

| 50971 | Potassium | Blood | Chemistry | mEq/L | 3,022 | 2823-3 | Potassium \[Moles/volume] in Serum or Plasma |

| 50983 | Sodium | Blood | Chemistry | mEq/L | 3,007 | 2951-2 | Sodium \[Moles/volume] in Serum or Plasma |

| 50912 | Creatinine | Blood | Chemistry | mg/dL | 3,003 | 2160-0 | Creatinine \[Mass/volume] in Serum or Plasma |

| 51222 | Hemoglobin | Blood | Hematology | g/dL | 2,787 | 718-7 | Hemoglobin \[Mass/volume] in Blood |

| 50931 | Glucose | Blood | Chemistry | mg/dL | 2,711 | 2345-7 | Glucose \[Mass/volume] in Serum or Plasma |



\## Checks on loinc.org



Each code was looked up at https://loinc.org/<code> (for example

https://loinc.org/2823-3). Name, component, property and system were compared

with the MIMIC item.



| LOINC code | Checked on | Result |

|---|---|---|

| 2823-3 | | |

| 2951-2 | | |

| 2160-0 | | |

| 718-7 | | |

| 2345-7 | | |



\## Coverage (reported in the final table)



\- Items with a code: 5 of the 1,622 rows of d\_labitems.

\- Events with a code: 14,530 of 107,727 lab events (13.5 percent).

\- All other lab items have no LOINC code. Medication names are free text and

&#x20; are not aligned.



\## Limits



\- MIMIC gives "Blood" and does not say serum, plasma or whole blood. The match

&#x20; to the LOINC system is a judgement.

\- The alignment shows that the ontology can carry standard codes. It does not

&#x20; show that all lab items can be aligned.

\- LOINC is copyrighted by the Regenstrief Institute. The thesis must follow the

&#x20; LOINC license terms and state the required acknowledgement (see loinc.org).

