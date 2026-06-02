import time
import re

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
        sentences = self._split_sentences(text)
        if len(sentences) <= 1:
            context = self._prepare_sentence_context(text, sentence_index=0)
            context["sentences"] = sentences or [text]
            return context
        return self._prepare_requirement_context(text, sentences)

    def _prepare_sentence_context(self, text: str, sentence_index: int | None = None):
        extracted = self.extractor.extract(text)
        dependency_relationships = self.mapper.map_relationships(text)
        if sentence_index is not None:
            for rel in dependency_relationships:
                rel.setdefault("evidence", []).append(f"sentence_{sentence_index + 1}")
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
        attributes = self._merge_context_attributes(
            attributes,
            self._extract_described_by_attributes(text, sentence_index),
        )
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

    def _prepare_requirement_context(self, text: str, sentences: list[str]):
        shared = {
            "text": text,
            "sentences": sentences,
            "extracted": {"noun_phrases": [], "verbs": []},
            "tokens": [],
            "entities": [],
            "relationships": [],
            "attributes": [],
            "cardinality": None,
            "retrieved": [],
            "warnings": [],
            "sentence_contexts": [],
            "entity_registry": {},
            "recent_singular_entity": None,
            "recent_plural_entity": None,
            "result": [],
        }
        token_by_value = {}
        retrieved_seen = set()

        for index, sentence in enumerate(sentences):
            sentence_context = self._prepare_sentence_context(sentence, sentence_index=index)
            shared["sentence_contexts"].append(sentence_context)
            shared["extracted"]["noun_phrases"].extend(sentence_context["extracted"]["noun_phrases"])
            shared["extracted"]["verbs"].extend(sentence_context["extracted"]["verbs"])

            for token in sentence_context["tokens"]:
                self._store_token(token, shared["tokens"], token_by_value)

            self._merge_entities_into_shared(shared, sentence_context["entities"])
            self._resolve_relationship_references(shared, sentence_context["relationships"])
            shared["relationships"] = self._merge_context_relationships(
                shared["relationships"],
                sentence_context["relationships"],
            )
            shared["attributes"] = self._merge_context_attributes(
                shared["attributes"],
                sentence_context["attributes"],
            )

            if sentence_context.get("cardinality"):
                shared["cardinality"] = sentence_context["cardinality"]

            for warning in sentence_context.get("warnings", []):
                if warning not in shared["warnings"]:
                    shared["warnings"].append(warning)

            for item in sentence_context.get("retrieved", []):
                key = item["text"]
                if key in retrieved_seen:
                    continue
                shared["retrieved"].append(item)
                retrieved_seen.add(key)

            self._update_recent_entities(shared, sentence_context)

        for item in self._retrieve_context(text, shared["tokens"]):
            key = item["text"]
            if key not in retrieved_seen:
                shared["retrieved"].append(item)
                retrieved_seen.add(key)

        shared["relationships"] = self._aggregate_pair_cardinalities(shared["relationships"])
        shared["overall_confidence"] = self._overall_confidence(shared["entities"], shared["relationships"])
        shared["result"] = shared["relationships"]
        return shared

    def _store_token(self, token, tokens, token_by_value):
        if token["value"] in token_by_value:
            return
        tokens.append(token)
        token_by_value[token["value"]] = token

    def _split_sentences(self, text: str):
        sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s*", text) if item.strip()]
        return sentences or [text.strip()]

    def _canonical_entity_name(self, value):
        if value is None:
            return ""
        value = self._normalize_label(value)
        if not value:
            return value
        doc = self.cleaner.nlp(value)
        nouns = [token.lemma_.lower() for token in doc if token.pos_ in ["NOUN", "PROPN", "PRON"]]
        if nouns:
            value = nouns[-1]
        elif value.endswith("ies") and len(value) > 3:
            value = f"{value[:-3]}y"
        elif value.endswith("s") and len(value) > 3:
            value = value[:-1]
        return value

    def _merge_entities_into_shared(self, shared, entities):
        registry = shared["entity_registry"]
        merged = {item["name"]: item for item in shared["entities"]}

        for item in entities:
            name = self._canonical_entity_name(item.get("name", ""))
            if not name or self._is_reference_pronoun(name):
                continue
            confidence = round(float(item.get("confidence", 0.0)), 3)
            evidence = item.get("evidence", [])
            if name in merged:
                merged[name]["confidence"] = max(merged[name].get("confidence", 0.0), confidence)
                merged[name]["evidence"] = sorted(set(merged[name].get("evidence", []) + evidence))
            else:
                merged[name] = {
                    "name": name,
                    "confidence": confidence,
                    "evidence": sorted(set(evidence)),
                }
            registry[name] = merged[name]

        shared["entities"] = list(merged.values())

    def _merge_context_attributes(self, existing, incoming):
        merged = {
            (self._canonical_entity_name(item.get("entity", "")), self._normalize_label(item.get("name", ""))): item
            for item in existing
            if item.get("entity") and item.get("name")
        }

        for item in incoming:
            entity = self._canonical_entity_name(item.get("entity", ""))
            name = self._normalize_label(item.get("name", ""))
            if not entity or not name:
                continue

            key = (entity, name)
            normalized = {
                "entity": entity,
                "name": name,
                "confidence": round(float(item.get("confidence", 0.0)), 3),
                "evidence": sorted(set(item.get("evidence", []))),
            }
            if key in merged:
                merged[key]["confidence"] = max(merged[key].get("confidence", 0.0), normalized["confidence"])
                merged[key]["evidence"] = sorted(set(merged[key].get("evidence", []) + normalized["evidence"]))
            else:
                merged[key] = normalized

        return list(merged.values())

    def _merge_context_relationships(self, existing, incoming):
        merged = {
            (
                self._canonical_entity_name(item.get("source", "")),
                self._canonical_entity_name(item.get("target", "")),
                self._normalize_label(item.get("name", "")),
            ): item
            for item in existing
            if item.get("source") and item.get("target") and item.get("name")
        }

        for item in incoming:
            source = self._canonical_entity_name(item.get("source", ""))
            target = self._canonical_entity_name(item.get("target", ""))
            name = self._normalize_label(item.get("name", ""))
            if not source or not target or not name:
                continue

            key = (source, target, name)
            normalized = {
                "source": source,
                "target": target,
                "name": name,
                "strength": item.get("strength", self._infer_strength(name)),
                "cardinality": item.get("cardinality", "unknown"),
                "confidence": round(float(item.get("confidence", 0.0)), 3),
                "evidence": sorted(set(item.get("evidence", []))),
                "text_span": item.get("text_span"),
            }
            if key in merged:
                rel = merged[key]
                rel["confidence"] = max(rel.get("confidence", 0.0), normalized["confidence"])
                rel["cardinality"] = self._combine_cardinality(rel.get("cardinality"), normalized["cardinality"])
                rel["strength"] = rel.get("strength") or normalized["strength"]
                rel["evidence"] = sorted(set(rel.get("evidence", []) + normalized["evidence"]))
                rel["text_span"] = rel.get("text_span") or normalized.get("text_span")
            else:
                merged[key] = normalized

        return list(merged.values())

    def _resolve_relationship_references(self, shared, relationships):
        for rel in relationships:
            rel["source"] = self._resolve_entity_reference(shared, rel.get("source") or rel.get("entity_1"))
            rel["target"] = self._resolve_entity_reference(shared, rel.get("target") or rel.get("entity_2"))

    def _resolve_entity_reference(self, shared, value):
        value = self._canonical_entity_name(value)
        if value in {"it", "its", "itself"}:
            return shared.get("recent_singular_entity") or value
        if value in {"they", "them", "their", "theirs"}:
            return shared.get("recent_plural_entity") or shared.get("recent_singular_entity") or value
        if value in shared.get("entity_registry", {}):
            return value
        return value

    def _is_reference_pronoun(self, value):
        return value in {"it", "its", "itself", "they", "them", "their", "theirs"}

    def _update_recent_entities(self, shared, sentence_context):
        for phrase in sentence_context.get("extracted", {}).get("noun_phrases", []):
            cleaned = self.cleaner.clean_noun_phrase(phrase)
            entity = self._canonical_entity_name(cleaned.get("entity"))
            if not entity or entity not in shared["entity_registry"]:
                continue
            if self._phrase_is_plural(phrase):
                shared["recent_plural_entity"] = entity
            else:
                shared["recent_singular_entity"] = entity

    def _phrase_is_plural(self, phrase):
        doc = self.cleaner.nlp(phrase)
        return any(token.tag_ in {"NNS", "NNPS"} for token in doc)

    def _extract_described_by_attributes(self, text, sentence_index=None):
        match = re.search(r"^\s*(.+?)\s+(?:is|are)\s+described\s+by\s+(.+?)\s*\.?\s*$", text, re.IGNORECASE)
        if not match:
            return []

        entity_text = match.group(1)
        attributes_text = match.group(2)
        entity = self.cleaner.clean_noun_phrase(entity_text).get("entity")
        entity = self._canonical_entity_name(entity)
        if not entity:
            return []

        evidence = ["rule", "attribute_pattern"]
        if sentence_index is not None:
            evidence.append(f"sentence_{sentence_index + 1}")

        attributes = []
        for raw_name in re.split(r",|\band\b", attributes_text, flags=re.IGNORECASE):
            name = self._normalize_label(raw_name.strip().strip("."))
            if not name:
                continue
            attributes.append({
                "entity": entity,
                "name": name,
                "confidence": 0.85,
                "evidence": evidence,
            })
        return attributes

    def _combine_cardinality(self, current, incoming):
        current = current or "unknown"
        incoming = incoming or "unknown"
        if current == "unknown":
            return incoming
        if incoming == "unknown":
            return current
        if current == incoming:
            return current
        if {current, incoming} <= {"1:N", "N:1"}:
            return "M:N"
        if "M:N" in {current, incoming}:
            return "M:N"
        return current

    def _aggregate_pair_cardinalities(self, relationships):
        by_pair = {}
        for rel in relationships:
            pair = frozenset([rel.get("source"), rel.get("target")])
            if len(pair) != 2:
                continue
            by_pair.setdefault(pair, []).append(rel)

        for rels in by_pair.values():
            directions = {
                (rel.get("source"), rel.get("target"))
                for rel in rels
                if rel.get("cardinality") == "1:N"
            }
            has_reciprocal_many = any((target, source) in directions for source, target in directions)
            if not has_reciprocal_many:
                continue
            for rel in rels:
                rel["cardinality"] = "M:N"
                rel["evidence"] = sorted(set(rel.get("evidence", []) + ["cardinality_aggregation"]))

        return relationships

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
            if name in {"have", "has", "describe", "be"} and rel["entity_2"] in attribute_names:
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
