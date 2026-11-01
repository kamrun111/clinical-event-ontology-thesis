-- CQ8: Which laboratory events had a numeric value outside the reference range of the test,
-- and what was the unit?
-- Only events with a number and with both reference limits can be judged.
-- Outside = below the lower limit or above the upper limit.
-- Answer: one row per lab event.
SELECT labevent_id, valuenum, valueuom, ref_range_lower, ref_range_upper
FROM labevents
WHERE valuenum IS NOT NULL
  AND ref_range_lower IS NOT NULL
  AND ref_range_upper IS NOT NULL
  AND (valuenum < ref_range_lower OR valuenum > ref_range_upper)
ORDER BY labevent_id;
