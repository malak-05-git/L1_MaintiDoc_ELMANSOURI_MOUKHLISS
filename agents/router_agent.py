"""
Agent 1 : Router Agent pour MAINTiDOC.
Analyse la demande technique et qualifie l'intention pour orienter dynamiquement le graphe LangGraph.
"""

import time
from typing import Dict, Any
from agents.state import MaintiDocState

OUT_OF_DOMAIN_KEYWORDS = [
    "boeing", "avion", "aéronef", "chasse", "nucléaire", "pwr", "900mw",
    "climatiseur", "r134a", "toyota", "courroie de distribution", "e-404"
]

TICKET_KEYWORDS = [
    "créer un ticket", "ouvrir un ticket", "préparer un ticket", "demande d'intervention",
    "ordre de travail", "panne bloquante", "intervention urgente", "ticket de maintenance",
    "remplacer le roulement", "anomalie de pression", "fuite d'huile"
]

GMAO_KEYWORDS = [
    "historique", "dernière intervention", "interventions passées", "gmao",
    "ordres de travail", "pannes antérieures", "précédente révision", "carnet d'entretien"
]

COMPARATIVE_KEYWORDS = [
    "compare", "comparer", "comparaison", "différence entre", "versus", "vs", "par rapport"
]

VISUAL_KEYWORDS = [
    "schéma", "schema", "figure", "plan", "vue éclatée", "où se trouve", "ou se trouve",
    "vis de purge", "bouchon", "jauge", "cadran", "voyant", "photo", "dessin", "coupe"
]


def router_agent_node(state: MaintiDocState) -> Dict[str, Any]:
    """Nœud du Router Agent dans le workflow LangGraph."""
    start_time = time.time()
    q_lower = state["question"].lower()

    # Détection des intentions
    if any(k in q_lower for k in OUT_OF_DOMAIN_KEYWORDS):
        intent = "hors_domaine"
        reasoning = "La demande fait référence à des équipements hors du périmètre industriel supervisé."
    elif any(k in q_lower for k in TICKET_KEYWORDS) or ("ticket" in q_lower and ("créer" in q_lower or "creer" in q_lower or "ouvrir" in q_lower or "preparer" in q_lower or "préparer" in q_lower or "faire" in q_lower or "nouveau" in q_lower)):
        intent = "creation_ticket"
        reasoning = "La demande sollicite la préparation d'un ticket ou d'une intervention de maintenance."
    elif any(k in q_lower for k in GMAO_KEYWORDS):
        intent = "historique_gmao"
        reasoning = "La demande nécessite la consultation des historiques d'interventions GMAO (serveur MCP)."
    elif any(k in q_lower for k in COMPARATIVE_KEYWORDS) and (
        ("pompe" in q_lower and "compresseur" in q_lower) or
        ("summit" in q_lower and "twin" in q_lower)
    ):
        intent = "comparatif"
        reasoning = "La demande exige une comparaison croisée et rigoureuse entre deux manuels distincts."
    elif any(k in q_lower for k in VISUAL_KEYWORDS):
        intent = "multimodal"
        reasoning = "La demande requiert l'inspection d'une figure technique ou la localisation d'un composant."
    else:
        intent = "documentaire"
        reasoning = "La demande relève d'une consultation documentaire standard (procédures, valeurs, consignes)."

    latency = round(time.time() - start_time, 4)
    trace_entry = {
        "agent": "RouterAgent",
        "action": f"Qualification d'intention : '{intent}'",
        "reasoning": reasoning,
        "latency_seconds": latency
    }

    current_trace = list(state.get("execution_trace", []))
    current_trace.append(trace_entry)

    return {
        "intent": intent,
        "reasoning": reasoning,
        "execution_trace": current_trace
    }
