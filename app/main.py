import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.output.json_generator import JSONGenerator
from app.pipeline import ERPipeline


def main():
    pipeline = ERPipeline(use_slm=True)
    json_generator = JSONGenerator()

    print("Interactive ER requirement parser")
    print("Enter 'quit' or 'exit' to stop.\n")

    while True:
        try:
            text = input("Type your query: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if text.lower() in {"quit", "exit"}:
            print("Exiting.")
            break
        if not text:
            print("Please enter a requirement sentence.\n")
            continue

        result = pipeline.run(text)
        print("\n--- ER JSON ---")
        print(json_generator.dumps(result["er_json"]))

        print("\n--- Graph Edges ---")
        graph = result["graph"]
        if graph.number_of_edges() == 0:
            print("<no graph edges>")
        else:
            for source, target, _key, data in graph.edges(keys=True, data=True):
                print(
                    f"{source} --{data['label']} "
                    f"[{data.get('cardinality')}, {data.get('strength')}, "
                    f"{data.get('confidence')}]--> {target}"
                )
        print(f"Success: {result['success']}")
        print(f"Time Taken: {result['time_taken_seconds']:.3f} seconds\n")


if __name__ == "__main__":
    main()
