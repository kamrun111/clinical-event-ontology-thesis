# Step 3C + 3D: checks that rdf_graphs/graph_v1.ttl follows docs/etl_rules.md.
#
# Run from the project folder (after python etl\build_graph.py):
#     pytest tests\test_graph.py -q
#
# The test loads the graph once (about a minute) and compares it with the
# database (database/demo.duckdb), which holds the same data as the CSV files.

import csv
from collections import Counter
from pathlib import Path

import duckdb
import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, XSD

ROOT = Path(__file__).parent.parent
GRAPH_FILE = ROOT / "rdf_graphs" / "graph_v1.ttl"
DATABASE = ROOT / "database" / "demo.duckdb"
MAPPING = ROOT / "etl" / "emar_status_mapping.csv"

EX = Namespace("http://example.org/mimic/ontology#")
D = "http://example.org/mimic/data/"
TIME = Namespace("http://www.w3.org/2006/time#")

LOINC = {50971: "2823-3", 50983: "2951-2", 50912: "2160-0",
         51222: "718-7", 50931: "2345-7"}


# ---------------------------------------------------------------------
# Loading (done once for all tests)
# ---------------------------------------------------------------------
@pytest.fixture(scope="module")
def g():
    if not GRAPH_FILE.exists():
        pytest.skip("graph_v1.ttl not found. Run python etl\\build_graph.py first.")
    graph = Graph()
    graph.parse(GRAPH_FILE, format="turtle")
    return graph


@pytest.fixture(scope="module")
def db():
    con = duckdb.connect(str(DATABASE), read_only=True)
    yield con
    con.close()


def one(db, sql):
    """Run a SQL query that returns one number."""
    return db.execute(sql).fetchone()[0]


def instances(g, cls):
    return set(g.subjects(RDF.type, cls))


# =====================================================================
# 3D. COMPLETENESS: every source row became exactly one resource
# =====================================================================
def test_patients(g, db):
    assert len(instances(g, EX.Patient)) == one(db, "SELECT COUNT(DISTINCT subject_id) FROM admissions")


def test_admissions(g, db):
    assert len(instances(g, EX.Admission)) == one(db, "SELECT COUNT(*) FROM admissions")


def test_icu_stays(g, db):
    assert len(instances(g, EX.ICUStay)) == one(db, "SELECT COUNT(*) FROM icustays")


def test_lab_events(g, db):
    assert len(instances(g, EX.LabEvent)) == one(db, "SELECT COUNT(*) FROM labevents")


def test_medication_events(g, db):
    assert len(instances(g, EX.MedicationEvent)) == one(db, "SELECT COUNT(*) FROM emar")


def test_event_types(g, db):
    lab_types = {s for s in instances(g, EX.EventType) if str(s).startswith(D + "eventtype/lab/")}
    expected = one(db, """
        SELECT COUNT(*) FROM (
            SELECT itemid FROM d_labitems
            UNION
            SELECT itemid FROM labevents)""")
    assert len(lab_types) == expected

    med_types = {s for s in instances(g, EX.EventType) if str(s).startswith(D + "eventtype/med/")}
    expected_med = one(db, "SELECT COUNT(DISTINCT TRIM(medication)) FROM emar "
                           "WHERE medication IS NOT NULL AND TRIM(medication) <> ''")
    assert len(med_types) == expected_med


def test_source_tables(g):
    assert len(instances(g, EX.SourceTable)) == 5


def test_no_resource_is_both_lab_and_medication_event(g):
    assert not (instances(g, EX.LabEvent) & instances(g, EX.MedicationEvent))


def test_each_lab_event_has_one_type_and_one_source(g):
    for event in instances(g, EX.LabEvent):
        assert len(list(g.objects(event, EX.hasType))) == 1
        assert len(list(g.objects(event, EX.originatesFrom))) == 1


# =====================================================================
# 3D. LINKS
# =====================================================================
def test_every_icu_stay_has_exactly_one_admission(g, db):
    links = list(g.triples((None, EX.hasICUStay, None)))
    expected = one(db, "SELECT COUNT(*) FROM icustays s JOIN admissions a ON s.hadm_id = a.hadm_id")
    assert len(links) == expected
    stays_linked = Counter(o for _, _, o in links)
    assert all(n == 1 for n in stays_linked.values())


def test_every_patient_admission_link(g, db):
    assert len(list(g.triples((None, EX.hasAdmission, None)))) == one(db, "SELECT COUNT(*) FROM admissions")


def test_event_links_from_admissions(g, db):
    links = list(g.triples((None, EX.hasEvent, None)))
    expected = one(db, "SELECT COUNT(*) FROM labevents l JOIN admissions a ON l.hadm_id = a.hadm_id") + \
               one(db, "SELECT COUNT(*) FROM emar e JOIN admissions a ON e.hadm_id = a.hadm_id")
    assert len(links) == expected


def test_events_without_hadm_id_are_not_linked(g, db):
    linked = {o for _, _, o in g.triples((None, EX.hasEvent, None))}
    events = instances(g, EX.LabEvent) | instances(g, EX.MedicationEvent)
    expected_unlinked = one(db, "SELECT COUNT(*) FROM labevents WHERE hadm_id IS NULL") + \
                        one(db, "SELECT COUNT(*) FROM emar WHERE hadm_id IS NULL")
    assert len(events - linked) == expected_unlinked


# =====================================================================
# 3C. RULES OF docs/etl_rules.md
# =====================================================================
def test_status_groups(g, db):
    mapping = {}
    for row in csv.DictReader(open(MAPPING, encoding="utf-8")):
        mapping[row["status_text"]] = row["status_group"]

    expected = Counter()
    for (text,) in db.execute("SELECT event_txt FROM emar").fetchall():
        text = None if text is None else text.strip()
        if not text:
            expected["unknown"] += 1
        else:
            expected[mapping.get(text, "other")] += 1

    found = Counter(str(o) for _, _, o in g.triples((None, EX.hasStatus, None)))
    assert found == expected


def test_every_medication_event_has_exactly_one_status(g):
    for event in instances(g, EX.MedicationEvent):
        assert len(list(g.objects(event, EX.hasStatus))) == 1


def test_loinc_codes_only_on_the_five_items(g):
    found = {}
    for s, _, o in g.triples((None, EX.hasLOINCCode, None)):
        found[int(str(s).rsplit("/", 1)[1])] = str(o)
    # only items that exist as event types can carry a code
    assert set(found) <= set(LOINC)
    for itemid, code in found.items():
        assert LOINC[itemid] == code


def test_loinc_coverage_in_events(g, db):
    ids = ",".join(str(i) for i in LOINC)
    expected_events = one(db, f"SELECT COUNT(*) FROM labevents WHERE itemid IN ({ids})")
    coded_types = {s for s, _, _ in g.triples((None, EX.hasLOINCCode, None))}
    events = sum(1 for e in instances(g, EX.LabEvent) if list(g.objects(e, EX.hasType))[0] in coded_types)
    assert events == expected_events


def test_event_times_are_datetimes(g, db):
    times = list(g.triples((None, EX.hasTime, None)))
    assert all(o.datatype == XSD.dateTime for _, _, o in times)
    expected = one(db, "SELECT COUNT(*) FROM labevents WHERE charttime IS NOT NULL") + \
               one(db, "SELECT COUNT(*) FROM emar WHERE charttime IS NOT NULL")
    assert len(times) == expected


def test_values_are_decimals(g, db):
    values = list(g.triples((None, EX.hasValue, None)))
    assert all(o.datatype == XSD.decimal for _, _, o in values)
    expected = one(db, "SELECT COUNT(*) FROM labevents WHERE valuenum IS NOT NULL "
                       "AND isfinite(valuenum)")
    assert len(values) == expected


def test_units_only_when_not_empty(g, db):
    units = list(g.triples((None, EX.hasUnit, None)))
    assert all(str(o) == str(o).strip() and str(o) != "" for _, _, o in units)
    expected = one(db, "SELECT COUNT(*) FROM labevents WHERE valueuom IS NOT NULL AND TRIM(valueuom) <> ''")
    assert len(units) == expected


def test_medication_type_only_when_text_not_empty(g, db):
    with_type = sum(1 for e in instances(g, EX.MedicationEvent) if list(g.objects(e, EX.hasType)))
    expected = one(db, "SELECT COUNT(*) FROM emar WHERE medication IS NOT NULL AND TRIM(medication) <> ''")
    assert with_type == expected


def test_admissions_and_icu_stays_have_intervals(g, db):
    for cls, table, begin_col, end_col in [(EX.Admission, "admissions", "admittime", "dischtime"),
                                           (EX.ICUStay, "icustays", "intime", "outtime")]:
        with_interval = 0
        for owner in instances(g, cls):
            intervals = list(g.objects(owner, TIME.hasTime))
            if intervals:
                interval = intervals[0]
                assert (interval, RDF.type, TIME.Interval) in g
                begin = list(g.objects(interval, TIME.hasBeginning))[0]
                end = list(g.objects(interval, TIME.hasEnd))[0]
                assert (begin, RDF.type, TIME.Instant) in g
                assert (end, RDF.type, TIME.Instant) in g
                with_interval += 1
        expected = one(db, f"SELECT COUNT(*) FROM {table} WHERE {begin_col} IS NOT NULL AND {end_col} IS NOT NULL")
        assert with_interval == expected


def test_one_admission_in_detail(g, db):
    """Spot check: the times of one admission are exactly the ones in the database."""
    hadm_id, admittime, dischtime = db.execute(
        "SELECT hadm_id, admittime, dischtime FROM admissions ORDER BY hadm_id LIMIT 1").fetchone()
    admission = URIRef(f"{D}admission/{hadm_id}")
    interval = URIRef(f"{D}admission/{hadm_id}/interval")
    begin = list(g.objects(interval, TIME.hasBeginning))[0]
    end = list(g.objects(interval, TIME.hasEnd))[0]
    assert (admission, TIME.hasTime, interval) in g
    assert str(list(g.objects(begin, TIME.inXSDDateTime))[0]) == admittime.strftime("%Y-%m-%dT%H:%M:%S")
    assert str(list(g.objects(end, TIME.inXSDDateTime))[0]) == dischtime.strftime("%Y-%m-%dT%H:%M:%S")


def test_one_lab_event_in_detail(g, db):
    """Spot check: one lab event with value and unit, compared field by field."""
    labevent_id, itemid, charttime, valuenum, valueuom = db.execute(
        "SELECT labevent_id, itemid, charttime, valuenum, valueuom FROM labevents "
        "WHERE valuenum IS NOT NULL AND valueuom IS NOT NULL AND TRIM(valueuom) <> '' "
        "ORDER BY labevent_id LIMIT 1").fetchone()
    event = URIRef(f"{D}labevent/{labevent_id}")
    assert (event, RDF.type, EX.LabEvent) in g
    assert (event, EX.hasType, URIRef(f"{D}eventtype/lab/{itemid}")) in g
    assert (event, EX.originatesFrom, URIRef(f"{D}source/labevents")) in g
    assert str(list(g.objects(event, EX.hasTime))[0]) == charttime.strftime("%Y-%m-%dT%H:%M:%S")
    assert float(str(list(g.objects(event, EX.hasValue))[0])) == pytest.approx(valuenum)
    assert str(list(g.objects(event, EX.hasUnit))[0]) == valueuom.strip()
