import time

from app.behaviour_tree.engine import BehaviourTreeEngine
from app.config.settings import ACCEPT_THRESHOLD, WARN_THRESHOLD
from app.graph_builder.er_graph import ERGraphBuilder
from app.inference.local_llm import LocalLLMClient
from app.knowledge.knowledge_loader import KnowledgeLoader
from app.knowledge.retriever import KnowledgeRetriever
from app.output.json_generator import JSONGenerator
from app.tokenizer.classifier import TokenClassifier
from app.tokenizer.cleaner import PhraseCleaner
from app.tokenizer.dependency_mapper import DependencyMapper
from app.tokenizer.phrase_extractor import PhraseExtractor


class ERPipeline:
    def __init__(self, use_slm: bool = True):
        self.use_slm = use_slm
        self.loader = KnowledgeLoader()
        self.extractor = PhraseExtractor()
        self.cleaner = PhraseCleaner()
        self.classifier = TokenClassifier()
        self.mapper = DependencyMapper()
        self.retriever = KnowledgeRetriever()
        self.llm = LocalLLMClient()
        self.json_generator = JSONGenerator()
        self.engine = BehaviourTreeEngine(
            slm_action=self._infer_with_slm,
            build_action=self._build_er_json,
        )

    def run(self, text: str):
        start_time = time.perf_counter()
        self.loader.load_knowledge()
        context = self._prepare_context(text)
        success, er_json = self.engine.run(context)

        if not success:
            er_json = self.json_generator.generate(
                entities=context.get("entities", []),
                relationships=context.get("relationships", []),
                attributes=context.get("attributes", []),
                warnings=context.get("warnings", []) + ["Could not build a complete ER structure."],
            )

        graph_builder = ERGraphBuilder()
        graph = graph_builder.build(er_json.get("relationships", []))
        elapsed = time.perf_counter() - start_time
        context["time_taken_seconds"] = round(elapsed, 3)
        return {
            "success": success,
            "er_json": er_json,
            "graph": graph,
            "context": context,
            "time_taken_seconds": round(elapsed, 3),
        }

    def _prepare_context(self, text: str):
        extracted = self.extractor.extract(text)
        dependency_relationships = self.mapper.map_relationships(text)
        dependency_entities = {
            value
            for rel in dependency_relationships
            for value in [rel.get("entity_1"), rel.get("entity_2")]
            if value
        }
        dependency_verbs = {rel["relationship"] for rel in dependency_relationships}

        tokens = []
        token_by_value = {}
        explicit_cardinality = None

        for phrase in extracted["noun_phrases"]:
            cleaned = self.cleaner.clean_noun_phrase(phrase)
            entity = cleaned["entity"]

            if entity:
                token = self.classifier.classify(
                    entity,
                    dependency_score=0.85 if entity in dependency_entities else 0.65,
                    expected_type="ENTITY",
                )
                self._store_token(token, tokens, token_by_value)

            for modifier in cleaned["modifiers"]:
                explicit_cardinality = modifier["value"]
                token = self.classifier.classify(modifier["value"], expected_type="CARDINALITY")
                self._store_token(token, tokens, token_by_value)

        for verb in extracted["verbs"]:
            cleaned_verb = self.cleaner.clean_verb(verb)
            token = self.classifier.classify(
                cleaned_verb,
                dependency_score=0.9 if cleaned_verb in dependency_verbs else 0.65,
                expected_type="RELATIONSHIP",
            )
            self._store_token(token, tokens, token_by_value)

        entities = self._accepted_entities(tokens, dependency_entities)
        attributes = self._extract_attributes(text, dependency_relationships)
        relationships = self._normalize_relationships(
            dependency_relationships,
            explicit_cardinality=explicit_cardinality,
            token_by_value=token_by_value,
            attributes=attributes,
        )
        retrieved = self._retrieve_context(text, tokens)

        overall_confidence = self._overall_confidence(entities, relationships)
        return {
            "text": text,
            "extracted": extracted,
            "tokens": tokens,
            "entities": entities,
            "relationships": relationships,
            "attributes": attributes,
            "cardinality": explicit_cardinality,
            "retrieved": retrieved,
            "warnings": [],
            "overall_confidence": overall_confidence,
            "result": relationships,
        }

    def _store_token(self, token, tokens, token_by_value):
        if token["value"] in token_by_value:
            return
        tokens.append(token)
        token_by_value[token["value"]] = token

    def _accepted_entities(self, tokens, dependency_entities):
        entities = {}

        for token in tokens:
            if token["type"] != "ENTITY":
                continue
            confidence = token["confidence"]
            if confidence < WARN_THRESHOLD and token["value"] not in dependency_entities:
                continue
            entities[token["value"]] = {
                "name": token["value"],
                "confidence": max(confidence, 0.65 if token["value"] in dependency_entities else confidence),
                "evidence": token.get("evidence", []),
            }

        for entity in dependency_entities:
            entities.setdefault(entity, {
                "name": entity,
                "confidence": 0.75,
                "evidence": ["dependency"],
            })

        return list(entities.values())

    def _normalize_relationships(self, dependency_relationships, explicit_cardinality, token_by_value, attributes):
        relationships = []
        attribute_names = {item["name"].split()[0] for item in attributes}
        for rel in dependency_relationships:
            name = rel["relationship"]
            if name in {"have", "has"} and rel["entity_2"] in attribute_names:
                continue
            token = token_by_value.get(name, {})
            evidence = sorted(set(rel.get("evidence", []) + token.get("evidence", [])))
            confidence = max(float(rel.get("confidence", 0.0)), float(token.get("confidence", 0.0)))
            relationships.append({
                "source": rel["entity_1"],
                "target": rel["entity_2"],
                "name": name,
                "strength": self._infer_strength(name),
                "cardinality": self._infer_cardinality(rel, explicit_cardinality),
                "confidence": round(confidence, 3),
                "evidence": evidence,
                "text_span": rel.get("text_span"),
            })
        return relationships

    def _extract_attributes(self, text, dependency_relationships):
        attribute_sources = [
            rel["entity_1"]
            for rel in dependency_relationships
            if rel["relationship"] in {"have", "has"}
        ]
        if not attribute_sources:
            return []

        lowered = text.lower()
        marker = " has " if " has " in lowered else " have "
        if marker not in lowered:
            return []

        source = attribute_sources[0]
        raw_attributes = lowered.split(marker, 1)[1]
        raw_attributes = raw_attributes.replace(" and ", ",")
        attributes = []

        for item in raw_attributes.split(","):
            name = item.strip().strip(".")
            for article in ["a ", "an ", "the "]:
                if name.startswith(article):
                    name = name[len(article):]
            if not name:
                continue
            attributes.append({
                "entity": source,
                "name": name,
                "confidence": 0.8,
                "evidence": ["rule", "spacy"],
            })

        return attributes

    def _infer_strength(self, relationship_name):
        weak_words = {"belong", "depend", "own", "identify", "compose", "part", "contain", "include"}
        if relationship_name in weak_words:
            return "weak"
        return "strong"

    def _infer_cardinality(self, rel, explicit_cardinality):
        if explicit_cardinality == "one":
            return "1:1"
        if explicit_cardinality in {"many", "multiple", "several"}:
            return "1:N"

        span = (rel.get("text_span") or "").lower()
        source_plural = rel["entity_1"].endswith("s")
        target_plural = rel["entity_2"].endswith("s")

        if "many" in span or "multiple" in span or "several" in span:
            return "1:N"
        if "each" in span and ("many" in span or "multiple" in span):
            return "1:N"
        if source_plural and target_plural:
            return "M:N"
        if target_plural:
            return "1:N"
        if source_plural:
            return "N:1"
        return "unknown"

    def _retrieve_context(self, text, tokens):
        queries = [text] + [token["value"] for token in tokens[:8]]
        results = []
        seen = set()
        for query in queries:
            for item in self.retriever.query(query, top_k=3):
                key = item["text"]
                if key in seen:
                    continue
                results.append(item)
                seen.add(key)
        return sorted(results, key=lambda item: item.get("confidence", 0.0), reverse=True)

    def _overall_confidence(self, entities, relationships):
        scores = [item.get("confidence", 0.0) for item in entities + relationships]
        if not scores:
            return 0.0
        return round(sum(scores) / len(scores), 3)

    def _infer_with_slm(self, context):
        if not self.use_slm:
            return True

        candidates = {
            "entities": context.get("entities", []),
            "relationships": context.get("relationships", []),
            "attributes": context.get("attributes", []),
        }
        response = self.llm.infer_er_details(context["text"], candidates, context.get("retrieved", []))
        context["slm_response"] = response
        context.setdefault("warnings", []).extend(response.get("warnings", []))

        if not response.get("available"):
            return True

        self._merge_slm_entities(context, response.get("entities", []))
        self._merge_slm_relationships(context, response.get("relationships", []))
        context["attributes"] = self._merge_attributes(context.get("attributes", []), response.get("attributes", []))
        context["overall_confidence"] = self._overall_confidence(context["entities"], context["relationships"])
        return True

    def _merge_slm_entities(self, context, slm_entities):
        existing = {item["name"]: item for item in context["entities"]}
        attribute_names = {
            self._normalize_label(item.get("name", ""))
            for item in context.get("attributes", [])
        }
        for item in slm_entities:
            name = item.get("name")
            if not name:
                continue
            if self._normalize_label(name) in attribute_names and name not in existing:
                continue
            confidence = round(float(item.get("confidence", 0.6)), 3)
            if name in existing:
                existing[name]["confidence"] = max(existing[name]["confidence"], confidence)
                existing[name]["evidence"] = sorted(set(existing[name].get("evidence", []) + ["slm"]))
            elif confidence >= WARN_THRESHOLD:
                existing[name] = {"name": name, "confidence": confidence, "evidence": ["slm"]}
        context["entities"] = list(existing.values())

    def _merge_slm_relationships(self, context, slm_relationships):
        existing = {
            (item["source"], item["target"], item["name"]): item
            for item in context["relationships"]
        }
        for item in slm_relationships:
            key = (item.get("source"), item.get("target"), item.get("name"))
            if not all(key):
                continue
            confidence = round(float(item.get("confidence", 0.6)), 3)
            if key in existing:
                rel = existing[key]
                rel["confidence"] = max(rel.get("confidence", 0.0), confidence)
                rel["cardinality"] = item.get("cardinality") or rel.get("cardinality", "unknown")
                rel["strength"] = item.get("strength") or rel.get("strength", "unknown")
                rel["evidence"] = sorted(set(rel.get("evidence", []) + ["slm"]))
            elif confidence >= WARN_THRESHOLD:
                existing[key] = {
                    "source": key[0],
                    "target": key[1],
                    "name": key[2],
                    "cardinality": item.get("cardinality", "unknown"),
                    "strength": item.get("strength", "unknown"),
                    "confidence": confidence,
                    "evidence": ["slm"],
                }
        context["relationships"] = list(existing.values())

    def _merge_attributes(self, existing, incoming):
        merged = {(item.get("entity"), item.get("name")): item for item in existing}
        for item in incoming:
            key = (item.get("entity"), item.get("name"))
            if not all(key):
                continue
            if float(item.get("confidence", 0.0)) >= WARN_THRESHOLD:
                merged[key] = item
        return list(merged.values())

    def _build_er_json(self, context):
        attributes = context.get("attributes", [])
        attribute_entities = {item.get("entity") for item in attributes}
        attribute_terms = set()
        for item in attributes:
            name = item.get("name", "")
            if name:
                attribute_terms.add(self._normalize_label(name))
                attribute_terms.add(self._normalize_label(name.split()[-1]))

        accepted_entities = [
            item for item in context.get("entities", [])
            if item.get("confidence", 0.0) >= WARN_THRESHOLD
            and (
                self._normalize_label(item.get("name", "")) not in attribute_terms
                or item.get("name") in attribute_entities
            )
        ]
        accepted_relationships = [
            item for item in context.get("relationships", [])
            if item.get("confidence", 0.0) >= WARN_THRESHOLD
        ]

        warnings = list(context.get("warnings", []))
        for item in accepted_entities + accepted_relationships:
            if item.get("confidence", 0.0) < ACCEPT_THRESHOLD:
                label = item.get("name") or f"{item.get('source')}->{item.get('target')}"
                warnings.append(f"Accepted uncertain ER element: {label}")

        context["er_json"] = self.json_generator.generate(
            entities=accepted_entities,
            relationships=accepted_relationships,
            attributes=attributes,
            warnings=warnings,
        )
        context["result"] = accepted_relationships
        return bool(accepted_entities and (accepted_relationships or attributes))

    def _normalize_label(self, value):
        return str(value).lower().replace("_", " ").strip()
