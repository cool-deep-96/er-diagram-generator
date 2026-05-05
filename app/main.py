from app.tokenizer.phrase_extractor import PhraseExtractor
from app.tokenizer.cleaner import PhraseCleaner
from app.tokenizer.classifier import TokenClassifier
from app.behaviour_tree.engine import BehaviourTreeEngine
from app.knowledge.knowledge_loader import KnowledgeLoader
from app.knowledge.chroma_client import ChromaClient
from app.tokenizer.dependency_mapper import DependencyMapper
from app.graph_builder.er_graph import ERGraphBuilder

def main():
    

    loader = KnowledgeLoader()
    loader.load_knowledge()
    

    client = ChromaClient()
    collection = client.get_collection()

    # print("\n--- ALL KNOWLEDGE ---")
    # print(collection.get())
    
    text = "A student enrolls in courses and submits assignments while teachers evaluate assignments"


    mapper = DependencyMapper()
    deps = mapper.map_relationships(text)

    print("\n--- Dependency Mapping ---")
    for d in deps:
        print(d)

    extractor = PhraseExtractor()
    cleaner = PhraseCleaner()
    classifier = TokenClassifier()

    extracted = extractor.extract(text)
    

    print("Input:", text)
    print("\nExtracted:", extracted)
    print("\n--- Classified Tokens ---")

    tokens = []
    seen = set()

    # --- Noun phrases ---
    for np in extracted["noun_phrases"]:
        cleaned = cleaner.clean_noun_phrase(np)

        # ENTITY
        if cleaned["entity"]:
            val = cleaned["entity"]
            if val not in seen:
                tokens.append(classifier.classify(val))
                seen.add(val)

        # MODIFIERS (like "many")
        for mod in cleaned["modifiers"]:
            val = mod["value"]
            if val not in seen:
                tokens.append(classifier.classify(val))
                seen.add(val)

    # --- Verbs ---
    print("\nDEBUG VERBS:", extracted["verbs"])  # 👈 keep this temporarily

    for v in extracted["verbs"]:
        clean_v = cleaner.clean_verb(v)
        print("Processing verb:", clean_v)       # 👈 debug

        if clean_v not in seen:
            tokens.append(classifier.classify(clean_v))
            seen.add(clean_v)

    # Print result
    for t in tokens:
        print(t)
        
    # -----------------------------
    # Build context from tokens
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

    # -----------------------------
    # Run Behaviour Tree
    # -----------------------------
    engine = BehaviourTreeEngine()
    success, result = engine.run(context)

    print("\n--- Behaviour Tree Output ---")
    print("Success:", success)
    print("Result:", result)
    
    if success:
        graph_builder = ERGraphBuilder()
        graph = graph_builder.build(result)
        graph_builder.display()


if __name__ == "__main__":
    main()