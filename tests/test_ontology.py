# Checks that ontology_v1.ttl loads and has what docs/ontology_design.md says.
# Run from the project folder:   pytest tests\test_ontology.py

from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

EX = Namespace("http://example.org/mimic/ontology#")
PROV = Namespace("http://www.w3.org/ns/prov#")

ONTOLOGY_FILE = Path(__file__).parent.parent / "ontology" / "ontology_v1.ttl"

CLASSES = ["Patient", "Admission", "ICUStay", "ClinicalEvent",
           "LabEvent", "MedicationEvent", "EventType", "SourceTable"]

# property name: (domain, range)
PROPERTIES = {
    "hasAdmission":   ("Patient", "Admission"),
    "hasICUStay":     ("Admission", "ICUStay"),
    "hasEvent":       ("Admission", "ClinicalEvent"),
    "hasType":        ("ClinicalEvent", "EventType"),
    "originatesFrom": ("ClinicalEvent", "SourceTable"),
    "hasLOINCCode":   ("EventType", None),
    "hasTime":        ("ClinicalEvent", None),
    "hasValue":       ("LabEvent", None),
    "hasUnit":        ("LabEvent", None),
    "hasStatus":      ("MedicationEvent", None),
}


def load():
    g = Graph()
    g.parse(ONTOLOGY_FILE, format="turtle")
    return g


def test_file_loads():
    assert len(load()) > 0


def test_exactly_eight_classes():
    g = load()
    found = {str(c) for c in g.subjects(RDF.type, OWL.Class)}
    expected = {str(EX[name]) for name in CLASSES}
    assert found == expected


def test_exactly_ten_properties():
    g = load()
    found = set(g.subjects(RDF.type, OWL.ObjectProperty)) | set(g.subjects(RDF.type, OWL.DatatypeProperty))
    expected = {EX[name] for name in PROPERTIES}
    assert found == expected


def test_every_term_has_label_and_comment():
    g = load()
    for name in CLASSES + list(PROPERTIES):
        term = EX[name]
        assert (term, RDFS.label, None) in g, f"{name} has no label"
        assert (term, RDFS.comment, None) in g, f"{name} has no comment"


def test_domains_and_ranges():
    g = load()
    for name, (domain, range_) in PROPERTIES.items():
        assert (EX[name], RDFS.domain, EX[domain]) in g, f"{name}: wrong domain"
        if range_ is not None:
            assert (EX[name], RDFS.range, EX[range_]) in g, f"{name}: wrong range"
        else:
            assert (EX[name], RDFS.range, None) in g, f"{name}: no range"


def test_subclasses_of_clinical_event():
    g = load()
    assert (EX.LabEvent, RDFS.subClassOf, EX.ClinicalEvent) in g
    assert (EX.MedicationEvent, RDFS.subClassOf, EX.ClinicalEvent) in g


def test_alignment_with_prov():
    g = load()
    assert (EX.originatesFrom, RDFS.subPropertyOf, PROV.wasDerivedFrom) in g


def test_alignment_with_owl_time():
    g = load()
    text = ONTOLOGY_FILE.read_text(encoding="utf-8")
    assert "time:hasTime" in text and "time:Interval" in text
