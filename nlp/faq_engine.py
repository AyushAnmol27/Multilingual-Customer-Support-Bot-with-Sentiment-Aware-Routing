"""
nlp/faq_engine.py
─────────────────
Semantic FAQ search engine using sentence-transformers + FAISS.
Falls back to TF-IDF keyword matching if embeddings unavailable.
"""

import numpy as np
from loguru import logger
from typing import Optional

try:
    from sentence_transformers import SentenceTransformer
    import faiss
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False
    logger.warning("sentence-transformers / faiss not available — using keyword matching")

import re
from data.faq_data import FAQ_DATA


class FAQEngine:
    """Semantic FAQ search with FAISS vector index."""

    MODEL_NAME = "all-MiniLM-L6-v2"    # fast, 80MB, great quality

    def __init__(self) -> None:
        self.faqs = FAQ_DATA
        self.questions = [faq["question"] for faq in self.faqs]
        self.answers = [faq["answer"] for faq in self.faqs]
        self.categories = [faq["category"] for faq in self.faqs]

        self._model: Optional[SentenceTransformer] = None
        self._index = None
        self._embeddings: Optional[np.ndarray] = None

        # Always build keyword index (lightweight fallback)
        self._keyword_index = self._build_keyword_index()

    def build_index(self) -> None:
        """Build FAISS vector index from FAQ questions. Call once at startup."""
        if not SEMANTIC_AVAILABLE:
            logger.info("Semantic search unavailable — using keyword fallback")
            return

        try:
            logger.info(f"Loading embedding model: {self.MODEL_NAME}")
            self._model = SentenceTransformer(self.MODEL_NAME)

            logger.info("Encoding FAQ questions...")
            self._embeddings = self._model.encode(
                self.questions,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            ).astype("float32")

            dim = self._embeddings.shape[1]
            self._index = faiss.IndexFlatIP(dim)   # Inner product (cosine on normalized vecs)
            self._index.add(self._embeddings)

            logger.info(f"✅ FAQ FAISS index built: {len(self.questions)} questions, dim={dim}")
        except Exception as e:
            logger.error(f"Failed to build FAISS index: {e} — falling back to keywords")
            self._model = None
            self._index = None

    def search(self, query: str, top_k: int = 1, threshold: float = 0.35) -> Optional[dict]:
        """
        Search for the best matching FAQ.
        Returns None if no confident match found.
        """
        if self._model and self._index:
            return self._semantic_search(query, top_k, threshold)
        return self._keyword_search(query)

    def _semantic_search(self, query: str, top_k: int, threshold: float) -> Optional[dict]:
        """Use FAISS for semantic similarity search."""
        try:
            query_vec = self._model.encode(
                [query],
                convert_to_numpy=True,
                normalize_embeddings=True,
            ).astype("float32")

            scores, indices = self._index.search(query_vec, top_k)
            best_score = float(scores[0][0])
            best_idx = int(indices[0][0])

            logger.debug(f"FAQ search: score={best_score:.3f}, idx={best_idx}")

            if best_score >= threshold:
                return {
                    "answer": self.answers[best_idx],
                    "question": self.questions[best_idx],
                    "category": self.categories[best_idx],
                    "score": best_score,
                    "method": "semantic",
                }
        except Exception as e:
            logger.error(f"Semantic search error: {e}")

        return self._keyword_search(query)

    def _build_keyword_index(self) -> list[set]:
        """Build keyword sets for TF-IDF-style matching."""
        index = []
        stop_words = {"i", "a", "an", "the", "is", "it", "my", "to", "do", "how",
                      "can", "for", "in", "of", "and", "or", "at", "on"}
        for q in self.questions:
            tokens = set(re.findall(r"\b\w+\b", q.lower())) - stop_words
            index.append(tokens)
        return index

    def _keyword_search(self, query: str) -> Optional[dict]:
        """Keyword overlap matching as fallback."""
        stop_words = {"i", "a", "an", "the", "is", "it", "my", "to", "do", "how",
                      "can", "for", "in", "of", "and", "or", "at", "on"}
        query_tokens = set(re.findall(r"\b\w+\b", query.lower())) - stop_words

        if not query_tokens:
            return None

        best_score = 0.0
        best_idx = -1

        for i, faq_tokens in enumerate(self._keyword_index):
            if not faq_tokens:
                continue
            intersection = query_tokens & faq_tokens
            score = len(intersection) / max(len(query_tokens | faq_tokens), 1)

            if score > best_score:
                best_score = score
                best_idx = i

        if best_score >= 0.2 and best_idx >= 0:
            return {
                "answer": self.answers[best_idx],
                "question": self.questions[best_idx],
                "category": self.categories[best_idx],
                "score": best_score,
                "method": "keyword",
            }

        return None

    def search_by_category(self, category: str) -> list[dict]:
        """Return all FAQs for a specific category."""
        return [
            {"question": faq["question"], "answer": faq["answer"]}
            for faq in self.faqs
            if faq["category"] == category
        ]
