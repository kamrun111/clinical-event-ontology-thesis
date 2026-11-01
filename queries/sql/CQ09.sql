-- CQ9: Which admissions ended with the death of the patient in the hospital and also had an
-- ICU stay?
-- Death in the hospital = hospital_expire_flag = 1.
-- Answer: one row per admission.
SELECT DISTINCT a.hadm_id, a.subject_id
FROM admissions a
JOIN icustays s ON s.hadm_id = a.hadm_id
WHERE a.hospital_expire_flag = 1
ORDER BY a.hadm_id;
