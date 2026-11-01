# Ontology v1: design

Written on 2026-11-01, before the ontology file and before any test. It uses
only the 9 development questions (docs/competency_questions.md) and the
alignment commitment (LOINC for a few lab items, PROV, OWL-Time). The held-out
questions were not used.

## 1. Namespaces and URIs

- Ontology terms: http://example.org/mimic/ontology# (prefix ex:)
- Data resources: http://example.org/mimic/data/ (prefix d:)

| Resource                | URI                                   | Source                                                   |
| ----------------------- | ------------------------------------- | -------------------------------------------------------- |
| Patient                 | d:patient/{subject_id}                | subject_id                                               |
| Admission               | d:admission/{hadm_id}                 | admissions.hadm_id                                       |
| ICU stay                | d:icustay/{stay_id}                   | icustays.stay_id                                         |
| Lab event               | d:labevent/{labevent_id}              | labevents.labevent_id                                    |
| Medication event        | d:medevent/{emar_id}                  | emar.emar_id                                             |
| Event type (lab)        | d:eventtype/lab/{itemid}              | d_labitems.itemid                                        |
| Event type (medication) | d:eventtype/med/{text without spaces} | emar.medication                                          |
| Source table            | d:source/{table name}                 | fixed: admissions, icustays, labevents, emar, d_labitems |

Rule: one source row becomes exactly one resource, and every URI is unique.

## 2. Classes (8)

| Class           | Meaning                                                           | Comes from                  |
| --------------- | ----------------------------------------------------------------- | --------------------------- |
| Patient         | a person                                                          | subject_id                  |
| Admission       | one hospital stay                                                 | admissions                  |
| ICUStay         | one stay on intensive care                                        | icustays                    |
| ClinicalEvent   | anything recorded during care (parent class, no direct instances) | -                           |
| LabEvent        | one lab measurement (subclass of ClinicalEvent)                   | labevents                   |
| MedicationEvent | one medication record (subclass of ClinicalEvent)                 | emar                        |
| EventType       | the kind of an event, such as a lab test                          | d_labitems, emar.medication |
| SourceTable     | the table a record came from                                      | 5 fixed resources           |

## 3. Properties (10)

| Property       | Domain          | Range         | Source                                                        |
| -------------- | --------------- | ------------- | ------------------------------------------------------------- |
| hasAdmission   | Patient         | Admission     | admissions.subject_id                                         |
| hasICUStay     | Admission       | ICUStay       | icustays.hadm_id                                              |
| hasEvent       | Admission       | ClinicalEvent | labevents.hadm_id, emar.hadm_id                               |
| hasType        | ClinicalEvent   | EventType     | labevents.itemid, emar.medication                             |
| originatesFrom | ClinicalEvent   | SourceTable   | the table of the record (sub-property of prov:wasDerivedFrom) |
| hasLOINCCode   | EventType       | xsd:string    | manual mapping, docs/lab_alignment.md                         |
| hasTime        | ClinicalEvent   | xsd:dateTime  | charttime                                                     |
| hasValue       | LabEvent        | xsd:decimal   | valuenum                                                      |
| hasUnit        | LabEvent        | xsd:string    | valueuom                                                      |
| hasStatus      | MedicationEvent | xsd:string    | event_txt, mapped (docs/emar_status_mapping.md)               |

Times of admissions and ICU stays use OWL-Time: each has an interval with a
beginning and an end instant (admittime/dischtime, intime/outtime).

## 4. Design decisions

D1. Admissions get an OWL-Time interval too, not only ICU stays. Reason: CQ1
needs the admission time and the ontology has no other property for it.

D2. hasStatus holds the mapped group (administered, delayed, not_given, other,
unknown), not the raw text. The mapping is a documented ETL choice. Reason:
CQ4, CQ7 need groups, and SQL and SPARQL must use the same groups.

D3. Lab and medication events without hadm_id (26.4 percent of labevents,
2.8 percent of emar) become resources but have no link to an admission, because
hasEvent starts at Admission. Reason: no development question needs another
link. This is a known limit of v1, not a hidden gap.

Other choices:

- hasTime is charttime for both event kinds. scheduletime and storetime of emar
  are not represented.
- Empty text values count as missing. Missing values are not stored and nothing
  is invented.

## 5. Which question needs what

| Question | Classes and properties needed                                           | Anything missing in v1?                 |
| -------- | ----------------------------------------------------------------------- | --------------------------------------- |
| CQ1      | Patient, hasAdmission, Admission interval                               | no                                      |
| CQ2      | Admission, hasICUStay, ICUStay interval                                 | no                                      |
| CQ3      | hasEvent, LabEvent                                                      | no                                      |
| CQ4      | hasEvent, MedicationEvent, hasStatus                                    | no                                      |
| CQ5      | LabEvent, hasType, EventType (label), hasValue                          | no                                      |
| CQ6      | hasICUStay, ICU interval, hasEvent, LabEvent, hasTime                   | no                                      |
| CQ7      | hasICUStay, ICU interval, hasEvent, MedicationEvent, hasStatus, hasTime | no                                      |
| CQ8      | LabEvent, hasValue, hasUnit                                             | reference range limits have no property |
| CQ9      | Admission, hasICUStay                                                   | death in hospital has no property       |

The two entries in the last column are noted now and are not changed. The test
decides whether they count as ontology gaps.

## 6. What v1 leaves out on purpose

Reference ranges, flags, comments and priority of lab events; death and
discharge information of admissions; scheduletime and storetime of emar;
medication codes (the names are free text); a link from a patient to events
without an admission.
