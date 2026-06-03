import pytest


@pytest.mark.parametrize(
    "text",
    [
        "A teacher teaches students",
        "A customer places multiple orders",
        "A student enrolls in courses and submits assignments",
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
    ],
)
def test_invalid_queries_do_not_build_complete_er_output(run_pipeline, text):
    result = run_pipeline(text)

    assert result["success"] is False
    assert not result["er_json"]["relationships"]
    assert "Could not build a complete ER structure." in result["er_json"]["warnings"]
