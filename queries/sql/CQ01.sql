-- CQ1: Which admissions does each patient have? Return patient, admission and admission time.
-- Answer: one row per admission.
SELECT subject_id, hadm_id, admittime
FROM admissions
ORDER BY subject_id, hadm_id;
