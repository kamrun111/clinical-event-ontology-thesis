-- H1: Which patients have more than one admission?
-- Count = number of admissions of the patient.
-- Answer: one row per patient with at least two admissions (subject_id, admissions).
SELECT subject_id, COUNT(*) AS admissions
FROM admissions
GROUP BY subject_id
HAVING COUNT(*) > 1
ORDER BY subject_id;
