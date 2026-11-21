import pytest

from tests.helpers import attribute_pairs, entity_names, relationship_map


LIBRARY_REQUIREMENT = (
    "A library contains libraries, books, authors and patrons. "
    "Libraries are described by libname and location."
    "Books are described by title and pages. "
    "Authors are described by authname. "
    "Patrons are described by patname and patweight. "
    "A library can hold many books. "
    "The book can appear in many libraries."
)


def test_library_requirement_merges_entities_and_attributes(run_pipeline):
    result = run_pipeline(LIBRARY_REQUIREMENT)
    er_json = result["er_json"]

    assert result["success"] is True
    assert {"library", "book", "author", "patron"} <= entity_names(er_json)
    assert {
        ("library", "libname"),
        ("library", "location"),
        ("book", "title"),
        ("book", "pages"),
        ("author", "authname"),
        ("patron", "patname"),
        ("patron", "patweight"),
    } <= attribute_pairs(er_json)


def test_library_requirement_extracts_multi_object_relationships(run_pipeline):
    result = run_pipeline(LIBRARY_REQUIREMENT)
    relationships = relationship_map(result["er_json"])

    assert ("library", "book", "contain") in relationships
    assert ("library", "author", "contain") in relationships
    assert ("library", "patron", "contain") in relationships


def test_library_requirement_aggregates_many_to_many_cardinality(run_pipeline):
    result = run_pipeline(LIBRARY_REQUIREMENT)
    relationships = relationship_map(result["er_json"])

    assert relationships[("library", "book", "hold")]["cardinality"] == "M:N"
    assert relationships[("book", "library", "appear")]["cardinality"] == "M:N"


def test_pronoun_subject_resolves_to_recent_entity(run_pipeline):
    result = run_pipeline("A library contains books. It holds many books.")
    relationships = relationship_map(result["er_json"])

    assert ("library", "book", "hold") in relationships
    assert ("it", "book", "hold") not in relationships


@pytest.mark.parametrize(
    ("text", "expected_entities", "expected_relationships"),
    [
        (
            "A customer places orders. Orders include products.",
            {"customer", "order", "product"},
            {("customer", "order", "place"), ("order", "product", "include")},
        ),
        (
            "A doctor treats patients. Patients book appointments.",
            {"doctor", "patient", "appointment"},
            {("doctor", "patient", "treat"), ("patient", "appointment", "book")},
        ),
        (
            "A user creates posts. Posts include comments.",
            {"user", "post", "comment"},
            {("user", "post", "create"), ("post", "comment", "include")},
        ),
        (
            "An author writes books. Libraries store books.",
            {"author", "book", "library"},
            {("author", "book", "write"), ("library", "book", "store")},
        ),
        (
            "A department manages employees. Employees submit reports.",
            {"department", "employee", "report"},
            {("department", "employee", "manage"), ("employee", "report", "submit")},
        ),
    ],
)
def test_multi_sentence_relationship_cases(
    run_pipeline,
    text,
    expected_entities,
    expected_relationships,
):
    result = run_pipeline(text)
    er_json = result["er_json"]
    relationships = relationship_map(er_json)

    assert result["success"] is True
    assert expected_entities <= entity_names(er_json)
    assert expected_relationships <= set(relationships)


@pytest.mark.parametrize(
    ("text", "expected_entities", "expected_attributes"),
    [
        (
            "A product includes features. Products are described by name and price.",
            {"product", "feature"},
            {("product", "name"), ("product", "price")},
        ),
        (
            "A patient books appointments. Patients are described by name and age.",
            {"patient", "appointment"},
            {("patient", "name"), ("patient", "age")},
        ),
        (
            "A department manages employees. Departments are described by department name and location.",
            {"department", "employee"},
            {("department", "department name"), ("department", "location")},
        ),
        (
            "A vehicle stores documents. Vehicles are described by model and registration number.",
            {"vehicle", "document"},
            {("vehicle", "model"), ("vehicle", "registration number")},
        ),
    ],
)
def test_multi_sentence_attribute_cases(
    run_pipeline,
    text,
    expected_entities,
    expected_attributes,
):
    result = run_pipeline(text)
    er_json = result["er_json"]

    assert result["success"] is True
    assert expected_entities <= entity_names(er_json)
    assert expected_attributes <= attribute_pairs(er_json)


@pytest.mark.parametrize(
    ("text", "expected_relationship"),
    [
        ("A library contains books. It stores many books.", ("library", "book", "store")),
        ("A customer places orders. It reviews products.", ("customer", "product", "review")),
        ("A doctor treats patients. It books appointments.", ("doctor", "appointment", "book")),
    ],
)
def test_it_reference_resolution_cases(run_pipeline, text, expected_relationship):
    result = run_pipeline(text)
    relationships = relationship_map(result["er_json"])

    assert expected_relationship in relationships
    assert not any(source == "it" for source, _target, _name in relationships)


@pytest.mark.parametrize(
    ("text", "forward_relationship", "reverse_relationship"),
    [
        (
            "A student enrolls in many courses. A course includes many students.",
            ("student", "course", "enroll"),
            ("course", "student", "include"),
        ),
        (
            "A library stores many books. A book appears in many libraries.",
            ("library", "book", "store"),
            ("book", "library", "appear"),
        ),
    ],
)
def test_reciprocal_many_relationships_become_many_to_many(
    run_pipeline,
    text,
    forward_relationship,
    reverse_relationship,
):
    result = run_pipeline(text)
    relationships = relationship_map(result["er_json"])

    assert relationships[forward_relationship]["cardinality"] == "M:N"
    assert relationships[reverse_relationship]["cardinality"] == "M:N"
