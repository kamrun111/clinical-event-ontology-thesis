# Competency questions (held-out set)

Three questions written on 2026-11-01 together with the development set, but
NOT used to design ontology v1 and NOT run until step 8. Their wording must not
be changed after any result is seen. If possible, at least two are reviewed or
rewritten by another person before step 8 (record who and when below).

Reviewer and date: none. The questions were written by the author and were not reviewed by another person.

## H1 (level 1)

- Question: Which patients have more than one admission?
- Tables: admissions
- Expected answer: one row per patient (subject_id, number of admissions).
- First run: 2026-11-02 (step 8D), ontology v2, MIMIC-IV demo 2.2. SQL and SPARQL give the same result: 48 rows (patients). Answered.

## H2 (level 2)

- Question: For each admission, how much time passed between the admission time
  and the first laboratory event of that admission?
- Tables: admissions, labevents
- Expected answer: one row per admission that has lab events (hadm_id, time
  difference in minutes).
- Data notes: lab events without hadm_id are not used. A negative difference is
  reported, not corrected.
- First run: 2026-11-02 (step 8D), ontology v2, MIMIC-IV demo 2.2. SQL and SPARQL give the same result: 252 rows (admissions). Answered.

## H3 (level 3)

- Question: For each ICU stay, how many medication records with a delayed status
  were recorded during the stay (between its start and end time, same admission)?
- Tables: icustays, emar
- Expected answer: one row per ICU stay (stay_id, count).
- Data notes: which statuses count as delayed is fixed in the status mapping.
- First run: 2026-11-02 (step 8D), ontology v2, MIMIC-IV demo 2.2. SQL and SPARQL give the same result: 140 rows (ICU stays). Answered.
