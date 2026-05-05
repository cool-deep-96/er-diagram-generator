class Node:
    def run(self, context):
        raise NotImplementedError("Run method must be implemented")


# -----------------------------
# 🔹 Sequence Node
# -----------------------------
class SequenceNode(Node):
    def __init__(self, children):
        self.children = children

    def run(self, context):
        for child in self.children:
            result = child.run(context)
            if not result:
                return False
        return True


# -----------------------------
# 🔹 Condition Nodes
# -----------------------------
class HasEntitiesNode(Node):
    def run(self, context):
        return len(context.get("entities", [])) >= 2


class HasRelationshipNode(Node):
    def run(self, context):
        return len(context.get("relationships", [])) > 0


class HasCardinalityNode(Node):
    def run(self, context):
        return context.get("cardinality") is not None


# -----------------------------
# 🔹 Action Node
# -----------------------------
from app.tokenizer.dependency_mapper import DependencyMapper


class BuildERNode(Node):
    def __init__(self):
        self.mapper = DependencyMapper()

    def map_cardinality(self, cardinality):
        if cardinality == "many":
            return "1:N"
        if cardinality == "one":
            return "1:1"
        return "unknown"

    def run(self, context):
        text = context.get("text")
        cardinality = context.get("cardinality")

        if not text:
            return False

        relations = self.mapper.map_relationships(text)

        if not relations:
            return False

        mapped_cardinality = self.map_cardinality(cardinality)

        # attach cardinality to ALL relations
        for r in relations:
            r["cardinality"] = mapped_cardinality

        context["result"] = relations
        return True