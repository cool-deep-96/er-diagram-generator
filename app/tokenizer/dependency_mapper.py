import spacy


class DependencyMapper:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_md")

    def map_relationships(self, text: str):
        doc = self.nlp(text)
        relations = []

        for token in doc:
            if token.pos_ not in ["VERB", "AUX"]:
                continue

            subject = self._find_subject(token)
            objects = self._find_objects(token)

            for obj in objects:
                if not subject or not obj:
                    continue
                relations.append({
                    "entity_1": subject,
                    "relationship": token.lemma_.lower(),
                    "entity_2": obj,
                    "confidence": 0.9,
                    "evidence": ["dependency"],
                    "text_span": token.sent.text,
                })

        return relations

    def _find_subject(self, token):
        for child in token.children:
            if child.dep_ in ["nsubj", "nsubjpass"]:
                return child.lemma_.lower()

        if token.dep_ == "conj":
            parent = token.head
            for child in parent.children:
                if child.dep_ in ["nsubj", "nsubjpass"]:
                    return child.lemma_.lower()

        return None

    def _find_objects(self, token):
        objects = []
        for child in token.children:
            if child.dep_ in ["dobj", "attr", "oprd"]:
                objects.extend(self._token_with_conjuncts(child))

            if child.dep_ == "prep":
                for subchild in child.children:
                    if subchild.dep_ == "pobj":
                        objects.extend(self._token_with_conjuncts(subchild))

        return list(dict.fromkeys(objects))

    def _token_with_conjuncts(self, token):
        values = [token.lemma_.lower()]
        for child in token.children:
            if child.dep_ == "conj":
                values.extend(self._token_with_conjuncts(child))
        return values
