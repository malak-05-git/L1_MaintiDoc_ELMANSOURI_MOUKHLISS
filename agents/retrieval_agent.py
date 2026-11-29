"""
Agent 2 : Retrieval Agent pour MAINTiDOC.
Effectue la recherche documentaire hybride (Qdrant + BM25) ou croisée
avec filtrage strict des droits d'accès (ACL).
"""

import time
from typing import Dict, Any, List
from agents.state import MaintiDocState
from rag.hybrid_search import get_hybrid_retriever


def retrieval_agent_node(state: MaintiDocState) -> Dict[str, Any]:
    """Nœud du Retrieval Agent dans le workflow LangGraph."""
    start_time = time.time()
    intent = state.get("intent", "documentaire")
    question = state["question"]
    user_role = state.get("user_role", "responsables")
    doc_id = state.get("doc_id")
    equipment_family = state.get("equipment_family")
    equipment_id = state.get("equipment_id")

    # Si hors domaine, court-circuiter la recherche pour éviter les faux positifs
    if intent == "hors_domaine":
        latency = round(time.time() - start_time, 4)
        trace_entry = {
            "agent": "RetrievalAgent",
            "action": "Recherche ignorée (requête hors domaine déclarée)",
            "chunks_found": 0,
            "latency_seconds": latency
        }
        current_trace = list(state.get("execution_trace", []))
        current_trace.append(trace_entry)
        return {
            "retrieved_chunks": [],
            "citations": [],
            "retrieval_mode": "skipped_ood",
            "execution_trace": current_trace
        }

    retriever = get_hybrid_retriever()
    retrieved_chunks: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []

    # 1. Cas comparatif : recherche sur deux documents distincts
    if intent == "comparatif":
        retrieval_mode = "cross_document"
        hits_a = retriever.hybrid_search(
            query=question,
            user_role=user_role,
            doc_id="manuel_pompe_summit_2196",
            top_k=3
        )
        hits_b = retriever.hybrid_search(
            query=question,
            user_role=user_role,
            doc_id="manuel_compresseur_twinbusch",
            top_k=3
        )
        retrieved_chunks = hits_a + hits_b
    else:
        # 2. Cas standard ou multimodal : recherche hybride unifiée
        retrieval_mode = "hybrid"
        retrieved_chunks = retriever.hybrid_search(
            query=question,
            user_role=user_role,
            doc_id=doc_id,
            equipment_family=equipment_family,
            equipment_id=equipment_id,
            top_k=4
        )

    # Construction des citations
    for h in retrieved_chunks:
        doc_title = h.get("document_title") or h.get("document_id", "Manuel Officiel")
        page_num = h.get("page", 1)
        score = h.get("score_hybride", h.get("score_similarite", 0.0))
        snippet = (h.get("contenu") or "")[:200].strip()

        citations.append({
            "document_id": h.get("document_id"),
            "document_title": doc_title,
            "page": page_num,
            "score": score,
            "snippet": snippet
        })

    latency = round(time.time() - start_time, 4)
    trace_entry = {
        "agent": "RetrievalAgent",
        "action": f"Recherche {retrieval_mode} exécutée ({len(retrieved_chunks)} fragments retenus)",
        "chunks_found": len(retrieved_chunks),
        "latency_seconds": latency
    }
    current_trace = list(state.get("execution_trace", []))
    current_trace.append(trace_entry)

    return {
        "retrieved_chunks": retrieved_chunks,
        "citations": citations,
        "retrieval_mode": retrieval_mode,
        "execution_trace": current_trace
    }
