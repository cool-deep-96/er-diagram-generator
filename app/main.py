import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.output.json_generator import JSONGenerator
from app.pipeline import ERPipeline


def main():
    text = "A student enrolls in courses and submits assignments while teachers evaluate assignments"
    pipeline = ERPipeline(use_slm=True)
    result = pipeline.run(text)

    print("Input:", text)
    print("\n--- ER JSON ---")
    print(JSONGenerator().dumps(result["er_json"]))

    print("\n--- Graph Edges ---")
    for source, target, _key, data in result["graph"].edges(keys=True, data=True):
        print(
            f"{source} --{data['label']} "
            f"[{data.get('cardinality')}, {data.get('strength')}, {data.get('confidence')}]--> {target}"
        )
    print(f"Time Taken: {result['time_taken_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
