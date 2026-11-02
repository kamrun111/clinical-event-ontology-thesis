-- H2: For each admission, how much time passed between the admission time and the
-- first laboratory event of that admission?
-- First lab event = the lab event of the admission with the earliest charttime.
-- Lab events without hadm_id or without charttime are not used.
-- Time difference in minutes: seconds divided by 60, not rounded.
-- A negative difference (lab event before the admission time) is reported as it is.
-- Answer: one row per admission with at least one lab event that has a time
-- (hadm_id, minutes_to_first_lab).
SELECT a.hadm_id,
       DATE_DIFF('second', a.admittime, MIN(l.charttime)) / 60.0 AS minutes_to_first_lab
FROM admissions a
JOIN labevents l ON l.hadm_id = a.hadm_id
WHERE l.charttime IS NOT NULL
GROUP BY a.hadm_id, a.admittime
ORDER BY a.hadm_id;
