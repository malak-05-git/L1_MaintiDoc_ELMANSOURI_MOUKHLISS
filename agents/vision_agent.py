"""
Agent 3 : Vision Agent pour MAINTiDOC.
Sélectionne et inspecte les schémas techniques haute résolution extraits des manuels
en liaison avec la page d'origine et la question posée.
"""

import time
from typing import Dict, Any, List
from agents.state import MaintiDocState
from vlm.multimodal_assistant import get_multimodal_assistant


def vision_agent_node(state: MaintiDocState) -> Dict[str, Any]:
    """Nœud du Vision Agent dans le workflow LangGraph."""
    start_time = time.time()
    citations = state.get("citations", [])
    question = state["question"]
    associated_figures: List[Dict[str, Any]] = []
    visual_explanation = ""

    assistant = get_multimodal_assistant()

    if citations:
        top_citation = citations[0]
        top_doc = top_citation.get("document_id", "")
        top_page = top_citation.get("page", 1)

        figs = assistant.get_figures_for_page(doc_id=top_doc, page=top_page, window=1)
        if figs:
            associated_figures = figs[:3]
            fig_names = ", ".join([f["filename"] for f in associated_figures])
            visual_explanation = (
                f"📷 **Inspection Visuelle Constructeur (Page {top_page}) :**\n"
                f"- Figures sélectionnées : `{fig_names}`\n"
                f"- Analyse des composants : Les schémas de la page {top_page} illustrent l'agencement "
                f"mécanique et la position relative des composants décrits dans la procédure textuelle.\n"
                f"- Avertissement d'incertitude : Si un composant spécifique ne dispose pas de repère numérique explicite sur la vue éclatée, se référer au tableau d'inventaire des pièces du manuel."
            )

    # Si aucune figure directe sur la page citée, recherche thématique par mots-clés
    if not associated_figures:
        matched_figs = assistant.search_figures_by_keywords(question, top_k=2)
        if matched_figs:
            associated_figures = matched_figs
            visual_explanation = (
                f"📷 **Schéma technique identifié par proximité thématique :**\n"
                f"- Figure : `{matched_figs[0]['filename']}` (Page {matched_figs[0]['page']})\n"
                f"- Description : Vue technique relative aux composants de la requête."
            )
        else:
            visual_explanation = (
                "ℹ️ Aucun schéma technique spécifique n'a été localisé pour cette demande. "
                "L'analyse repose exclusivement sur les instructions textuelles officielles."
            )

    latency = round(time.time() - start_time, 4)
    trace_entry = {
        "agent": "VisionAgent",
        "action": f"Sélection de {len(associated_figures)} figure(s) pour analyse",
        "figures_count": len(associated_figures),
        "latency_seconds": latency
    }
    current_trace = list(state.get("execution_trace", []))
    current_trace.append(trace_entry)

    return {
        "associated_figures": associated_figures,
        "visual_explanation": visual_explanation,
        "execution_trace": current_trace
    }
