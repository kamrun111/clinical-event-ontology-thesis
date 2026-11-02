# Step 8A: build the RDF graph (graph_v2) from the database.
#
# Run from the project folder:   python etl\build_graph_v2.py
#
# Input : database/demo.duckdb
#         etl/emar_status_mapping.csv   (status text -> group)
# Output: rdf_graphs/graph_v2.ttl       (not committed to Git)
#         docs/etl_report_v2.md         (counts only)
#
# This is build_graph.py (v1) plus three things from the change log:
#   C1  hasReferenceRangeLower   <- labevents.ref_range_lower
#   C2  hasReferenceRangeUpper   <- labevents.ref_range_upper
#   C3  hasHospitalExpiryStatus  <- admissions.hospital_expire_flag
# Everything else is unchanged. The rules are in docs/etl_rules.md (v1) and
# docs/etl_rules_v2.md (the three additions).
# The ontology it uses is ontology/ontology_v2.ttl (frozen, tag v2-frozen).

import csv
import math
import os
import time
from decimal import Decimal
from urllib.parse import quote

import duckdb
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, XSD

started = time.time()

# ---------------------------------------------------------------------
# Names (namespaces)
# ---------------------------------------------------------------------
EX = Namespace("http://example.org/mimic/ontology#")   # words of the ontology
D = "http://example.org/mimic/data/"                   # start of every data URI
TIME = Namespace("http://www.w3.org/2006/time#")       # OWL-Time

# The five lab items that get a LOINC code (docs/lab_alignment.md)
LOINC = {
    50971: "2823-3",   # Potassium
    50983: "2951-2",   # Sodium
    50912: "2160-0",   # Creatinine
    51222: "718-7",    # Hemoglobin
    50931: "2345-7",   # Glucose
}

# The status mapping: text -> group (administered, delayed, not_given, other)
status_group = {}
for row in csv.DictReader(open("etl/emar_status_mapping.csv", encoding="utf-8")):
    status_group[row["status_text"]] = row["status_group"]


# ---------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------
def uri(kind, identifier):
    """Make the URI of a resource, e.g. uri('admission', 123) -> .../admission/123"""
    return URIRef(D + kind + "/" + quote(str(identifier), safe=""))


def clean(text):
    """Trim a text. Empty text counts as missing (None)."""
    if text is None:
        return None
    text = str(text).strip()
    if text == "":
        return None
    return text


def timestamp(value):
    """A date-time as xsd:dateTime, like 2110-04-12T08:00:00 (no time zone)."""
    return Literal(value.strftime("%Y-%m-%dT%H:%M:%S"), datatype=XSD.dateTime)


def decimal(number):
    """A number as xsd:decimal, written without exponent. None if not a finite number."""
    if number is None or math.isnan(number) or math.isinf(number):
        return None
    return Literal(format(Decimal(repr(float(number))), "f"), datatype=XSD.decimal)


g = Graph()
g.bind("ex", EX)
g.bind("time", TIME)
g.bind("rdfs", RDFS)


def add_interval(owner, begin, end):
    """Give an admission or ICU stay an OWL-Time interval with a begin and an end."""
    interval = URIRef(str(owner) + "/interval")
    start = URIRef(str(owner) + "/interval/begin")
    stop = URIRef(str(owner) + "/interval/end")
    g.add((owner, TIME.hasTime, interval))
    g.add((interval, RDF.type, TIME.Interval))
    g.add((interval, TIME.hasBeginning, start))
    g.add((interval, TIME.hasEnd, stop))
    g.add((start, RDF.type, TIME.Instant))
    g.add((start, TIME.inXSDDateTime, timestamp(begin)))
    g.add((stop, RDF.type, TIME.Instant))
    g.add((stop, TIME.inXSDDateTime, timestamp(end)))


# Counters for the report
count = {
    "patients": 0, "admissions": 0, "icu_stays": 0, "lab_events": 0,
    "medication_events": 0, "lab_event_types": 0, "medication_event_types": 0,
    "source_tables": 0,
    "lab_events_without_admission": 0, "lab_events_unknown_admission": 0,
    "lab_events_unknown_itemid": 0,
    "medication_events_without_admission": 0, "medication_events_unknown_admission": 0,
    "medication_events_without_type": 0, "unmapped_status_texts": 0,
    "icu_stays_unknown_admission": 0,
    "lab_events_with_lower_limit": 0, "lab_events_with_upper_limit": 0,
    "admissions_expired_true": 0, "admissions_expired_false": 0,
    "admissions_without_expiry_flag": 0,
}

con = duckdb.connect("database/demo.duckdb", read_only=True)


# =====================================================================
# 1. SOURCE TABLES (5 fixed resources)
# =====================================================================
for table_name in ["admissions", "icustays", "labevents", "emar", "d_labitems"]:
    source = uri("source", table_name)
    g.add((source, RDF.type, EX.SourceTable))
    g.add((source, RDFS.label, Literal(table_name)))
    count["source_tables"] += 1


# =====================================================================
# 2. PATIENTS AND ADMISSIONS
# =====================================================================
admission_ids = set()
patient_ids = set()

for subject_id, hadm_id, admittime, dischtime, expire_flag in con.execute(
    "SELECT subject_id, hadm_id, admittime, dischtime, hospital_expire_flag FROM admissions"
).fetchall():
    patient = uri("patient", subject_id)
    admission = uri("admission", hadm_id)

    if subject_id not in patient_ids:
        patient_ids.add(subject_id)
        g.add((patient, RDF.type, EX.Patient))
        count["patients"] += 1

    admission_ids.add(hadm_id)
    g.add((admission, RDF.type, EX.Admission))
    g.add((patient, EX.hasAdmission, admission))
    if admittime is not None and dischtime is not None:
        add_interval(admission, admittime, dischtime)

    # C3: died in the hospital (1 = true, 0 = false, missing = property left out)
    if expire_flag is None:
        count["admissions_without_expiry_flag"] += 1
    elif int(expire_flag) == 1:
        g.add((admission, EX.hasHospitalExpiryStatus, Literal(True, datatype=XSD.boolean)))
        count["admissions_expired_true"] += 1
    else:
        g.add((admission, EX.hasHospitalExpiryStatus, Literal(False, datatype=XSD.boolean)))
        count["admissions_expired_false"] += 1

    count["admissions"] += 1


# =====================================================================
# 3. ICU STAYS
# =====================================================================
for hadm_id, stay_id, intime, outtime in con.execute(
    "SELECT hadm_id, stay_id, intime, outtime FROM icustays"
).fetchall():
    stay = uri("icustay", stay_id)
    g.add((stay, RDF.type, EX.ICUStay))
    if hadm_id in admission_ids:
        g.add((uri("admission", hadm_id), EX.hasICUStay, stay))
    else:
        count["icu_stays_unknown_admission"] += 1
    if intime is not None and outtime is not None:
        add_interval(stay, intime, outtime)
    count["icu_stays"] += 1


# =====================================================================
# 4. LAB EVENT TYPES (one per row of d_labitems)
# =====================================================================
lab_type_ids = set()      # all lab event types that exist in the graph
d_labitems_ids = set()    # the ones that come from d_labitems

for itemid, label in con.execute("SELECT itemid, label FROM d_labitems").fetchall():
    lab_type = uri("eventtype/lab", itemid)
    lab_type_ids.add(itemid)
    d_labitems_ids.add(itemid)
    g.add((lab_type, RDF.type, EX.EventType))
    if clean(label) is not None:
        g.add((lab_type, RDFS.label, Literal(clean(label))))
    if itemid in LOINC:
        g.add((lab_type, EX.hasLOINCCode, Literal(LOINC[itemid])))
    count["lab_event_types"] += 1


# =====================================================================
# 5. LAB EVENTS
# =====================================================================
source_labevents = uri("source", "labevents")

for labevent_id, hadm_id, itemid, charttime, valuenum, valueuom, lower, upper in con.execute(
    "SELECT labevent_id, hadm_id, itemid, charttime, valuenum, valueuom, "
    "ref_range_lower, ref_range_upper FROM labevents"
).fetchall():
    event = uri("labevent", labevent_id)
    g.add((event, RDF.type, EX.LabEvent))
    g.add((event, EX.originatesFrom, source_labevents))

    # type of the event (the lab test)
    if itemid not in d_labitems_ids:
        # the item is not in d_labitems: count the event, and make a type without a label
        count["lab_events_unknown_itemid"] += 1
        if itemid not in lab_type_ids:
            lab_type_ids.add(itemid)
            g.add((uri("eventtype/lab", itemid), RDF.type, EX.EventType))
            count["lab_event_types"] += 1
    g.add((event, EX.hasType, uri("eventtype/lab", itemid)))

    # time, value, unit: only written when present
    if charttime is not None:
        g.add((event, EX.hasTime, timestamp(charttime)))
    if decimal(valuenum) is not None:
        g.add((event, EX.hasValue, decimal(valuenum)))
    if clean(valueuom) is not None:
        g.add((event, EX.hasUnit, Literal(clean(valueuom))))

    # C1 and C2: reference range limits (only written when present)
    if decimal(lower) is not None:
        g.add((event, EX.hasReferenceRangeLower, decimal(lower)))
        count["lab_events_with_lower_limit"] += 1
    if decimal(upper) is not None:
        g.add((event, EX.hasReferenceRangeUpper, decimal(upper)))
        count["lab_events_with_upper_limit"] += 1

    # link from the admission
    if hadm_id is None:
        count["lab_events_without_admission"] += 1
    elif hadm_id in admission_ids:
        g.add((uri("admission", hadm_id), EX.hasEvent, event))
    else:
        count["lab_events_unknown_admission"] += 1

    count["lab_events"] += 1


# =====================================================================
# 6. MEDICATION EVENTS
# =====================================================================
source_emar = uri("source", "emar")
medication_type_texts = set()

for emar_id, hadm_id, charttime, medication, event_txt in con.execute(
    "SELECT emar_id, hadm_id, charttime, medication, event_txt FROM emar"
).fetchall():
    event = uri("medevent", emar_id)
    g.add((event, RDF.type, EX.MedicationEvent))
    g.add((event, EX.originatesFrom, source_emar))

    # status: the group of the status text. Empty text = unknown.
    text = clean(event_txt)
    if text is None:
        group = "unknown"
    elif text in status_group:
        group = status_group[text]
    else:
        group = "other"
        count["unmapped_status_texts"] += 1
    g.add((event, EX.hasStatus, Literal(group)))

    # type of the event: the medication text (free text, no code)
    medication_text = clean(medication)
    if medication_text is None:
        count["medication_events_without_type"] += 1
    else:
        medication_type = uri("eventtype/med", medication_text)
        if medication_text not in medication_type_texts:
            medication_type_texts.add(medication_text)
            g.add((medication_type, RDF.type, EX.EventType))
            g.add((medication_type, RDFS.label, Literal(medication_text)))
            count["medication_event_types"] += 1
        g.add((event, EX.hasType, medication_type))

    if charttime is not None:
        g.add((event, EX.hasTime, timestamp(charttime)))

    # link from the admission
    if hadm_id is None:
        count["medication_events_without_admission"] += 1
    elif hadm_id in admission_ids:
        g.add((uri("admission", hadm_id), EX.hasEvent, event))
    else:
        count["medication_events_unknown_admission"] += 1

    count["medication_events"] += 1

con.close()
built = time.time()


# =====================================================================
# 7. SAVE THE GRAPH AND THE REPORT
# =====================================================================
os.makedirs("rdf_graphs", exist_ok=True)
os.makedirs("docs", exist_ok=True)

g.serialize(destination="rdf_graphs/graph_v2.ttl", format="turtle")
finished = time.time()

report = ["# ETL report (graph_v2)", ""]
report.append(f"- Statements in the graph: {len(g)}")
report.append(f"- Time to build the graph in memory: {built - started:.0f} seconds")
report.append(f"- Time to write the Turtle file: {finished - built:.0f} seconds")
report.append("")
report.append("| Counter | Value |")
report.append("|---|---|")
for name, value in count.items():
    report.append(f"| {name} | {value} |")
open("docs/etl_report_v2.md", "w", encoding="utf-8").write("\n".join(report))

print(f"Statements: {len(g)}")
for name, value in count.items():
    print(f"{name}: {value}")
print(f"Built in {built - started:.0f} s, written in {finished - built:.0f} s")
print("Graph: rdf_graphs/graph_v2.ttl   Report: docs/etl_report_v2.md")
