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
        print(f"\n🔹 Test {i} ({test['level']})")
        runner.run(test["input"])

    print("\n===== DONE =====")


if __name__ == "__main__":
    main()