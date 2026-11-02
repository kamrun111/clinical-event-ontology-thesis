# Step 8D: compare the SQL result and the SPARQL result of the three held-out
# questions H1, H2 and H3 on ontology v2 and graph v2.
#
# Run from the project folder:
#     pytest tests\test_heldout_v2.py -v
#
# For each question H1, H2, H3 the test
#   1. runs queries/sql/Hx.sql on database/demo.duckdb,
#   2. runs queries/sparql_v2/Hx.rq on ontology_v2.ttl + graph_v2.ttl,
#   3. normalizes both results (rules of docs/evaluation_protocol.md),
#   4. compares them as lists of rows.
#
# Result of a question:
#   passed  = SQL and SPARQL give the same rows ("match")
#   failed  = the rows differ ("differs"); the message shows examples
#   skipped = the .rq file has no query ("no query")
# A pass only means both queries agree. Whether they are right is checked
# by hand in step 4D.
#
# The summary is written to results/heldout_comparison_v2.csv (used in step 9).
# Loading the graph takes about 30 seconds; CQ06 and CQ07 take a few minutes.

import csv
import os
import re
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import duckdb
import pytest
from rdflib import Graph

ROOT = Path(__file__).parent.parent
NAMES = ["H1", "H2", "H3"]

# The properties added in v2 (C1, C2, C3). The held-out queries must not use them.
NEW_IN_V2 = ["hasReferenceRangeLower", "hasReferenceRangeUpper", "hasHospitalExpiryStatus"]

# One line per question, filled while the tests run
summary = {}


# ---------------------------------------------------------------------
# Loading (done once for all tests)
# ---------------------------------------------------------------------
@pytest.fixture(scope="module")
def g():
    graph = Graph()
    graph.parse(ROOT / "ontology" / "ontology_v2.ttl", format="turtle")
    graph.parse(ROOT / "rdf_graphs" / "graph_v2.ttl", format="turtle")
    return graph


@pytest.fixture(scope="module")
def db():
    # CQ04.sql reads etl/emar_status_mapping.csv with a relative path,
    # so the test works from the project folder.
    os.chdir(ROOT)
    con = duckdb.connect(str(ROOT / "database" / "demo.duckdb"), read_only=True)
    yield con
    con.close()


@pytest.fixture(scope="module", autouse=True)
def write_summary():
    yield
    os.makedirs(ROOT / "results", exist_ok=True)
    with open(ROOT / "results" / "heldout_comparison_v2.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["question", "result", "sql_rows", "sparql_rows", "seconds"])
        for name in NAMES:
            if name in summary:
                writer.writerow([name] + summary[name])


# ---------------------------------------------------------------------
# Normalization (docs/evaluation_protocol.md)
# ---------------------------------------------------------------------
def normalize_value(value):
    """Make one value comparable.

    - no value (None or empty text)  -> ""
    - timestamps                     -> YYYY-MM-DD HH:MM:SS
    - numbers (also ids, as text)    -> number with 6 decimals
    - other text                     -> trimmed text
    """
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")

    text = str(value).strip()
    if text == "":
        return ""
    if re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$", text):
        return text.replace("T", " ")
    try:
        return format(float(text), ".6f")
    except ValueError:
        return text


def normalize_rows(rows):
    """Normalize every value, then sort the rows (no question asks for an order)."""
    result = []
    for row in rows:
        result.append(tuple(normalize_value(value) for value in row))
    result.sort()
    return result


# ---------------------------------------------------------------------
# The test
# ---------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_sql_equals_sparql(name, g, db):
    sql_text = (ROOT / "queries" / "sql" / f"{name}.sql").read_text(encoding="utf-8")
    sparql_text = (ROOT / "queries" / "sparql_v2" / f"{name}.rq").read_text(encoding="utf-8")

    # A .rq file with only comment lines holds no query
    has_query = False
    for line in sparql_text.splitlines():
        if line.strip() != "" and not line.strip().startswith("#"):
            has_query = True

    sql_rows = normalize_rows(db.execute(sql_text).fetchall())

    if not has_query:
        summary[name] = ["no query", len(sql_rows), "", ""]
        pytest.skip(f"{name}: no SPARQL query (not expressible with ontology v2); SQL gives {len(sql_rows)} rows")

    started = time.time()
    sparql_rows = normalize_rows(list(g.query(sparql_text)))
    seconds = round(time.time() - started)

    # Rows that only one side has (counted, so repeated rows are handled)
    only_sql = list((Counter(sql_rows) - Counter(sparql_rows)).elements())
    only_sparql = list((Counter(sparql_rows) - Counter(sql_rows)).elements())

    if sql_rows == sparql_rows:
        result = "match"
    else:
        result = "differs"
    summary[name] = [result, len(sql_rows), len(sparql_rows), seconds]

    # Zero rows on both sides is a match, but it has to be looked at (protocol)
    if len(sql_rows) == 0:
        print(f"{name}: both queries give zero rows - check by hand")

    message = (f"{name}: SQL {len(sql_rows)} rows, SPARQL {len(sparql_rows)} rows. "
               f"Only in SQL: {len(only_sql)} rows, e.g. {only_sql[:3]}. "
               f"Only in SPARQL: {len(only_sparql)} rows, e.g. {only_sparql[:3]}.")
    assert sql_rows == sparql_rows, message


@pytest.mark.parametrize("name", NAMES)
def test_query_uses_only_terms_of_ontology_v1(name):
    """So the same query gives the same answer on ontology v1."""
    text = (ROOT / "queries" / "sparql_v2" / f"{name}.rq").read_text(encoding="utf-8")
    for property_name in NEW_IN_V2:
        assert property_name not in text
