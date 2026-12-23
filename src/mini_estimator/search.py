"""Keyword search: which texts share the most words with a query?

This is the retrieval step: it only proposes candidates. Choosing one is the LLM's job.
It compares words, not meaning, so synonyms must be written down (the aliases in data/catalog.csv).
"""

import re
from collections.abc import Mapping

# Words that say nothing about which item is wanted. "install" and "replace" are here because
# almost every item is an installation or a replacement. "remove" is not: it means demolition.
STOP_WORDS = frozenset(
    "a an and for in my of on the to with existing install installed installation new old "
    "replace replacement".split()
)


def search(query: str, documents: Mapping[str, str], limit: int) -> list[str]:
    """Return the keys of the documents that share words with the query, best match first.

    The score is the number of different query words found in the document.
    Ties are sorted by key, so the same query always gives the same answer.
    """
    query_words = words(query)
    scores = {key: len(query_words & words(text)) for key, text in documents.items()}
    matches = [key for key, score in scores.items() if score > 0]
    return sorted(matches, key=lambda key: (-scores[key], key))[:limit]


def words(text: str) -> set[str]:
    """Split a text into comparable words: lowercase, no stop words, simple endings removed."""
    found = re.findall(r"[a-z0-9]+", text.lower())
    return {_stem(word) for word in found if word not in STOP_WORDS}


def _stem(word: str) -> str:
    """Make "tiles", "tile" and "tiling" equal. Crude on purpose: both sides get the same cut."""
    for ending in ("ing", "es", "s", "e"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word.removesuffix(ending)
    return word
