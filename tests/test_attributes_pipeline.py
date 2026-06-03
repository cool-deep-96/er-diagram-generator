from tests.helpers import attribute_pairs, entity_names, relationship_map


def test_has_phrase_extracts_attributes(run_pipeline):
    result = run_pipeline("A student has name, roll number, and email")
    er_json = result["er_json"]

    assert {"student"} <= entity_names(er_json)
    assert {
        ("student", "name"),
        ("student", "roll number"),
        ("student", "email"),
    } <= attribute_pairs(er_json)

    relationships = relationship_map(er_json)
    assert ("student", "name", "have") not in relationships


def test_described_by_phrase_extracts_attributes(run_pipeline):
    result = run_pipeline("Books are described by title and pages.")
    er_json = result["er_json"]

    assert {"book"} <= entity_names(er_json)
    assert {
        ("book", "title"),
        ("book", "pages"),
    } <= attribute_pairs(er_json)

    relationships = relationship_map(er_json)
    assert ("book", "title", "describe") not in relationships
    assert ("book", "pages", "describe") not in relationships
