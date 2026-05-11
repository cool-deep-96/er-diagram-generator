from app.output.json_generator import JSONGenerator
from app.pipeline import ERPipeline


class PipelineRunner:
    def __init__(self):
        self.pipeline = ERPipeline(use_slm=True)
        self.json_generator = JSONGenerator()

    def run(self, text: str):
        print("\n==============================")
        print("Input:", text)

        result = self.pipeline.run(text)
        context = result["context"]

        print("\n--- Extracted ---")
        print(context["extracted"])

        print("\n--- Classified Tokens ---")
        for token in context["tokens"]:
            token_copy = dict(token)
            token_copy.pop("retrieved", None)
            print(token_copy)

        print("\n--- ER JSON ---")
        print(self.json_generator.dumps(result["er_json"]))

        print("\n--- Graph Edges ---")
        for source, target, _key, data in result["graph"].edges(keys=True, data=True):
            print(
                f"{source} --{data['label']} "
                f"[{data.get('cardinality')}, {data.get('strength')}, {data.get('confidence')}]--> {target}"
            )
        print(f"Time Taken: {result['time_taken_seconds']:.3f} seconds")

        return result["er_json"]
