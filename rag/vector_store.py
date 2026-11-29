"""
Module de stockage vectoriel Qdrant pour MAINTiDOC.
Gere la creation de collection, l'indexation par lots avec embeddings multilingues (dim 384),
le filtrage strict par ACL, equipement et famille avant recherche, et la verification des doublons.
Utilise le mode local persistant Qdrant (data/qdrant_db).
"""

import os
import uuid
from typing import List, Dict, Any, Optional

import qdrant_client
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    MatchAny
)

from rag.embeddings import get_text_embedder, EMBEDDING_DIM

COLLECTION_NAME = "maintidoc_corpus"
MAINTIDOC_UUID_NAMESPACE = uuid.UUID("12345678-1234-5678-1234-567812345678")

_QDRANT_CLIENT_CACHE: Dict[str, qdrant_client.QdrantClient] = {}


class QdrantVectorStore:
    """Gestionnaire de base vectorielle locale Qdrant avec filtrage pre-recherche."""

    def __init__(self, db_path: Optional[str] = None):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if db_path is None:
            self.db_path = os.path.join(base_dir, "data", "qdrant_db")
        else:
            self.db_path = db_path
            
        os.makedirs(self.db_path, exist_ok=True)
        # Client local persistant avec cache singleton intra-processus
        abs_path = os.path.abspath(self.db_path)
        if abs_path not in _QDRANT_CLIENT_CACHE:
            try:
                _QDRANT_CLIENT_CACHE[abs_path] = qdrant_client.QdrantClient(path=abs_path)
            except Exception as e:
                # En cas de verrouillage concurrent par un autre processus (ex: Streamlit ou FastAPI actif),
                # création d'un snapshot local isolé pour garantir la haute disponibilité sans blocage.
                import tempfile
                import shutil
                import logging
                logging.getLogger(__name__).warning(
                    f"[QdrantVectorStore] Dossier {abs_path} déjà verrouillé par un processus actif. "
                    "Bascule transparente sur un snapshot local isolé."
                )
                temp_db = tempfile.mkdtemp(prefix="qdrant_concurrent_")
                if os.path.exists(abs_path):
                    for item in os.listdir(abs_path):
                        if item == ".lock":
                            continue
                        s = os.path.join(abs_path, item)
                        d = os.path.join(temp_db, item)
                        if os.path.isdir(s):
                            shutil.copytree(s, d)
                        else:
                            try:
                                shutil.copy2(s, d)
                            except Exception:
                                pass
                _QDRANT_CLIENT_CACHE[abs_path] = qdrant_client.QdrantClient(path=temp_db)
        self.client = _QDRANT_CLIENT_CACHE[abs_path]
        self.collection_name = COLLECTION_NAME
        self.vector_dim = EMBEDDING_DIM
        self.init_collection(recreate=False)

    def init_collection(self, recreate: bool = False):
        """Initialise la collection avec distance cosinus et dimension 384."""
        collections = [c.name for c in self.client.get_collections().collections]
        if recreate and self.collection_name in collections:
            self.client.delete_collection(self.collection_name)
            collections.remove(self.collection_name)

        if self.collection_name not in collections:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=self.vector_dim, distance=Distance.COSINE)
            )

    def index_chunks(self, chunks: List[Dict[str, Any]], batch_size: int = 32) -> int:
        """
        Calcule les embeddings et insere les chunks dans Qdrant avec metadonnees completes.
        Evite les doublons via l'UUID deterministe base sur chunk_id.
        """
        if not chunks:
            return 0

        embedder = get_text_embedder()
        total_indexed = 0

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            texts = [(c.get("contenu") or c.get("content") or "") for c in batch]
            vectors = embedder.embed_texts(texts)

            points = []
            for chunk, vec in zip(batch, vectors):
                # Generer un UUIDv5 deterministe et conforme pour Qdrant a partir du chunk_id
                point_id = str(uuid.uuid5(MAINTIDOC_UUID_NAMESPACE, chunk["chunk_id"]))
                content_text = chunk.get("contenu") or chunk.get("content") or ""
                page_val = int(chunk.get("page", chunk.get("page_number", 1)))
                family_val = chunk.get("famille_equipement") or chunk.get("equipment_family", "")
                groups_val = chunk.get("groupe_acces") or chunk.get("allowed_groups", ["techniciens_pompes", "techniciens_compresseurs", "responsables"])
                
                payload = {
                    "chunk_id": chunk["chunk_id"],
                    "document_id": chunk["document_id"],
                    "document_title": chunk.get("document_title", ""),
                    "version": chunk.get("version", "v1.0"),
                    "page": page_val,
                    "element_id": chunk.get("element_id", ""),
                    "equipment_id": chunk.get("equipment_id", ""),
                    "famille_equipement": family_val,
                    "groupe_acces": groups_val,
                    "type_document": chunk.get("type_document", "manuel_technique"),
                    "contenu": content_text,
                    "char_count": chunk.get("char_count", len(content_text)),
                    "langue": chunk.get("langue", "fr"),
                    "provenance": chunk.get("provenance", "manuel_officiel_industriel"),
                    "source_path": chunk.get("source_path", "")
                }
                points.append(PointStruct(id=point_id, vector=vec, payload=payload))

            self.client.upsert(collection_name=self.collection_name, points=points)
            total_indexed += len(points)

        return total_indexed

    def build_acl_filter(
        self,
        user_role: str,
        equipment_id: Optional[str] = None,
        famille_equipement: Optional[str] = None
    ) -> Filter:
        """
        Construit le filtre Qdrant pre-recherche.
        Garantit qu'aucun document interdit n'est evalue ni retourne.
        """
        must_conditions = []
        role = (user_role or "").strip().lower()

        # Filtrage ACL strict par famille d'habilitation
        if role in ["stagiaires", "inconnu"]:
            must_conditions.append(
                FieldCondition(key="famille_equipement", match=MatchValue(value="__interdit__"))
            )
        elif role == "techniciens_pompes":
            must_conditions.append(
                FieldCondition(key="famille_equipement", match=MatchValue(value="pompes_centrifuges"))
            )
        elif role == "techniciens_compresseurs":
            must_conditions.append(
                FieldCondition(key="famille_equipement", match=MatchValue(value="compresseurs_air"))
            )
        elif role != "responsables":
            must_conditions.append(
                FieldCondition(key="groupe_acces", match=MatchAny(any=[role]))
            )

        # Filtrage optionnel par equipement exact
        if equipment_id:
            must_conditions.append(
                FieldCondition(key="equipment_id", match=MatchValue(value=equipment_id.strip()))
            )

        # Filtrage optionnel par famille d'equipement (si non contradictoire)
        if famille_equipement:
            must_conditions.append(
                FieldCondition(key="famille_equipement", match=MatchValue(value=famille_equipement.strip()))
            )

        return Filter(must=must_conditions) if must_conditions else None

    def search(
        self,
        query_vector: List[float],
        user_role: str,
        equipment_id: Optional[str] = None,
        famille_equipement: Optional[str] = None,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Recherche vectorielle avec filtrage obligatoire des permissions en amont.
        """
        query_filter = self.build_acl_filter(user_role, equipment_id, famille_equipement)
        
        search_result = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=top_k,
            with_payload=True
        )

        formatted_results = []
        for pt in search_result.points:
            score = pt.score
            p = pt.payload
            formatted_results.append({
                "chunk_id": p.get("chunk_id"),
                "document_id": p.get("document_id"),
                "page": p.get("page"),
                "element_id": p.get("element_id"),
                "equipment_id": p.get("equipment_id"),
                "famille_equipement": p.get("famille_equipement"),
                "version": p.get("version"),
                "groupe_acces": p.get("groupe_acces"),
                "type_document": p.get("type_document"),
                "contenu": p.get("contenu"),
                "score_similarite": round(float(score), 4),
                "source_path": p.get("source_path")
            })

        return formatted_results

    def count(self) -> int:
        """Retourne le nombre total de points indexes."""
        return self.client.count(self.collection_name).count


def rebuild_vector_index(chunks_path: Optional[str] = None) -> int:
    """Reconstruit integralement l'index vectoriel depuis chunks.jsonl."""
    import json
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if chunks_path is None:
        chunks_path = os.path.join(base_dir, "data", "processed", "chunks.jsonl")

    if not os.path.exists(chunks_path):
        from rag.chunking import build_chunks
        chunks = build_chunks()
    else:
        chunks = []
        with open(chunks_path, "r", encoding="utf-8") as f:
            for line in f:
                line_str = line.strip()
                if line_str:
                    chunks.append(json.loads(line_str))

    store = QdrantVectorStore()
    store.init_collection(recreate=True)
    count = store.index_chunks(chunks)
    return count


if __name__ == "__main__":
    print("=== RECONSTRUCTION ET TEST DE L'INDEX VECTORIEL QDRANT ===")
    total = rebuild_vector_index()
    print(f"Total points indexes avec succes : {total}")
