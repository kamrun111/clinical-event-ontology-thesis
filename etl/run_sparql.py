# Step 4B: run the nine SPARQL queries and show how many rows each returns.
#
# Run from the project folder:   python etl\run_sparql.py
# Input : ontology/ontology_v1.ttl, rdf_graphs/graph_v1.ttl,
#         queries/sparql/CQ01.rq ... CQ09.rq
# Loading the graph takes about a minute.

import time

from rdflib import Graph

started = time.time()

g = Graph()
g.parse("ontology/ontology_v1.ttl", format="turtle")
g.parse("rdf_graphs/graph_v1.ttl", format="turtle")
print(f"Graph loaded: {len(g)} statements in {time.time() - started:.0f} s")

for number in range(1, 10):
    name = f"CQ{number:02d}"
    text = open(f"queries/sparql/{name}.rq", encoding="utf-8").read()

    # a file with only comment lines holds no query
    has_query = False
    for line in text.splitlines():
        if line.strip() != "" and not line.strip().startswith("#"):
            has_query = True

    if not has_query:
        print(f"{name}: no query (not expressible with ontology v1)")
    else:
        rows = list(g.query(text))
        print(f"{name}: {len(rows)} rows")
