\# ETL rules for graph\_v1



Written on 2026-11-01, before etl/build\_graph.py exists and before any test.

They follow the frozen ontology (tag v1-frozen), docs/ontology\_design.md,

docs/emar\_status\_mapping.md and docs/lab\_alignment.md. These rules do not change

the ontology.



\## 1. Namespaces and URIs



\- ex: http://example.org/mimic/ontology#

\- d:  http://example.org/mimic/data/

\- Every id is percent-encoded when it becomes part of a URI.



| Resource | URI | Created from |

|---|---|---|

| Patient | d:patient/{subject\_id} | each distinct subject\_id in admissions |

| Admission | d:admission/{hadm\_id} | each row of admissions |

| ICU stay | d:icustay/{stay\_id} | each row of icustays |

| Lab event | d:labevent/{labevent\_id} | each row of labevents |

| Medication event | d:medevent/{emar\_id} | each row of emar |

| Event type (lab) | d:eventtype/lab/{itemid} | each row of d\_labitems, plus any itemid used in labevents but missing there |

| Event type (medication) | d:eventtype/med/{medication text, percent-encoded} | each distinct non-empty medication text |

| Source table | d:source/{table name} | admissions, icustays, labevents, emar, d\_labitems |



Refinement of the design table: the medication type URI uses the percent-encoded

text (the text is free and can contain slashes and brackets). The ontology does

not change.



\## 2. Types and links



| What | Triple |

|---|---|

| Patient | d:patient/x a ex:Patient |

| Patient to admission | patient ex:hasAdmission admission, from admissions.subject\_id |

| Admission | a ex:Admission |

| Admission to ICU stay | admission ex:hasICUStay stay, from icustays.hadm\_id |

| ICU stay | a ex:ICUStay |

| Lab event | a ex:LabEvent |

| Medication event | a ex:MedicationEvent |

| Admission to event | admission ex:hasEvent event, only if the event has a hadm\_id that exists in admissions |

| Event to type | event ex:hasType type |

| Event to source | lab event ex:originatesFrom d:source/labevents; medication event ex:originatesFrom d:source/emar |



Events are typed only as LabEvent or MedicationEvent. ClinicalEvent has no

direct instances, so queries about ClinicalEvent use the subclass path

(rdfs:subClassOf\*).



\## 3. Time



Admissions and ICU stays get an OWL-Time interval:



\- admission: d:admission/{hadm\_id} time:hasTime d:admission/{hadm\_id}/interval

\- interval: a time:Interval, time:hasBeginning .../interval/begin,

&#x20; time:hasEnd .../interval/end

\- begin and end: a time:Instant, with time:inXSDDateTime "..."^^xsd:dateTime

\- admission begin = admittime, end = dischtime

\- ICU stay: the same pattern under d:icustay/{stay\_id}, begin = intime,

&#x20; end = outtime



time:inXSDDateTime is used because the data has no time zone

(time:inXSDDateTimeStamp would need one).



Events get ex:hasTime = charttime (both lab and medication events).

scheduletime and storetime of emar are not represented.



Writing timestamps: ISO 8601 without time zone and without fractions, for

example "2110-04-12T08:00:00", with datatype xsd:dateTime. The dates are shifted

by the data provider and are not real.



\## 4. Values



\- ex:hasValue = valuenum, with datatype xsd:decimal. The number is written from

&#x20; its shortest exact decimal text (4.2 stays 4.2), never in exponent form. A

&#x20; value that is not a finite number is left out.

\- ex:hasUnit = valueuom as a plain string.

\- Lab events without a number or without a unit simply have no hasValue or no

&#x20; hasUnit.



\## 5. Missing values



\- A missing value means: the property is not written. Nothing is invented and no

&#x20; placeholder is used.

\- Empty text (empty or only spaces) counts as missing. Text is trimmed first.

\- Exception: hasStatus. An empty event\_txt gives hasStatus "unknown", as fixed in

&#x20; docs/emar\_status\_mapping.md.

\- Lab or medication event without hadm\_id: the event is created with its type,

&#x20; time, value and source, but no admission has an ex:hasEvent link to it.

\- Event with a hadm\_id that does not exist in admissions: treated like the case

&#x20; above, and counted in the report.

\- A lab event whose itemid is not in d\_labitems: its event type is created

&#x20; without a label, and counted in the report.



\## 6. Medication events



\- ex:hasStatus = the group from etl/emar\_status\_mapping.csv, after trimming the

&#x20; text. A text not in the file becomes "other" and is counted in the report.

\- ex:hasType = the event type of the trimmed medication text. No hasType when the

&#x20; text is empty. The event type has rdfs:label = the trimmed text and no code.

&#x20; Medication names are free text and are not aligned to a vocabulary.



\## 7. Lab event types and LOINC



\- Each event type of a lab item has rdfs:label = d\_labitems.label (when not empty).

\- ex:hasLOINCCode is written only for the five items of docs/lab\_alignment.md:

&#x20; 50971 = 2823-3, 50983 = 2951-2, 50912 = 2160-0, 51222 = 718-7, 50931 = 2345-7.

&#x20; All other lab items have no code. The number of coded items is counted in

&#x20; the report.



\## 8. What is not represented



Everything that is not mentioned above: reference ranges, flags, comments,

priority, deathtime and discharge data, careunits, order provider, specimen,

and the other columns of the five tables.



\## 9. Determinism and size



\- The graph content is the same on every run. Two runs must give the same number

&#x20; of statements.

\- No data is dropped to make the build faster. If the build is too slow or too

&#x20; large, that is reported and decided separately.

\- The graph file rdf\_graphs/graph\_v1.ttl is not committed.



\## 10. Checks (implemented in step 3C and 3D)



| Check | Expected |

|---|---|

| Patients | = distinct subject\_id in admissions |

| Admissions | = rows of admissions (275) |

| ICU stays | = rows of icustays (140) |

| Lab events | = rows of labevents (107,727) |

| Medication events | = rows of emar (35,835) |

| Lab event types | = rows of d\_labitems (1,622) plus counted extras |

| URIs | all unique, no resource defined twice |

| Links | every ICU stay is linked from exactly one admission; every hasEvent link points to an existing event |

| Counted in the report | events without admission, lab events with an unknown itemid, unmapped status texts, medication events without type |

