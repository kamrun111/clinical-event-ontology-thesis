-- H3: For each ICU stay, how many medication records with a delayed status were
-- recorded during the stay (between its start and end time, same admission)?
-- "delayed" = group delayed in etl/emar_status_mapping.csv (status text trimmed).
-- "during" = intime <= charttime <= outtime (both ends included, as in CQ6).
-- Answer: one row per ICU stay whose admission exists, also with count 0
-- (stay_id, delayed_records).
-- Run from the project folder (the mapping file path is relative).
WITH delayed AS (
    SELECT e.emar_id, e.hadm_id, e.charttime
    FROM emar e
    JOIN read_csv_auto('etl/emar_status_mapping.csv') m ON TRIM(e.event_txt) = m.status_text
    WHERE m.status_group = 'delayed'
)
SELECT s.stay_id, COUNT(d.emar_id) AS delayed_records
FROM icustays s
JOIN admissions a ON a.hadm_id = s.hadm_id
LEFT JOIN delayed d
       ON d.hadm_id = s.hadm_id
      AND d.charttime >= s.intime
      AND d.charttime <= s.outtime
GROUP BY s.stay_id
ORDER BY s.stay_id;
