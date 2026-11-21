import pytest


@pytest.mark.parametrize(
    "text",
    [
        "A teacher teaches students",
        "A customer places multiple orders",
        "A student enrolls in courses and submits assignments",
        "A doctor treats patients",
        "A library stores books",
        "A product has name, price, and description",
        "Books are described by title and pages.",
        "A customer places orders. Orders include products.",
        "A department manages employees. Employees submit reports.",
        "A library stores many books. A book appears in many libraries.",
    ],
)
def test_valid_queries_build_er_output(run_pipeline, text):
    result = run_pipeline(text)

    assert result["success"] is True
    assert result["er_json"]["entities"]
    assert result["er_json"]["relationships"]


@pytest.mark.parametrize(
    "text",
    [
        "Beautiful dashboard quickly and silently",
        "Fast blue quietly",
        "Quickly silently beautifully",
        "The bright red very softly",
        "Amazing elegant and blue",
        "Running without subject or object",
        "Only many several few",
        "Name email price status",
    ],
)
def test_invalid_queries_do_not_build_complete_er_output(run_pipeline, text):
    result = run_pipeline(text)

    assert result["success"] is False
    assert not result["er_json"]["relationships"]
    assert "Could not build a complete ER structure." in result["er_json"]["warnings"]
