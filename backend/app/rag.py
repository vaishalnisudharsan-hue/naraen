from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from .kb_corpus import KB_DOCUMENTS

STOPWORDS = {
    "the", "is", "are", "was", "were", "a", "an", "of", "in", "on", "to", "for",
    "and", "or", "by", "with", "about", "what", "how", "why", "when", "where",
    "which", "who", "does", "do", "can", "from", "as", "at", "be", "this", "that",
    "it", "its", "into", "more", "than", "me", "give", "show", "tell", "explain",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)?", text.lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


class BM25Retriever:
    """Lightweight pure-Python BM25 retriever over CGWB/INGRES technical documents."""

    def __init__(self, docs: list[dict[str, Any]], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.doc_tokens: list[list[str]] = []
        self.doc_freqs: list[Counter[str]] = []
        df: Counter[str] = Counter()

        for doc in docs:
            combined = f"{doc['title']} {doc['title']} {' '.join(doc.get('tags', []))} {doc['content']}"
            toks = tokenize(combined)
            self.doc_tokens.append(toks)
            tf = Counter(toks)
            self.doc_freqs.append(tf)
            for term in tf:
                df[term] += 1

        self.n_docs = len(docs)
        self.avg_dl = sum(len(t) for t in self.doc_tokens) / max(1, self.n_docs)
        self.idf: dict[str, float] = {
            term: math.log(1.0 + (self.n_docs - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def search(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        q_tokens = tokenize(query)
        if not q_tokens:
            return []

        scores: list[tuple[float, int]] = []
        for idx, tf in enumerate(self.doc_freqs):
            dl = len(self.doc_tokens[idx])
            score = 0.0
            for term in q_tokens:
                if term not in tf:
                    continue
                freq = tf[term]
                idf = self.idf.get(term, 0.0)
                denom = freq + self.k1 * (1.0 - self.b + self.b * (dl / max(1.0, self.avg_dl)))
                score += idf * ((freq * (self.k1 + 1.0)) / max(1e-6, denom))
            if score > 0.0:
                scores.append((score, idx))

        scores.sort(key=lambda x: x[0], reverse=True)
        results: list[dict[str, Any]] = []
        for score, idx in scores[:top_k]:
            doc = self.docs[idx]
            results.append(
                {
                    "id": doc["id"],
                    "title": doc["title"],
                    "category": doc["category"],
                    "year": doc["year"],
                    "source_type": doc["source_type"],
                    "content": doc["content"],
                    "score": round(score, 3),
                }
            )
        return results


retriever = BM25Retriever(KB_DOCUMENTS)
