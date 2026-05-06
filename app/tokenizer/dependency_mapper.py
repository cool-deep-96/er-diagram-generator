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
            obj = self._find_object(token)

            if subject and obj:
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

    def _find_object(self, token):
        for child in token.children:
            if child.dep_ in ["dobj", "attr", "oprd"]:
                return child.lemma_.lower()

            if child.dep_ == "prep":
                for subchild in child.children:
                    if subchild.dep_ == "pobj":
                        return subchild.lemma_.lower()

        return None
