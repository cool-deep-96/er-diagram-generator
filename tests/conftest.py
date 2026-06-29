import os
import sys

import pytest

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.pipeline import ERPipeline
from tests.logging_utils import log_pipeline_error, log_pipeline_result


def pytest_addoption(parser):
    parser.addoption(
        "--no-pipeline-log",
        action="store_true",
        default=False,
        help="Disable detailed ER pipeline logs during tests.",
    )


@pytest.fixture(scope="session")
def pipeline_logging_enabled(pytestconfig):
    env_value = os.getenv("PIPELINE_TEST_LOG")
    if env_value is not None:
        return env_value.strip().lower() not in {"0", "false", "no", "off"}
    return not pytestconfig.getoption("--no-pipeline-log")


@pytest.fixture(scope="session")
def pipeline():
    return ERPipeline(use_slm=True)


@pytest.fixture
def run_pipeline(pipeline, pipeline_logging_enabled):
    def _run(text):
        try:
            result = pipeline.run(text)
        except Exception as exc:
            if pipeline_logging_enabled:
                log_pipeline_error(text, exc)
            raise

        if pipeline_logging_enabled:
            log_pipeline_result(result)
        return result

    return _run
