# Step 7C: checks that ontology_v2.ttl has exactly the changes of
# docs/ontology_changelog.md (C1, C2, C3) and nothing else.
# Run from the project folder:   pytest tests\test_ontology_v2.py

from pathlib import Path

from rdflib import BNode, Graph, Namespace, RDF, RDFS, OWL
from rdflib.namespace import XSD

EX = Namespace("http://example.org/mimic/ontology#")

FOLDER = Path(__file__).parent.parent / "ontology"
V1_FILE = FOLDER / "ontology_v1.ttl"
V2_FILE = FOLDER / "ontology_v2.ttl"

# The three new properties: name -> (domain, range)
NEW_PROPERTIES = {
    "hasReferenceRangeLower":   (EX.LabEvent, XSD.decimal),   # C1
    "hasReferenceRangeUpper":   (EX.LabEvent, XSD.decimal),   # C2
    "hasHospitalExpiryStatus":  (EX.Admission, XSD.boolean),  # C3
}


# The exact texts of docs/ontology_changelog.md: name -> (label, comment)
NEW_TEXTS = {
    "hasReferenceRangeLower": (
        "has reference range lower",
        "The lower limit of the reference range of a lab event (ref_range_lower). Not set when the limit is empty."),
    "hasReferenceRangeUpper": (
        "has reference range upper",
        "The upper limit of the reference range of a lab event (ref_range_upper). Not set when the limit is empty."),
    "hasHospitalExpiryStatus": (
        "has hospital expiry status",
        "True if the patient died during this admission, false if not (hospital_expire_flag)."),
}


def load(path):
    g = Graph()
    g.parse(path, format="turtle")
    return g


def classes_of(g):
    return set(g.subjects(RDF.type, OWL.Class))


def properties_of(g):
    return set(g.subjects(RDF.type, OWL.ObjectProperty)) | set(g.subjects(RDF.type, OWL.DatatypeProperty))


def test_v2_file_loads():
    assert len(load(V2_FILE)) > 0


def test_version_is_2():
    g = load(V2_FILE)
    versions = [str(v) for v in g.objects(None, OWL.versionInfo)]
    assert versions == ["2.0"]


def test_baseline_v1_has_eight_classes_and_ten_properties():
    v1 = load(V1_FILE)
    assert len(classes_of(v1)) == 8
    assert len(properties_of(v1)) == 10


def test_classes_are_the_same_as_in_v1():
    v1 = load(V1_FILE)
    v2 = load(V2_FILE)
    assert len(classes_of(v2)) == 8
    assert classes_of(v2) == classes_of(v1)


def test_exactly_thirteen_properties():
    v2 = load(V2_FILE)
    assert len(properties_of(v2)) == 13


def test_the_only_new_properties_are_c1_c2_c3():
    v1 = load(V1_FILE)
    v2 = load(V2_FILE)
    new = properties_of(v2) - properties_of(v1)
    assert new == {EX[name] for name in NEW_PROPERTIES}
    assert properties_of(v1) <= properties_of(v2)      # nothing removed


def test_new_properties_are_datatype_properties_with_domain_and_range():
    g = load(V2_FILE)
    for name, (domain, range_) in NEW_PROPERTIES.items():
        term = EX[name]
        assert (term, RDF.type, OWL.DatatypeProperty) in g, f"{name}: not a datatype property"
        assert (term, RDFS.domain, domain) in g, f"{name}: wrong domain"
        assert (term, RDFS.range, range_) in g, f"{name}: wrong range"
        assert (term, RDFS.label, None) in g, f"{name}: no label"
        assert (term, RDFS.comment, None) in g, f"{name}: no comment"


def test_new_properties_have_the_texts_of_the_change_log():
    g = load(V2_FILE)
    for name, (label, comment) in NEW_TEXTS.items():
        assert [str(o) for o in g.objects(EX[name], RDFS.label)] == [label], f"{name}: label differs"
        assert [str(o) for o in g.objects(EX[name], RDFS.comment)] == [comment], f"{name}: comment differs"


def test_v1_terms_are_unchanged():
    """Every statement about a v1 class or property is the same in v2 (in both directions)."""
    v1 = load(V1_FILE)
    v2 = load(V2_FILE)
    for term in classes_of(v1) | properties_of(v1):
        # Blank nodes (the OWL-Time restrictions) are compared in the next test.
        before = {(p, o) for p, o in v1.predicate_objects(term) if not isinstance(o, BNode)}
        after = {(p, o) for p, o in v2.predicate_objects(term) if not isinstance(o, BNode)}
        assert before == after, f"{term}: statements differ. Only in v1: {before - after}. Only in v2: {after - before}"


def test_owl_time_restrictions_are_still_there():
    g = load(V2_FILE)
    for cls in (EX.Admission, EX.ICUStay):
        found = False
        for restriction in g.objects(cls, RDFS.subClassOf):
            if (restriction, OWL.onProperty, None) in g and (restriction, OWL.someValuesFrom, None) in g:
                found = True
        assert found, f"{cls}: restriction on time:hasTime is missing"
