import spacy

class PhraseExtractor:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_md")

    def extract(self, text: str):
        doc = self.nlp(text)

        noun_phrases = []
        verbs = []

        # Extract noun phrases
        for chunk in doc.noun_chunks:
            noun_phrases.append(chunk.text)

        # Extract verbs
        for token in doc:
            if token.pos_ in ["VERB", "AUX"]:
                verbs.append(token.text)

        return {
            "noun_phrases": noun_phrases,
            "verbs": verbs
        }