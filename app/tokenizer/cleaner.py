import spacy

class PhraseCleaner:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_md")

        # words to remove
        self.stopwords = {"a", "an", "the"}

        # cardinality keywords
        self.cardinality_words = {
            "many": "many",
            "multiple": "many",
            "several": "many",
            "few": "few",
            "single": "one",
            "one": "one"
        }

    def clean_noun_phrase(self, phrase: str):
        doc = self.nlp(phrase)

        entity = None
        modifiers = []

        for token in doc:
            text = token.text.lower()

            # skip articles
            if text in self.stopwords:
                continue

            # check cardinality
            if text in self.cardinality_words:
                modifiers.append({
                    "type": "cardinality",
                    "value": self.cardinality_words[text]
                })
                continue

            # main noun (entity)
            if token.pos_ in ["NOUN", "PROPN"]:
                entity = token.lemma_.lower()

        return {
            "entity": entity,
            "modifiers": modifiers
        }

    def clean_verb(self, verb: str):
        doc = self.nlp(verb)
        return doc[0].lemma_.lower()