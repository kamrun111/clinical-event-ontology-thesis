# Revision check: run the three held-out questions H1, H2 and H3 on ontology v1
# and graph v1 as well. In the thesis evaluation they were run only on v2
# (tests/test_heldout_v2.py). This check was added during the thesis revision,
# after both versions were frozen (tags v1-frozen and v2-frozen), so it cannot
# have influenced the design of either version.
#
# Run from the project folder:
#     pytest tests\test_heldout_v1.py -v
#
# Same queries and the same rules as tests/test_heldout_v2.py:
#   1. queries/sql/Hx.sql on database/demo.duckdb (the SQL reference result),
#   2. queries/sparql_v2/Hx.rq on ontology_v1.ttl + graph_v1.ttl
#      (the held-out queries use only terms of ontology v1; test_heldout_v2.py
#      checks this),
#   3. normalize both results with normalize_rows from test_heldout_v2.py,
#   4. compare them as lists of rows.
#
# The graph must be the one reported in docs/etl_report.md (919678 statements).
# The summary is written to results/heldout_comparison_v1.csv.

import csv
import os
import time
from collections import Counter
from pathlib import Path

import duckdb
import pytest
from rdflib import Graph

from test_heldout_v2 import NAMES, normalize_rows

ROOT = Path(__file__).parent.parent
GRAPH_V1_STATEMENTS = 919678  # docs/etl_report.md

# One line per question, filled while the tests run
summary = {}


@pytest.fixture(scope="module")
def g():
    graph = Graph()
    graph.parse(ROOT / "rdf_graphs" / "graph_v1.ttl", format="turtle")
    assert len(graph) == GRAPH_V1_STATEMENTS, (
        f"graph_v1.ttl has {len(graph)} statements, expected {GRAPH_V1_STATEMENTS}")
    graph.parse(ROOT / "ontology" / "ontology_v1.ttl", format="turtle")
    return graph


@pytest.fixture(scope="module")
def db():
    os.chdir(ROOT)
    con = duckdb.connect(str(ROOT / "database" / "demo.duckdb"), read_only=True)
    yield con
    con.close()


@pytest.fixture(scope="module", autouse=True)
def write_summary():
    yield
    os.makedirs(ROOT / "results", exist_ok=True)
    with open(ROOT / "results" / "heldout_comparison_v1.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["question", "result", "sql_rows", "sparql_rows", "seconds"])
        for name in NAMES:
            if name in summary:
                writer.writerow([name] + summary[name])


@pytest.mark.parametrize("name", NAMES)
def test_sql_equals_sparql_on_v1(name, g, db):
    sql_text = (ROOT / "queries" / "sql" / f"{name}.sql").read_text(encoding="utf-8")
    sparql_text = (ROOT / "queries" / "sparql_v2" / f"{name}.rq").read_text(encoding="utf-8")

    sql_rows = normalize_rows(db.execute(sql_text).fetchall())

    started = time.time()
    sparql_rows = normalize_rows(list(g.query(sparql_text)))
    seconds = round(time.time() - started)

    only_sql = list((Counter(sql_rows) - Counter(sparql_rows)).elements())
    only_sparql = list((Counter(sparql_rows) - Counter(sql_rows)).elements())

    result = "match" if sql_rows == sparql_rows else "differs"
    summary[name] = [result, len(sql_rows), len(sparql_rows), seconds]

    if len(sql_rows) == 0:
        print(f"{name}: both queries give zero rows - check by hand")

    message = (f"{name}: SQL {len(sql_rows)} rows, SPARQL {len(sparql_rows)} rows. "
               f"Only in SQL: {len(only_sql)} rows, e.g. {only_sql[:3]}. "
               f"Only in SPARQL: {len(only_sparql)} rows, e.g. {only_sparql[:3]}.")
    assert sql_rows == sparql_rows, message
