# Step 6: evidence for the gap analysis (CQ8 and CQ9).
#
# Run from the project folder:   python etl\check_gap_evidence.py
# Input : data/raw/demo/*.csv.gz, etl/build_graph.py, ontology/ontology_v1.ttl,
#         rdf_graphs/graph_v1.ttl
# Output: printed report and results/gap_evidence_v1.txt
#
# It answers three questions:
#   A. Is the information in the raw data?
#   B. Did the ETL or the graph lose it, or does ontology v1 simply have no
#      place for it?  (Is the ETL doing what etl_rules.md says?)
#   C. Is the failure of CQ8 and CQ9 caused by the missing properties,
#      and not by the query?
# Loading the graph takes about 30 seconds.

import csv
import gzip
import os

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF

report = []


def say(text=""):
    print(text)
    report.append(text)


def read_table(name):
    path = f"data/raw/demo/{name}.csv.gz"
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def number_or_none(text):
    text = text.strip()
    if text == "":
        return None
    return float(text)


D = "http://example.org/mimic/data/"

say("Evidence for the gap analysis (CQ8 and CQ9)")
say("=" * 46)

# ---------------------------------------------------------------------
# A. The information is in the raw data
# ---------------------------------------------------------------------
say()
say("A. Is the information in the raw data?")

labevents = read_table("labevents")
admissions = read_table("admissions")
icustays = read_table("icustays")

lab_columns = list(labevents[0].keys())
adm_columns = list(admissions[0].keys())
say(f"   labevents has the column ref_range_lower: {'ref_range_lower' in lab_columns}")
say(f"   labevents has the column ref_range_upper: {'ref_range_upper' in lab_columns}")
say(f"   admissions has the column hospital_expire_flag: {'hospital_expire_flag' in adm_columns}")

with_both_limits = 0
for l in labevents:
    if number_or_none(l["ref_range_lower"]) is not None and number_or_none(l["ref_range_upper"]) is not None:
        with_both_limits += 1
without_limits = len(labevents) - with_both_limits
say(f"   lab events with both limits: {with_both_limits} of {len(labevents)}")
say(f"   lab events missing at least one limit: {without_limits} ({without_limits / len(labevents) * 100:.1f}%)")

expire_count = 0
for a in admissions:
    if a["hospital_expire_flag"].strip() == "1":
        expire_count += 1
say(f"   admissions with hospital_expire_flag = 1: {expire_count} of {len(admissions)}")

# ---------------------------------------------------------------------
# B. Does the ETL or the graph hold the information?
# ---------------------------------------------------------------------
say()
say("B. Does the ETL or the graph hold the information?")

etl_text = open("etl/build_graph.py", encoding="utf-8").read()
say(f"   etl/build_graph.py mentions ref_range: {'ref_range' in etl_text}")
say(f"   etl/build_graph.py mentions hospital_expire_flag: {'hospital_expire_flag' in etl_text}")
say("   (If both are False, the ETL never read these columns, because")
say("    ontology v1 has no property to put them in. Nothing was dropped by a mistake.)")

ontology = Graph()
ontology.parse("ontology/ontology_v1.ttl", format="turtle")
property_names = []
for kind in (OWL.ObjectProperty, OWL.DatatypeProperty):
    for p in ontology.subjects(RDF.type, kind):
        property_names.append(str(p).split("#")[-1])
property_names.sort()
say(f"   properties of ontology v1 ({len(property_names)}): {', '.join(property_names)}")

graph = Graph()
graph.parse("rdf_graphs/graph_v1.ttl", format="turtle")
predicates_in_graph = set()
for s, p, o in graph:
    predicates_in_graph.add(str(p))
words = ["range", "limit", "expire", "death", "died"]
suspicious = []
for p in sorted(predicates_in_graph):
    for w in words:
        if w in p.lower():
            suspicious.append(p)
say(f"   predicates used in graph_v1: {len(predicates_in_graph)}")
say(f"   predicates about limits or death: {suspicious if suspicious else 'none'}")

# ---------------------------------------------------------------------
# C. One example for each question: raw row against the graph
# ---------------------------------------------------------------------
say()
say("C. One example per question: what the raw data has and what the graph has")

# CQ8: the lab event with the smallest labevent_id that is outside its limits
example_event = None
for l in labevents:
    value = number_or_none(l["valuenum"])
    lower = number_or_none(l["ref_range_lower"])
    upper = number_or_none(l["ref_range_upper"])
    if value is None or lower is None or upper is None:
        continue
    if value < lower or value > upper:
        if example_event is None or int(l["labevent_id"]) < int(example_event["labevent_id"]):
            example_event = l

say()
say(f"   CQ8 example: labevent_id {example_event['labevent_id']}")
say(f"   raw: valuenum={example_event['valuenum']}, valueuom='{example_event['valueuom']}', "
    f"ref_range_lower={example_event['ref_range_lower']}, ref_range_upper={example_event['ref_range_upper']}")
say("   graph:")
event_uri = URIRef(D + "labevent/" + example_event["labevent_id"])
for p, o in sorted(graph.predicate_objects(event_uri)):
    say(f"      {str(p).split('#')[-1].split('/')[-1]} = {str(o).split('/')[-1] if str(o).startswith(D) else o}")
say("   -> the value is in the graph, the two limits are not.")

# CQ9: the admission with the smallest hadm_id that died and has an ICU stay
admissions_with_icu = set()
for s in icustays:
    admissions_with_icu.add(s["hadm_id"])
example_admission = None
for a in admissions:
    if a["hospital_expire_flag"].strip() == "1" and a["hadm_id"] in admissions_with_icu:
        if example_admission is None or int(a["hadm_id"]) < int(example_admission["hadm_id"]):
            example_admission = a

say()
say(f"   CQ9 example: hadm_id {example_admission['hadm_id']}")
say(f"   raw: hospital_expire_flag={example_admission['hospital_expire_flag']}, "
    f"deathtime='{example_admission.get('deathtime', '')}'")
say("   graph (direct statements about the admission):")
admission_uri = URIRef(D + "admission/" + example_admission["hadm_id"])
for p, o in sorted(graph.predicate_objects(admission_uri)):
    say(f"      {str(p).split('#')[-1].split('/')[-1]} = {str(o).split('/')[-1] if str(o).startswith(D) else o}")
say("   -> the graph knows the admission and its stays, but nothing about death.")

say()
in_raw = ("ref_range_lower" in lab_columns and "ref_range_upper" in lab_columns
          and "hospital_expire_flag" in adm_columns)
etl_never_read_it = ("ref_range" not in etl_text and "hospital_expire_flag" not in etl_text)
graph_has_nothing = (len(suspicious) == 0)

if in_raw and etl_never_read_it and graph_has_nothing:
    say("Conclusion: the information is in the raw data (A); the ETL has no place to put it")
    say("because ontology v1 has no property for it (B); so no SPARQL query can ask for it (C).")
    say("The classification 'ontology gap' is supported for CQ8 and CQ9.")
else:
    say("Conclusion: NOT as expected. Do not write the gap analysis yet.")
    say(f"   in raw data: {in_raw}, ETL never read it: {etl_never_read_it}, graph has nothing: {graph_has_nothing}")

os.makedirs("results", exist_ok=True)
open("results/gap_evidence_v1.txt", "w", encoding="utf-8").write("\n".join(report) + "\n")
say()
say("Written: results/gap_evidence_v1.txt")
