# Pytest Pipeline Logging

## Purpose

The pytest logging feature gives test output similar to the readable logs from `tests/run_all.py`, while still keeping assert-based pytest validation.

It is useful when debugging ER extraction because every test can show:

- input requirement
- success status
- total pipeline execution time
- generated ER JSON
- NetworkX graph edges
- warnings
- behavior tree trace
- full traceback if pipeline execution fails

## Files Involved

- `tests/logging_utils.py`
  - Contains the formatting logic for pipeline logs and error traces.

- `tests/conftest.py`
  - Automatically logs every call to the shared `run_pipeline` fixture.
  - Adds a pytest option to disable logs when needed.

- `pytest.ini`
  - Sets `addopts = -s` so console output is visible during pytest runs.
  - This helps when running tests from the VS Code Testing panel.

## Example Log Output

```text
================ PIPELINE TEST LOG ================
Input: A library contains libraries, books, authors and patrons.
Success: True
Time Taken: 0.421 seconds

--- ER JSON ---
{
  "entities": [...],
  "relationships": [...],
  "attributes": [...],
  "warnings": []
}

--- Graph Edges ---
library --hold [M:N, strong, 0.9]--> book
book --appear [M:N, strong, 0.9]--> library

--- Behavior Tree Trace ---
validate entities: OK
validate relationships: OK
refine with SLM: OK
build ER JSON: OK
===================================================
```

## Error Trace Output

If the pipeline raises an exception during a test, the logger prints:

- input text
- exception type
- exception message
- full Python traceback

Pytest will still show its normal failure report after this, so the logging does not hide test failures.

## How To Use In Tests

Use the shared `run_pipeline` fixture:

```python
def test_example(run_pipeline):
    result = run_pipeline("A teacher teaches students")

    assert result["success"] is True
```

No extra logging call is needed. The fixture handles logging automatically.

## Running From VS Code

Because `pytest.ini` contains:

```ini
[pytest]
addopts = -s
testpaths = tests
```

VS Code's Testing panel should show the printed pipeline logs in the test output/details view.

## Running From Terminal

Run all pytest tests:

```powershell
python -B -m pytest
```

Run one test file:

```powershell
python -B -m pytest tests\test_multi_sentence_pipeline.py
```

## Disable Logging

To disable detailed logs from terminal:

```powershell
python -B -m pytest --no-pipeline-log
```

Or use an environment variable:

```powershell
$env:PIPELINE_TEST_LOG="0"
python -B -m pytest
```

To enable it again:

```powershell
$env:PIPELINE_TEST_LOG="1"
python -B -m pytest
```

## Why This Helps The Project

The ER pipeline contains several stages: NLP extraction, token classification, RAG retrieval, behavior tree validation, optional SLM refinement, JSON generation, and graph building.

When a test fails, a simple assertion error may not explain where the pipeline went wrong. Console pipeline logs make debugging faster by showing the actual ER JSON and graph generated during the test.

This gives the project both:

- strict automated validation through pytest assertions
- readable runtime visibility similar to `run_all.py`
