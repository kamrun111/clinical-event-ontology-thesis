-- CQ4: How many medication records with the status "not given" does each admission have?
-- "not given" = group not_given in etl/emar_status_mapping.csv (status text trimmed).
-- Answer: one row per admission that has at least one such record.
-- Run from the project folder (the mapping file path is relative).
SELECT e.hadm_id, COUNT(*) AS not_given_records
FROM emar e
JOIN read_csv_auto('etl/emar_status_mapping.csv') m ON TRIM(e.event_txt) = m.status_text
JOIN admissions a ON a.hadm_id = e.hadm_id
WHERE m.status_group = 'not_given'
GROUP BY e.hadm_id
ORDER BY e.hadm_id;
