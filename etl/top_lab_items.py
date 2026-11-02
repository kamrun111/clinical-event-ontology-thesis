# Shows the most frequent lab items, to help choose which ones get a LOINC code.
# Run from the project folder:   python etl\top_lab_items.py
# Output: printed on screen and saved in docs/top_lab_items.txt

import duckdb

con = duckdb.connect("database/demo.duckdb", read_only=True)

# For each lab item: its name, fluid and category, how many events it has,
# how many events have a number (valuenum), and which unit(s) are used.
# MIN and the itemid in ORDER BY make the result the same on every run.
sql = """
    SELECT d.itemid,
           d.label,
           d.fluid,
           d.category,
           COUNT(*)                           AS events,
           COUNT(l.valuenum)                  AS with_number,
           COUNT(DISTINCT l.valueuom)         AS different_units,
           MIN(l.valueuom)                    AS example_unit
    FROM labevents l
    JOIN d_labitems d ON l.itemid = d.itemid
    GROUP BY d.itemid, d.label, d.fluid, d.category
    ORDER BY events DESC, d.itemid
    LIMIT 25
"""
table = con.execute(sql).fetchdf()
con.close()

text = table.to_string(index=False)
print(text)
open("docs/top_lab_items.txt", "w", encoding="utf-8").write(text)