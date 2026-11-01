-- CQ5: For each laboratory test type (by name), how many lab events exist and what is the
-- average numeric value?
-- The test name is the label of the lab item (trimmed). Items with the same label are one
-- test type. Items without a label are left out.
-- The count includes events without a number; the average uses only events with a number.
-- A name with no numeric value at all has no average (NULL).
SELECT TRIM(d.label) AS label,
       COUNT(*)       AS lab_events,
       AVG(l.valuenum) AS average_value
FROM labevents l
JOIN d_labitems d ON d.itemid = l.itemid
WHERE d.label IS NOT NULL AND TRIM(d.label) <> ''
GROUP BY TRIM(d.label)
ORDER BY label;
