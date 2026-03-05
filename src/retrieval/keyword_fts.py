from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_]+")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


@dataclass(frozen=True)
class KeywordMatch:
    chunk_id: str
    score: float


class InMemoryKeywordIndex:
    def __init__(self) -> None:
        self._doc_term_counts: dict[str, Counter[str]] = {}
        self._doc_lengths: dict[str, int] = {}
        self._df: Counter[str] = Counter()

    def upsert(self, chunk_id: str, text: str) -> None:
        terms = tokenize(text)
        counter = Counter(terms)
        if chunk_id in self._doc_term_counts:
            old_counter = self._doc_term_counts[chunk_id]
            for term in old_counter:
                self._df[term] -= 1
                if self._df[term] <= 0:
                    del self._df[term]
        self._doc_term_counts[chunk_id] = counter
        self._doc_lengths[chunk_id] = max(len(terms), 1)
        for term in counter:
            self._df[term] += 1

    def search(self, query: str, top_k: int = 5) -> list[KeywordMatch]:
        query_terms = tokenize(query)
        if not query_terms:
            return []
        avg_doc_len = sum(self._doc_lengths.values()) / max(len(self._doc_lengths), 1)
        n_docs = len(self._doc_term_counts)
        k1 = 1.5
        b = 0.75
        scores = defaultdict(float)
        for term in query_terms:
            df = self._df.get(term, 0)
            if df == 0:
                continue
            idf = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
            for chunk_id, term_counts in self._doc_term_counts.items():
                tf = term_counts.get(term, 0)
                if tf == 0:
                    continue
                doc_len = self._doc_lengths[chunk_id]
                denom = tf + k1 * (1 - b + b * (doc_len / avg_doc_len))
                scores[chunk_id] += idf * ((tf * (k1 + 1)) / denom)
        ranked = [
            KeywordMatch(chunk_id=chunk_id, score=score) for chunk_id, score in scores.items()
        ]
        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:top_k]
