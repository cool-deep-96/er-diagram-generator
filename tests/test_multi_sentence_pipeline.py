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
