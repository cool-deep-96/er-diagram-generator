from app.behaviour_tree.nodes import (
    ActionNode,
    CacheDecorator,
    ConfidenceThresholdDecorator,
    ExplainDecorator,
    FallbackDecorator,
    HasEntitiesNode,
    HasRelationshipNode,
    RetryDecorator,
    SequenceNode,
)
from app.config.settings import SLM_ALWAYS_REFINE, WARN_THRESHOLD


class BehaviourTreeEngine:
    def __init__(self, slm_action=None, build_action=None):
        slm_node = ActionNode("infer_with_slm", slm_action or self._noop)
        slm_refinement_node = CacheDecorator(slm_node, "slm_refinement")
        build_node = ActionNode("build_er_json", build_action or self._legacy_build)

        if SLM_ALWAYS_REFINE:
            slm_step = slm_refinement_node
        else:
            slm_step = ConfidenceThresholdDecorator(
                slm_refinement_node,
                key="overall_confidence",
                threshold=WARN_THRESHOLD,
            )

        self.tree = SequenceNode([
            ExplainDecorator(HasEntitiesNode(), "validate entities"),
            FallbackDecorator(
                ExplainDecorator(HasRelationshipNode(), "validate relationships"),
                RetryDecorator(slm_refinement_node, attempts=1),
            ),
            ExplainDecorator(slm_step, "refine with SLM"),
            ExplainDecorator(build_node, "build ER JSON"),
        ])

    def run(self, context):
        success = self.tree.run(context)
        return success, context.get("er_json") or context.get("result")

    def _noop(self, context):
        return True

    def _legacy_build(self, context):
        relationships = context.get("relationships", [])
        if not relationships:
            return False
        context["result"] = relationships
        return True
