from app.tokenizer.phrase_extractor import PhraseExtractor
from app.tokenizer.cleaner import PhraseCleaner
from app.tokenizer.classifier import TokenClassifier
from app.behaviour_tree.engine import BehaviourTreeEngine
from app.tokenizer.dependency_mapper import DependencyMapper
from app.graph_builder.er_graph import ERGraphBuilder


class PipelineRunner:
    def __init__(self):
        self.extractor = PhraseExtractor()
        self.cleaner = PhraseCleaner()
        self.classifier = TokenClassifier()
        self.mapper = DependencyMapper()
        self.engine = BehaviourTreeEngine()

    def run(self, text: str):
        print("\n==============================")
        print("Input:", text)

        # -----------------------------
        # Dependency Mapping
        # -----------------------------
        deps = self.mapper.map_relationships(text)

        print("\n--- Dependency Mapping ---")
        for d in deps:
            print(d)

        # -----------------------------
        # Extraction
        # -----------------------------
        extracted = self.extractor.extract(text)
        print("\nExtracted:", extracted)

        # -----------------------------
        # Classification
        # -----------------------------
        tokens = []
        seen = set()

        for np in extracted["noun_phrases"]:
            cleaned = self.cleaner.clean_noun_phrase(np)

            if cleaned["entity"]:
                val = cleaned["entity"]
                if val not in seen:
                    tokens.append(self.classifier.classify(val))
                    seen.add(val)

            for mod in cleaned["modifiers"]:
                val = mod["value"]
                if val not in seen:
                    tokens.append(self.classifier.classify(val))
                    seen.add(val)

        for v in extracted["verbs"]:
            clean_v = self.cleaner.clean_verb(v)

            if clean_v not in seen:
                tokens.append(self.classifier.classify(clean_v))
                seen.add(clean_v)

        print("\n--- Classified Tokens ---")
        for t in tokens:
            print(t)

        # -----------------------------
        # Behaviour Tree
        # -----------------------------
        context = {
            "text": text,
            "entities": [],
            "relationships": [],
            "cardinality": None,
            "result": []
        }

        for t in tokens:
            if t["type"] == "ENTITY":
                context["entities"].append(t["value"])
            elif t["type"] == "RELATIONSHIP":
                context["relationships"].append(t["value"])
            elif t["type"] == "CARDINALITY":
                context["cardinality"] = t["value"]

        success, result = self.engine.run(context)

        print("\n--- Behaviour Tree Output ---")
        print("Success:", success)
        print("Result:", result)

        # -----------------------------
        # Graph
        # -----------------------------
        if success:
            graph_builder = ERGraphBuilder()
            graph = graph_builder.build(result)
            graph_builder.display()

        return result