-- CQ3: How many laboratory events does each admission have?
-- Answer: one row per admission that has at least one lab event.
-- Lab events without hadm_id belong to no admission and are not counted here.
SELECT l.hadm_id, COUNT(*) AS lab_events
FROM labevents l
JOIN admissions a ON a.hadm_id = l.hadm_id
GROUP BY l.hadm_id
ORDER BY l.hadm_id;
