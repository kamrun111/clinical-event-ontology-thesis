-- CQ7: For each admission with an ICU stay, how many medication records with an administered
-- status were recorded before the ICU stay began?
-- "administered" = group administered in etl/emar_status_mapping.csv (status text trimmed).
-- If an admission has several ICU stays, the earliest start (intime) is used.
-- "before" is strict (charttime < start).
-- Answer: one row per admission with an ICU stay, also with count 0.
-- Run from the project folder (the mapping file path is relative).
WITH first_icu AS (
    SELECT s.hadm_id, MIN(s.intime) AS first_intime
    FROM icustays s
    JOIN admissions a ON a.hadm_id = s.hadm_id
    GROUP BY s.hadm_id
),
administered AS (
    SELECT e.emar_id, e.hadm_id, e.charttime
    FROM emar e
    JOIN read_csv_auto('etl/emar_status_mapping.csv') m ON TRIM(e.event_txt) = m.status_text
    WHERE m.status_group = 'administered'
)
SELECT f.hadm_id, COUNT(x.emar_id) AS administered_before_icu
FROM first_icu f
LEFT JOIN administered x
       ON x.hadm_id = f.hadm_id AND x.charttime < f.first_intime
GROUP BY f.hadm_id
ORDER BY f.hadm_id;
