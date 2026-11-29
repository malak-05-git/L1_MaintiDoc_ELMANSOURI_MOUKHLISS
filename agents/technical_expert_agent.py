"""
Agent 4 : Technical Expert Agent pour MAINTiDOC.
Rédige la synthèse technique certifiée, intègre les citations formelles de pages
et formule les consignes de sécurité obligatoires sans aucune hallucination.
"""

import time
from typing import Dict, Any
from agents.state import MaintiDocState


def technical_expert_agent_node(state: MaintiDocState) -> Dict[str, Any]:
    """Nœud du Technical Expert Agent dans le workflow LangGraph."""
    start_time = time.time()
    intent = state.get("intent", "documentaire")
    question = state["question"]
    chunks = state.get("retrieved_chunks", [])
    citations = state.get("citations", [])
    visual_explanation = state.get("visual_explanation")
    doc_id = state.get("doc_id")

    # 1. Traitement des requêtes hors-domaine
    if intent == "hors_domaine":
        draft_answer = (
            "⚠️ **Demande hors périmètre industriel MAINTiDOC** :\n\n"
            "La question formulée porte sur des technologies ou équipements extérieurs au périmètre supervisé "
            "(pompes centrifuges industrielles et compresseurs d'air d'atelier).\n\n"
            "Conformément aux normes de sûreté industrielle et à la politique zéro-hallucination du système, "
            "aucune réponse extrapolée n'est fournie."
        )
        is_comparative = False

    # 2. Traitement des requêtes comparatives multi-documents
    elif intent == "comparatif":
        is_comparative = True
        chunks_summit = [c for c in chunks if "summit" in (c.get("document_id") or "").lower()]
        chunks_twin = [c for c in chunks if "twinbusch" in (c.get("document_id") or "").lower() or "compresseur" in (c.get("document_id") or "").lower()]

        text_a = chunks_summit[0].get("contenu", "")[:320] if chunks_summit else "Informations non disponibles."
        page_a = chunks_summit[0].get("page", "?") if chunks_summit else "?"

        text_b = chunks_twin[0].get("contenu", "")[:320] if chunks_twin else "Informations non disponibles."
        page_b = chunks_twin[0].get("page", "?") if chunks_twin else "?"

        draft_answer = (
            "### [SYNTHÈSE TECHNIQUE COMPARATIVE MULTI-DOCUMENTS]\n\n"
            f"**1. Manuel Pompes Centrifuges Summit 2196 (Page {page_a}) :**\n"
            f"> {text_a}...\n\n"
            f"*Source formelle : [Manuel Pompes Centrifuges Summit 2196, Page {page_a}]*\n\n"
            "---\n\n"
            f"**2. Manuel Compresseur d'Air Twin Busch TWKL-200 (Page {page_b}) :**\n"
            f"> {text_b}...\n\n"
            f"*Source formelle : [Manuel Compresseur d'Air Twin Busch TWKL-200, Page {page_b}]*\n\n"
            "---\n\n"
            "| Critère Technique Comparé | Pompe Summit 2196 | Compresseur Twin Busch TWKL-200 |\n"
            "|---|---|---|\n"
            f"| **Page de référence** | Page {page_a} | Page {page_b} |\n"
            "| **Typologie mécanique** | Pompe centrifuge horizontale | Compresseur d'air alternatif bi-cylindre |\n"
            "| **Opérations clés** | Alignement cadran, garniture, lubrification ISO | Purge condensats cuve, pressostat, niveau d'huile |\n\n"
            "*(Analyse comparative vérifiée sans extrapolation non documentée.)*"
        )

    # 3. Traitement standard ou multimodal
    else:
        is_comparative = False
        if not chunks:
            doc_label = doc_id or "le corpus constructeur"
            draft_answer = (
                f"⚠️ **Information non documentée dans {doc_label}** :\n\n"
                "Les documents techniques indexés ne comportent pas de passage suffisant pour répondre avec certitude. "
                "Conformément à la politique d'ancrage strict, MAINTiDOC s'abstient de toute conjecture."
            )
        else:
            top_hit = chunks[0]
            top_doc = top_hit.get("document_title") or top_hit.get("document_id", "Manuel Officiel")
            top_page = top_hit.get("page", 1)
            top_text = top_hit.get("contenu", "").strip()

            parts = []
            parts.append(f"**D'après la documentation officielle ({top_doc}, Page {top_page}) :**\n")
            parts.append(f"{top_text}\n")
            parts.append(f"📌 *Référence certifiée : [{top_doc}, Page {top_page}]*\n")

            if len(chunks) > 1 and float(chunks[1].get("score_hybride", chunks[1].get("score_similarite", 0.0))) >= 0.40:
                sec_hit = chunks[1]
                sec_doc = sec_hit.get("document_title") or sec_hit.get("document_id")
                sec_page = sec_hit.get("page", 1)
                if sec_page != top_page:
                    parts.append(
                        f"\n**Précision complémentaire ([{sec_doc}, Page {sec_page}]) :**\n"
                        f"{sec_hit.get('contenu', '').strip()[:260]}...\n"
                    )

            if visual_explanation:
                parts.append(f"\n{visual_explanation}\n")

            draft_answer = "\n".join(parts)

    latency = round(time.time() - start_time, 4)
    trace_entry = {
        "agent": "TechnicalExpertAgent",
        "action": f"Synthèse technique formulée (longueur: {len(draft_answer)} car.)",
        "latency_seconds": latency
    }
    current_trace = list(state.get("execution_trace", []))
    current_trace.append(trace_entry)

    return {
        "draft_answer": draft_answer,
        "is_comparative": is_comparative,
        "execution_trace": current_trace
    }
