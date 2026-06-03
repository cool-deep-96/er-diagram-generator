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
