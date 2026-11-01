# Checks the status mapping against the real emar data.
# Run from the project folder:   python etl\check_status_mapping.py

import duckdb

con = duckdb.connect("database/demo.duckdb", read_only=True)

# Every emar record gets a group. Empty values become 'unknown'.
# A text that is not in the mapping file becomes 'UNMAPPED' (this must not happen).
sql = """
    SELECT
        CASE
            WHEN e.event_txt IS NULL OR TRIM(e.event_txt) = '' THEN 'unknown'
            WHEN m.status_group IS NULL THEN 'UNMAPPED'
            ELSE m.status_group
        END AS status_group,
        COUNT(*) AS records
    FROM emar e
    LEFT JOIN read_csv_auto('etl/emar_status_mapping.csv') m
           ON TRIM(e.event_txt) = m.status_text
    GROUP BY 1
    ORDER BY records DESC
"""
for group, records in con.execute(sql).fetchall():
    print(f"{group:12} {records}")

con.close()