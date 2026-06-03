import os
import sys

import pytest

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.pipeline import ERPipeline


@pytest.fixture(scope="session")
def pipeline():
    return ERPipeline(use_slm=True)


@pytest.fixture
def run_pipeline(pipeline):
    def _run(text):
        return pipeline.run(text)

    return _run
