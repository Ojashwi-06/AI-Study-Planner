import spacy

nlp = spacy.load("en_core_web_sm")

KEYWORDS = ["unit", "chapter", "module", "topic", "introduction"]

def extract_topics(text):
    lines = text.split("\n")
    topics = []

    for line in lines:
        line = line.strip()
        if len(line) > 3 and any(k in line.lower() for k in KEYWORDS):
            topics.append(line)

    if not topics:
        doc = nlp(text)
        topics = list(set(chunk.text for chunk in doc.noun_chunks if len(chunk.text) > 3))

    return topics[:25]
