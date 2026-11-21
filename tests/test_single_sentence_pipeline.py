import pytest

from tests.helpers import entity_names, relationship_map


def test_easy_teacher_student_relationship(run_pipeline):
    result = run_pipeline("A teacher teaches students")
    er_json = result["er_json"]

    assert result["success"] is True
    assert {"teacher", "student"} <= entity_names(er_json)

    relationships = relationship_map(er_json)
    assert ("teacher", "student", "teach") in relationships
    assert relationships[("teacher", "student", "teach")]["confidence"] >= 0.5


def test_conjunction_extracts_multiple_relationships(run_pipeline):
    result = run_pipeline("A user creates posts and likes comments")
    er_json = result["er_json"]

    assert {"user", "post", "comment"} <= entity_names(er_json)

    relationships = relationship_map(er_json)
    assert ("user", "post", "create") in relationships
    assert ("user", "comment", "like") in relationships


def test_complex_education_sentence_extracts_all_relationships(run_pipeline):
    result = run_pipeline(
        "A student enrolls in courses and submits assignments while teachers evaluate assignments"
    )
    er_json = result["er_json"]

    assert {"student", "course", "assignment", "teacher"} <= entity_names(er_json)

    relationships = relationship_map(er_json)
    assert ("student", "course", "enroll") in relationships
    assert ("student", "assignment", "submit") in relationships
    assert ("teacher", "assignment", "evaluate") in relationships


@pytest.mark.parametrize(
    ("text", "expected_entities", "expected_relationship"),
    [
        ("A doctor treats patients", {"doctor", "patient"}, ("doctor", "patient", "treat")),
        ("A patient books appointments", {"patient", "appointment"}, ("patient", "appointment", "book")),
        ("An author writes books", {"author", "book"}, ("author", "book", "write")),
        ("A library stores books", {"library", "book"}, ("library", "book", "store")),
        ("A customer makes payments", {"customer", "payment"}, ("customer", "payment", "make")),
        ("An employee works in departments", {"employee", "department"}, ("employee", "department", "work")),
        ("A customer buys products", {"customer", "product"}, ("customer", "product", "buy")),
        ("A user reviews products", {"user", "product"}, ("user", "product", "review")),
        ("A manager approves invoices", {"manager", "invoice"}, ("manager", "invoice", "approve")),
        ("A system generates reports", {"system", "report"}, ("system", "report", "generate")),
        ("A product includes features", {"product", "feature"}, ("product", "feature", "include")),
        ("A department manages employees", {"department", "employee"}, ("department", "employee", "manage")),
    ],
)
def test_single_sentence_relationship_cases(
    run_pipeline,
    text,
    expected_entities,
    expected_relationship,
):
    result = run_pipeline(text)
    er_json = result["er_json"]

    assert result["success"] is True
    assert expected_entities <= entity_names(er_json)
    assert expected_relationship in relationship_map(er_json)
