import json
import traceback


def log_pipeline_result(result):
    context = result.get("context", {})
    er_json = result.get("er_json", {})

    print("\n================ PIPELINE TEST LOG ================")
    print(f"Input: {context.get('text', '<missing input>')}")
    print(f"Success: {result.get('success')}")
    print(f"Time Taken: {result.get('time_taken_seconds', 0.0):.3f} seconds")

    print("\n--- ER JSON ---")
    print(json.dumps(er_json, indent=2))

    print("\n--- Graph Edges ---")
    graph = result.get("graph")
    if graph is None or graph.number_of_edges() == 0:
        print("<no graph edges>")
    else:
        for source, target, _key, data in graph.edges(keys=True, data=True):
            print(
                f"{source} --{data['label']} "
                f"[{data.get('cardinality')}, {data.get('strength')}, "
                f"{data.get('confidence')}]--> {target}"
            )

    warnings = er_json.get("warnings", [])
    if warnings:
        print("\n--- Warnings ---")
        for warning in warnings:
            print(f"- {warning}")

    explanations = context.get("explanations", [])
    if explanations:
        print("\n--- Behavior Tree Trace ---")
        for item in explanations:
            print(f"{item.get('step')}: {'OK' if item.get('success') else 'FAILED'}")

    print("===================================================\n")


def log_pipeline_error(text, exc):
    print("\n================ PIPELINE TEST ERROR ===============")
    print(f"Input: {text}")
    print(f"Error: {exc.__class__.__name__}: {exc}")
    print("\n--- Traceback ---")
    print("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
    print("====================================================\n")
