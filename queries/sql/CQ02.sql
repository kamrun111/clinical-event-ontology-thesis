-- CQ2: Which ICU stays belong to each admission? Return admission, ICU stay, start and end time.
-- Answer: one row per ICU stay whose admission exists.
SELECT s.hadm_id, s.stay_id, s.intime, s.outtime
FROM icustays s
JOIN admissions a ON a.hadm_id = s.hadm_id
ORDER BY s.hadm_id, s.stay_id;
