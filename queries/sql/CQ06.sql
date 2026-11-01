-- CQ6: How many laboratory events were recorded during each ICU stay?
-- A lab event counts if it has the same admission as the stay and its time is between the
-- start and the end of the stay, both ends included (intime <= charttime <= outtime).
-- Answer: one row per ICU stay, also with count 0.
SELECT s.stay_id, COUNT(l.labevent_id) AS lab_events
FROM icustays s
JOIN admissions a ON a.hadm_id = s.hadm_id
LEFT JOIN labevents l
       ON l.hadm_id = s.hadm_id
      AND l.charttime >= s.intime
      AND l.charttime <= s.outtime
GROUP BY s.stay_id
ORDER BY s.stay_id;
