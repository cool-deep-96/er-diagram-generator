class Node:
    def run(self, context):
        raise NotImplementedError("Run method must be implemented")


class SequenceNode(Node):
    def __init__(self, children):
        self.children = children

    def run(self, context):
        for child in self.children:
            if not child.run(context):
                return False
        return True


class SelectorNode(Node):
    def __init__(self, children):
        self.children = children

    def run(self, context):
        for child in self.children:
            if child.run(context):
                return True
        return False


class ConditionNode(Node):
    def __init__(self, name, predicate):
        self.name = name
        self.predicate = predicate

    def run(self, context):
        result = bool(self.predicate(context))
        context.setdefault("trace", []).append({"node": self.name, "status": result})
        return result


class ActionNode(Node):
    def __init__(self, name, action):
        self.name = name
        self.action = action

    def run(self, context):
        result = bool(self.action(context))
        context.setdefault("trace", []).append({"node": self.name, "status": result})
        return result


class DecoratorNode(Node):
    def __init__(self, child):
        self.child = child


class RetryDecorator(DecoratorNode):
    def __init__(self, child, attempts=2):
        super().__init__(child)
        self.attempts = attempts

    def run(self, context):
        for _ in range(self.attempts):
            if self.child.run(context):
                return True
        return False


class ConfidenceThresholdDecorator(DecoratorNode):
    def __init__(self, child, key, threshold):
        super().__init__(child)
        self.key = key
        self.threshold = threshold

    def run(self, context):
        if float(context.get(self.key, 0.0)) >= self.threshold:
            return True
        return self.child.run(context)


class FallbackDecorator(DecoratorNode):
    def __init__(self, child, fallback):
        super().__init__(child)
        self.fallback = fallback

    def run(self, context):
        if self.child.run(context):
            return True
        return self.fallback.run(context)


class CacheDecorator(DecoratorNode):
    def __init__(self, child, cache_key):
        super().__init__(child)
        self.cache_key = cache_key

    def run(self, context):
        cache = context.setdefault("_cache", {})
        if self.cache_key in cache:
            return cache[self.cache_key]
        result = self.child.run(context)
        cache[self.cache_key] = result
        return result


class ExplainDecorator(DecoratorNode):
    def __init__(self, child, label):
        super().__init__(child)
        self.label = label

    def run(self, context):
        result = self.child.run(context)
        context.setdefault("explanations", []).append({"step": self.label, "success": result})
        return result


class HasEntitiesNode(ConditionNode):
    def __init__(self):
        super().__init__("has_entities", lambda context: len(context.get("entities", [])) >= 2)


class HasRelationshipNode(ConditionNode):
    def __init__(self):
        super().__init__("has_relationships", lambda context: len(context.get("relationships", [])) > 0)


class HasCardinalityNode(ConditionNode):
    def __init__(self):
        super().__init__("has_cardinality", lambda context: context.get("cardinality") is not None)


class BuildERNode(ActionNode):
    def __init__(self):
        super().__init__("build_er_json", self._build)

    def _build(self, context):
        if context.get("er_json"):
            return True
        relationships = context.get("relationships", [])
        if not relationships:
            return False
        context["result"] = relationships
        return True
