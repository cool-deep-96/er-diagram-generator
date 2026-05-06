import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from tests.test_cases import TEST_CASES
from tests.pipeline_runner import PipelineRunner
from app.knowledge.knowledge_loader import KnowledgeLoader


def main():
    print("\n===== RUNNING FULL PIPELINE TESTS =====\n")

    # Load knowledge once
    loader = KnowledgeLoader()
    loader.load_knowledge()

    runner = PipelineRunner()

    for i, test in enumerate(TEST_CASES, 1):
        print(f"\nTest {i} ({test['level']})")
        runner.run(test["input"])

    print("\n===== DONE =====")


if __name__ == "__main__":
    main()
