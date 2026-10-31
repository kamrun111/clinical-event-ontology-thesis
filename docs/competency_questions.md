# Competency questions (development set)

Nine questions used to design and test the ontology: 2 simple (L1), 3 medium (L2)
and 4 hard (L3). They were written on 2026-11-01 from the data profile in
docs/inspection_report.md and before any ontology or query exists.
Rules for judging them: docs/evaluation_protocol.md.

The fields "SQL check" and "Status" stay empty until the feasibility check
(end of step 1) and the first test run (step 6).

## Level 1 (simple): one link between two things

### CQ1
- Question: Which admissions does each patient have? Return patient, admission
  and admission time.
- Tables: admissions
- Expected answer: one row per admission (subject_id, hadm_id, admittime).
- Data notes: none known.
- SQL check:
- Status:

### CQ2
- Question: Which ICU stays belong to each admission? Return admission, ICU stay,
  start time and end time of the stay.
- Tables: admissions, icustays
- Expected answer: one row per ICU stay (hadm_id, stay_id, intime, outtime).
- Data notes: only 128 of 275 admissions have an ICU stay. Admissions without
  one are not part of the answer.
- SQL check:
- Status:

## Level 2 (medium): events grouped by admission or by type

### CQ3
- Question: How many laboratory events does each admission have?
- Tables: admissions, labevents
- Expected answer: one row per admission that has lab events (hadm_id, count).
- Data notes: 26.4 percent of lab events have no hadm_id and cannot be counted
  for any admission. Their number is reported separately.
- SQL check:
- Status:

### CQ4
- Question: How many medication records with the status "not given" does each
  admission have?
- Tables: admissions, emar
- Expected answer: one row per admission that has at least one such record
  (hadm_id, count).
- Data notes: event_txt has about 45 values. Which values count as "not given"
  is fixed in the status mapping (docs/emar_status_mapping.md). 2.8 percent of
  emar records have no hadm_id.
- SQL check:
- Status:

### CQ5
- Question: For each laboratory test type (by name), how many lab events exist
  and what is the average numeric value?
- Tables: labevents, d_labitems
- Expected answer: one row per test name (label, count, average of valuenum).
- Data notes: numeric values use valuenum, which is empty for 11.6 percent of
  lab events. Those rows count in the number of events but not in the average.
- SQL check:
- Status:

## Level 3 (hard): time, several event kinds, or information beyond the links

### CQ6
- Question: How many laboratory events were recorded during each ICU stay?
  A lab event counts if it has the same admission as the stay and its time is
  between the start and the end of the stay.
- Tables: icustays, labevents
- Expected answer: one row per ICU stay (stay_id, count).
- Data notes: labevents has no direct link to icustays, so the time window is
  the only link. Stays with zero lab events appear with count 0.
- SQL check:
- Status:

### CQ7
- Question: For each admission with an ICU stay, how many medication records
  with an administered status were recorded before the ICU stay began?
- Tables: icustays, emar
- Expected answer: one row per admission (hadm_id, count).
- Data notes: which statuses count as administered is fixed in the status
  mapping. If an admission has more than one ICU stay, the earliest start time
  is used.
- SQL check:
- Status:

### CQ8
- Question: Which laboratory events had a numeric value outside the reference
  range of the test, and what was the unit?
- Tables: labevents
- Expected answer: one row per lab event (labevent_id, valuenum, valueuom,
  lower limit, upper limit).
- Data notes: reference limits are empty for 17.4 percent of lab events. These
  events cannot be judged and are excluded.
- SQL check:
- Status:

### CQ9
- Question: Which admissions ended with the death of the patient in the
  hospital and also had an ICU stay?
- Tables: admissions, icustays
- Expected answer: one row per admission (hadm_id, subject_id).
- Data notes: death in the hospital is recorded with hospital_expire_flag = 1.
  deathtime is filled for only 15 of 275 admissions.
- SQL check:
- Status:
