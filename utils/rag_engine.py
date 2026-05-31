"""
utils/rag_engine.py
Moteur RAG : chunking, embeddings (Sentence Transformers), recherche cosinus.
"""

import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List
import re


CHUNK_SIZE    = 600   # tokens approx (mots)
CHUNK_OVERLAP = 150


class RAGEngine:
    """
    Moteur de Retrieval-Augmented Generation.
    - Découpe le document en chunks avec overlap
    - Génère des embeddings via Sentence Transformers
    - Recherche les chunks les plus pertinents par similarité cosinus
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model      = SentenceTransformer(model_name)
        self.chunks     : List[str]       = []
        self.embeddings : np.ndarray | None = None

    # ──────────────────────────────────────────────────────────────────────────
    def process_document(self, text: str) -> None:
        """Pipeline complet : chunking → embeddings."""
        self.chunks     = self._split_into_chunks(text)
        self.embeddings = self._compute_embeddings(self.chunks)

    # ──────────────────────────────────────────────────────────────────────────
    def retrieve(self, query: str, top_k: int = 6) -> str:
        """
        Retourne les top_k passages les plus pertinents pour la requête,
        concaténés en une seule chaîne de contexte.
        """
        if not self.chunks or self.embeddings is None:
            return ""

        query_emb = self.model.encode([query], normalize_embeddings=True)
        scores    = np.dot(self.embeddings, query_emb.T).flatten()
        top_idx   = scores.argsort()[::-1][:top_k]

        selected = [self.chunks[i] for i in sorted(top_idx)]
        return "\n\n---\n\n".join(selected)

    # ──────────────────────────────────────────────────────────────────────────
    #  Méthodes privées
    # ──────────────────────────────────────────────────────────────────────────
    def _split_into_chunks(self, text: str) -> List[str]:
        """Découpe le texte en chunks de taille fixe avec overlap."""
        # Découpage par phrases/paragraphes
        sentences = re.split(r"(?<=[.!?])\s+|\n\n", text)
        sentences = [s.strip() for s in sentences if s.strip()]

        chunks    = []
        current   = []
        cur_words = 0

        for sentence in sentences:
            words = len(sentence.split())
            if cur_words + words > CHUNK_SIZE and current:
                chunks.append(" ".join(current))
                # Overlap : garder les derniers mots
                overlap_sentences = []
                overlap_count     = 0
                for s in reversed(current):
                    w = len(s.split())
                    if overlap_count + w <= CHUNK_OVERLAP:
                        overlap_sentences.insert(0, s)
                        overlap_count += w
                    else:
                        break
                current   = overlap_sentences
                cur_words = overlap_count

            current.append(sentence)
            cur_words += words

        if current:
            chunks.append(" ".join(current))

        return [c for c in chunks if len(c.split()) >= 20]

    def _compute_embeddings(self, chunks: List[str]) -> np.ndarray:
        """Calcule et normalise les embeddings des chunks."""
        embeddings = self.model.encode(
            chunks,
            batch_size=32,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return embeddings
