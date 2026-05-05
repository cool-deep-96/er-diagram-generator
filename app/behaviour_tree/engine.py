from app.behaviour_tree.nodes import (
    SequenceNode,
    HasEntitiesNode,
    HasRelationshipNode,
    HasCardinalityNode,
    BuildERNode
)


class BehaviourTreeEngine:
    def __init__(self):
        self.tree = SequenceNode([
            HasEntitiesNode(),
            HasRelationshipNode(),
            BuildERNode()
        ])

    def run(self, context):
        success = self.tree.run(context)
        return success, context.get("result")