from functools import lru_cache

import spacy


ENTITY_TYPE_MAP = {
    "PERSON": "Person",
    "ORG": "Organization",
    "GPE": "Location",
    "LOC": "Location",
    "FAC": "Location",
    "DATE": "Date",
    "TIME": "Time",
    "MONEY": "Money",
    "CARDINAL": "Number"
}


@lru_cache(maxsize=1)
def get_nlp_model():
    return spacy.load("en_core_web_sm")


def extract_entities(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text must not be empty")

    nlp = get_nlp_model()
    return _extract_entities(nlp(text))


def _extract_entities(doc):
    entities = []

    for entity in doc.ents:
        if entity.label_ not in ENTITY_TYPE_MAP:
            continue

        entities.append({
            "text": entity.text,
            "entity_type": ENTITY_TYPE_MAP[entity.label_],
            "original_label": entity.label_,
            "start_char": entity.start_char,
            "end_char": entity.end_char
        })

    return entities


RELATIONSHIP_RULES = {
    "met": "MET",
    "called": "CALLED",
    "works for": "WORKS_FOR",
    "worked for": "WORKS_FOR",
    "owns": "OWNS",
    "owned": "OWNS",
    "traveled to": "TRAVELED_TO",
    "travelled to": "TRAVELED_TO"
}


def extract_relationships(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text must not be empty")

    nlp = get_nlp_model()
    return _extract_relationships(nlp(text))


def _extract_relationships(doc):
    relationships = []

    supported_labels = {"PERSON", "ORG", "GPE", "LOC", "FAC"}

    for sentence in doc.sents:
        entities = [
            entity for entity in sentence.ents
            if entity.label_ in supported_labels
        ]

        for source, target in zip(entities, entities[1:]):
            between = doc[source.end:target.start].text
            between = between.strip().lower()

            relationship_type = RELATIONSHIP_RULES.get(between)

            if relationship_type is None:
                continue

            relationships.append({
                "source": source.text,
                "source_type": ENTITY_TYPE_MAP[source.label_],
                "target": target.text,
                "target_type": ENTITY_TYPE_MAP[target.label_],
                "relationship_type": relationship_type,
                "evidence": sentence.text.strip(),
                "extraction_method": "rule_based",
                "verified": False
            })

    return relationships


def analyze_text(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text must not be empty")

    if len(text) > 20000:
        raise ValueError("Text must not exceed 20000 characters")

    doc = get_nlp_model()(text)
    entities = _extract_entities(doc)
    relationships = _extract_relationships(doc)

    entity_counts = {}

    for entity in entities:
        entity_type = entity["entity_type"]
        entity_counts[entity_type] = (
            entity_counts.get(entity_type, 0) + 1
        )

    relationship_counts = {}

    for relationship in relationships:
        relationship_type = relationship["relationship_type"]
        relationship_counts[relationship_type] = (
            relationship_counts.get(relationship_type, 0) + 1
        )

    return {
        "model": "en_core_web_sm",
        "text_length": len(text),
        "total_entities": len(entities),
        "total_relationships": len(relationships),
        "entity_counts": entity_counts,
        "relationship_counts": relationship_counts,
        "entities": entities,
        "relationships": relationships,
        "disclaimer": (
            "Automatically extracted information is unverified "
            "and requires human review."
        )
    }
