import pytest

from tests.helpers import relationship_map


def test_explicit_many_sets_one_to_many_cardinality(run_pipeline):
    result = run_pipeline("A customer places many orders")
    relationships = relationship_map(result["er_json"])

    assert ("customer", "order", "place") in relationships
    assert relationships[("customer", "order", "place")]["cardinality"] == "1:N"


def test_multiple_keyword_sets_one_to_many_cardinality(run_pipeline):
    result = run_pipeline("A customer places multiple orders")
    relationships = relationship_map(result["er_json"])

    assert ("customer", "order", "place") in relationships
    assert relationships[("customer", "order", "place")]["cardinality"] == "1:N"


def test_belongs_to_marks_relationship_as_weak(run_pipeline):
    result = run_pipeline("An order item belongs to an order")
    relationships = relationship_map(result["er_json"])

    assert ("item", "order", "belong") in relationships
    assert relationships[("item", "order", "belong")]["strength"] == "weak"


@pytest.mark.parametrize(
    ("text", "expected_relationship", "expected_cardinality"),
    [
        ("A teacher teaches many students", ("teacher", "student", "teach"), "1:N"),
        ("A library stores multiple books", ("library", "book", "store"), "1:N"),
        ("A doctor treats several patients", ("doctor", "patient", "treat"), "1:N"),
        ("A customer places one order", ("customer", "order", "place"), "1:1"),
        ("A user creates multiple posts", ("user", "post", "create"), "1:N"),
        ("A department manages many employees", ("department", "employee", "manage"), "1:N"),
        ("An author writes several books", ("author", "book", "write"), "1:N"),
        ("A patient books one appointment", ("patient", "appointment", "book"), "1:1"),
    ],
)
def test_cardinality_cases(run_pipeline, text, expected_relationship, expected_cardinality):
    result = run_pipeline(text)
    relationships = relationship_map(result["er_json"])

    assert expected_relationship in relationships
    assert relationships[expected_relationship]["cardinality"] == expected_cardinality


@pytest.mark.parametrize(
    ("text", "expected_relationship"),
    [
        ("An order item belongs to an order", ("item", "order", "belong")),
        ("A chapter belongs to a book", ("chapter", "book", "belong")),
        ("A payment depends on an invoice", ("payment", "invoice", "depend")),
        ("A profile belongs to a user", ("profile", "user", "belong")),
        ("A line item depends on an order", ("item", "order", "depend")),
    ],
)
def test_weak_relationship_cases(run_pipeline, text, expected_relationship):
    result = run_pipeline(text)
    relationships = relationship_map(result["er_json"])

    assert expected_relationship in relationships
    assert relationships[expected_relationship]["strength"] == "weak"


@pytest.mark.parametrize(
    ("text", "expected_relationship"),
    [
        ("A teacher teaches students", ("teacher", "student", "teach")),
        ("A customer places orders", ("customer", "order", "place")),
        ("A user creates posts", ("user", "post", "create")),
        ("A doctor treats patients", ("doctor", "patient", "treat")),
        ("An author writes books", ("author", "book", "write")),
    ],
)
def test_strong_relationship_cases(run_pipeline, text, expected_relationship):
    result = run_pipeline(text)
    relationships = relationship_map(result["er_json"])

    assert expected_relationship in relationships
    assert relationships[expected_relationship]["strength"] == "strong"
