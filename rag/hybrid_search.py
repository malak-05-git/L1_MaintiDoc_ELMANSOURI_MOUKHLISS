"""
Module de Recherche Hybride (Hybrid Search) pour MAINTiDOC.
Combine la recherche sémantique vectorielle dense (Qdrant + FastEmbed)
et la recherche lexicale exacte (BM25 Okapi) avec fusion de rangs réciproques (RRF - Reciprocal Rank Fusion).

Permet d'atteindre une précision industrielle maximale sur les codes d'alarmes (PAL-01),
les références d'équipements (TWKL-200, Summit 2196), les grades d'huiles (ISO VG 68)
et les consignes de sécurité, tout en conservant la compréhension sémantique des requêtes naturelles.
"""

import os
import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from rank_bm25 import BM25Okapi

from rag.vector_store import QdrantVectorStore
from rag.embeddings import get_text_embedder
from security.access_control import resolve_user_role, get_authorized_families

logger = logging.getLogger(__name__)

# Paramètre standard RRF (Cormack et al., SIGIR)
RRF_K = 60
WEIGHT_DENSE = 0.60
WEIGHT_LEXICAL = 0.40


def tokenize_technical_text(text: str) -> List[str]:
    """
    Tokeniseur adapté au vocabulaire de maintenance industrielle.
    Préserve les codes d'équipements, tirets, unités et références techniques
    (ex: TWKL-200, PAL-01, ISO-VG-68, 50-N.m, 10-bar).
    """
    if not text:
        return []
    # Remplacer la ponctuation non technique par des espaces, conserver tirets et underscores
    cleaned = re.sub(r'[^\w\-\.]', ' ', text.lower())
    tokens = [t.strip('.-') for t in cleaned.split() if len(t.strip('.-')) > 1]
    return tokens


class HybridRetriever:
    """Moteur de recherche hybride combinant BM25 et Qdrant avec fusion RRF."""

    def __init__(self, vector_store: Optional[QdrantVectorStore] = None):
        self.vector_store = vector_store or QdrantVectorStore()
        self.embedder = get_text_embedder()
        self.corpus_chunks: List[Dict[str, Any]] = []
        self.bm25: Optional[BM25Okapi] = None
        self.tokenized_corpus: List[List[str]] = []
        self._build_bm25_index()

    def _build_bm25_index(self):
        """Récupère tous les points indexés dans Qdrant et construit l'index BM25."""
        try:
            points, _ = self.vector_store.client.scroll(
                collection_name=self.vector_store.collection_name,
                limit=1500,
                with_payload=True,
                with_vectors=False
            )
            self.corpus_chunks = [p.payload for p in points if p.payload]
            logger.info(f"[HybridRetriever] {len(self.corpus_chunks)} chunks chargés pour l'index BM25.")
        except Exception as e:
            logger.warning(f"[HybridRetriever] Erreur lors du chargement des chunks Qdrant : {e}")
            self.corpus_chunks = []

        if self.corpus_chunks:
            self.tokenized_corpus = [
                tokenize_technical_text(c.get("contenu") or c.get("content") or "")
                for c in self.corpus_chunks
            ]
            self.bm25 = BM25Okapi(self.tokenized_corpus)
        else:
            self.bm25 = None

    def reload_index(self):
        """Recharge l'index BM25 après ajout de nouveaux documents."""
        self._build_bm25_index()

    def search_dense(
        self,
        query: str,
        user_role: str = "responsables",
        doc_id: Optional[str] = None,
        equipment_family: Optional[str] = None,
        equipment_id: Optional[str] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """Recherche vectorielle dense dans Qdrant avec calcul d'embedding et contrôle ACL."""
        role = resolve_user_role(user_role)
        allowed_fams = get_authorized_families(role)

        # Contrôle strict : si stagiaire ou rôle inconnu -> aucun résultat
        if role in ["stagiaires", "inconnu"]:
            return []

        # Si l'utilisateur cible explicitement un document interdit
        if doc_id:
            doc_lower = doc_id.lower()
            if "pompe" in doc_lower or "summit" in doc_lower:
                target_fam = "pompes_centrifuges"
            elif "comp" in doc_lower or "twinbusch" in doc_lower:
                target_fam = "compresseurs_air"
            else:
                target_fam = None

            if target_fam and role != "responsables" and target_fam not in allowed_fams:
                return []

        vecs = self.embedder.embed_texts([query])
        if not vecs:
            return []
        vec = vecs[0]
        results = self.vector_store.search(
            query_vector=vec,
            user_role=role,
            equipment_id=equipment_id,
            famille_equipement=equipment_family,
            top_k=top_k * 2 if doc_id else top_k
        )
        if doc_id:
            results = [r for r in results if (r.get("document_id") or "").lower() == doc_id.lower()]
            results = results[:top_k]
        return results

    def search_lexical(
        self,
        query: str,
        user_role: str = "responsables",
        doc_id: Optional[str] = None,
        equipment_family: Optional[str] = None,
        equipment_id: Optional[str] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """Recherche lexicale BM25 avec filtrage d'accès ACL et métadonnées."""
        if not self.bm25 or not self.corpus_chunks:
            return []

        role = resolve_user_role(user_role)
        allowed_fams = get_authorized_families(role)

        # Contrôle strict : stagiaire ou rôle inconnu -> aucun résultat
        if role in ["stagiaires", "inconnu"]:
            return []

        # Si l'utilisateur cible explicitement un document interdit
        if doc_id:
            doc_lower = doc_id.lower()
            if "pompe" in doc_lower or "summit" in doc_lower:
                target_fam = "pompes_centrifuges"
            elif "comp" in doc_lower or "twinbusch" in doc_lower:
                target_fam = "compresseurs_air"
            else:
                target_fam = None

            if target_fam and role != "responsables" and target_fam not in allowed_fams:
                return []

        query_tokens = tokenize_technical_text(query)
        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)
        max_score = max(scores) if len(scores) > 0 and max(scores) > 0 else 1.0

        scored_results = []
        for idx, score in enumerate(scores):
            if score <= 0:
                continue
            chunk = self.corpus_chunks[idx]

            # 1. Vérification ACL stricte par famille et groupe
            chunk_fam = (chunk.get("famille_equipement") or chunk.get("equipment_family") or "").strip().lower()
            if role != "responsables":
                if not allowed_fams or chunk_fam not in allowed_fams:
                    continue

            # 2. Filtrage document_id
            chunk_doc_id = chunk.get("document_id") or chunk.get("doc_id") or ""
            if doc_id and chunk_doc_id.lower() != doc_id.lower():
                continue

            # 3. Filtrage famille équipement
            if equipment_family and chunk_fam != equipment_family:
                continue

            # 4. Filtrage équipement spécifique
            chunk_eq = chunk.get("equipment_id") or ""
            if equipment_id and chunk_eq != equipment_id:
                continue

            normalized_score = float(score / max_score)
            scored_results.append({
                "chunk": chunk,
                "score_bm25_raw": float(score),
                "score_bm25_norm": normalized_score
            })

        scored_results.sort(key=lambda x: x["score_bm25_raw"], reverse=True)
        return scored_results[:top_k]

    def hybrid_search(
        self,
        query: str,
        user_role: str = "responsables",
        doc_id: Optional[str] = None,
        equipment_family: Optional[str] = None,
        equipment_id: Optional[str] = None,
        top_k: int = 5,
        dense_weight: float = WEIGHT_DENSE,
        lexical_weight: float = WEIGHT_LEXICAL,
        rrf_k: int = RRF_K
    ) -> List[Dict[str, Any]]:
        """
        Fusionne les résultats denses et lexicaux via Reciprocal Rank Fusion (RRF).
        RRF_Score(d) = sum( weight / (k + rank(d)) )
        """
        # Récupérer plus de candidats pour chaque modalité
        fetch_k = max(top_k * 3, 15)

        dense_matches = self.search_dense(
            query=query,
            user_role=user_role,
            doc_id=doc_id,
            equipment_family=equipment_family,
            equipment_id=equipment_id,
            top_k=fetch_k
        )

        lexical_matches = self.search_lexical(
            query=query,
            user_role=user_role,
            doc_id=doc_id,
            equipment_family=equipment_family,
            equipment_id=equipment_id,
            top_k=fetch_k
        )

        # Calcul des rangs RRF
        doc_scores: Dict[str, Dict[str, Any]] = {}

        # 1. Traitement des rangs denses
        for rank, match in enumerate(dense_matches, start=1):
            chunk_id = match.get("chunk_id")
            if not chunk_id:
                continue
            d_score = match.get("score_pertinence") or match.get("score_similarite") or 0.0
            if chunk_id not in doc_scores:
                doc_scores[chunk_id] = {
                    "chunk": match,
                    "dense_rank": rank,
                    "dense_score": float(d_score),
                    "lexical_rank": None,
                    "lexical_score": 0.0,
                    "rrf_score": 0.0
                }
            else:
                doc_scores[chunk_id]["dense_rank"] = rank
                doc_scores[chunk_id]["dense_score"] = float(d_score)

            doc_scores[chunk_id]["rrf_score"] += dense_weight / (rrf_k + rank)

        # 2. Traitement des rangs lexicaux
        for rank, item in enumerate(lexical_matches, start=1):
            chunk = item["chunk"]
            chunk_id = chunk.get("chunk_id")
            if not chunk_id:
                continue

            if chunk_id not in doc_scores:
                doc_scores[chunk_id] = {
                    "chunk": {
                        "chunk_id": chunk_id,
                        "document_id": chunk.get("document_id") or chunk.get("doc_id"),
                        "document_title": chunk.get("document_title") or chunk.get("titre"),
                        "page": chunk.get("page") or chunk.get("page_number", 1),
                        "equipment_id": chunk.get("equipment_id"),
                        "equipment_family": chunk.get("famille_equipement") or chunk.get("equipment_family"),
                        "contenu": chunk.get("contenu") or chunk.get("content", ""),
                        "score_pertinence": item["score_bm25_norm"]
                    },
                    "dense_rank": None,
                    "dense_score": 0.0,
                    "lexical_rank": rank,
                    "lexical_score": item["score_bm25_norm"],
                    "rrf_score": 0.0
                }
            else:
                doc_scores[chunk_id]["lexical_rank"] = rank
                doc_scores[chunk_id]["lexical_score"] = item["score_bm25_norm"]

            doc_scores[chunk_id]["rrf_score"] += lexical_weight / (rrf_k + rank)

        # Normalisation et classement final
        results = list(doc_scores.values())
        if not results:
            return []

        # Trouver le score RRF max pour normaliser entre 0 et 1
        max_rrf = max(r["rrf_score"] for r in results) or 1.0

        for r in results:
            r["normalized_hybrid_score"] = round(r["rrf_score"] / max_rrf, 4)
            # Mettre à jour le chunk de sortie
            r["chunk"]["score_hybride"] = r["normalized_hybrid_score"]
            r["chunk"]["score_dense"] = round(r["dense_score"], 4)
            r["chunk"]["score_lexical"] = round(r["lexical_score"], 4)
            r["chunk"]["dense_rank"] = r["dense_rank"]
            r["chunk"]["lexical_rank"] = r["lexical_rank"]

        results.sort(key=lambda x: x["normalized_hybrid_score"], reverse=True)
        return [r["chunk"] for r in results[:top_k]]


# Singleton pour le retriever hybride
_GLOBAL_HYBRID_RETRIEVER: Optional[HybridRetriever] = None

def get_hybrid_retriever() -> HybridRetriever:
    global _GLOBAL_HYBRID_RETRIEVER
    if _GLOBAL_HYBRID_RETRIEVER is None:
        _GLOBAL_HYBRID_RETRIEVER = HybridRetriever()
    return _GLOBAL_HYBRID_RETRIEVER
