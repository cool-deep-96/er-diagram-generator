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
