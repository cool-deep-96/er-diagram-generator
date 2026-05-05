import spacy


class DependencyMapper:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_md")

    def map_relationships(self, text: str):
        doc = self.nlp(text)

        relations = []

        for token in doc:
            if token.pos_ in ["VERB", "AUX"]:

                subject = None
                obj = None

                # 🔹 SUBJECT (direct)
                for child in token.children:
                    if child.dep_ in ["nsubj", "nsubjpass"]:
                        subject = child.lemma_.lower()

                # 🔥 FIX: inherit subject from parent (for conj verbs)
                if not subject and token.dep_ == "conj":
                    parent = token.head
                    for child in parent.children:
                        if child.dep_ in ["nsubj", "nsubjpass"]:
                            subject = child.lemma_.lower()

                # 🔹 OBJECT
                for child in token.children:

                    # direct object
                    if child.dep_ == "dobj":
                        obj = child.lemma_.lower()

                    # prepositional object
                    if child.dep_ == "prep":
                        for subchild in child.children:
                            if subchild.dep_ == "pobj":
                                obj = subchild.lemma_.lower()

                if subject and obj:
                    relations.append({
                        "entity_1": subject,
                        "relationship": token.lemma_.lower(),
                        "entity_2": obj
                    })

        return relations