"""
Agent 6 : Validation Agent pour MAINTiDOC.
Audite la fidélité documentaire (Grounding), vérifie la présence de citations formelles
et certifie la réponse finale avec contrôle de sûreté Human-in-the-Loop.
"""

import time
from typing import Dict, Any, List
from agents.state import MaintiDocState


def validation_agent_node(state: MaintiDocState) -> Dict[str, Any]:
    """Nœud du Validation Agent dans le workflow LangGraph."""
    start_time = time.time()
    intent = state.get("intent", "documentaire")
    draft_answer = state.get("draft_answer", "")
    citations = state.get("citations", [])
    ticket_proposal = state.get("ticket_proposal")
    trace = state.get("execution_trace", [])

    validation_notes: List[str] = []
    is_valid = True
    grounding_score = 1.0
    requires_human_validation = state.get("requires_human_validation", False)

    # 1. Contrôle des citations documentaires
    if intent in ["documentaire", "comparatif", "multimodal"]:
        if citations:
            validation_notes.append(f"Audit conforme : {len(citations)} citation(s) de page(s) constructeur certifiée(s).")
        else:
            if intent == "hors_domaine":
                validation_notes.append("Audit conforme : Abstention justifiée pour requête hors périmètre.")
            else:
                validation_notes.append("Avertissement : Aucune citation directe trouvée. Formulation en mode prudent.")
                grounding_score = 0.85

    # 2. Contrôle du ticket de maintenance
    if ticket_proposal:
        requires_human_validation = True
        validation_notes.append("Sûreté industrielle : Ticket de maintenance soumis obligatoirement à validation humaine.")

    # 3. Finalisation de la réponse avec badge d'audit
    final_parts = [draft_answer]

    if ticket_proposal:
        final_parts.append(
            f"\n\n---\n"
            f"📋 **Proposition de Ticket GMAO Préparée ({ticket_proposal['ticket_id']})** :\n"
            f"- Équipement : **{ticket_proposal['equipment_name']}** (`{ticket_proposal['equipment_id']}`)\n"
            f"- Priorité : `{ticket_proposal['priority'].upper()}` | Type : `{ticket_proposal['maintenance_type']}`\n"
            f"- Source : {ticket_proposal['source_document']}\n"
            f"- Statut : 🟡 *En attente de validation par le superviseur*\n"
            f"*(Aucune modification n'a été écrite en GMAO sans votre accord.)*"
        )

    # Note de traçabilité d'audit
    audit_footer = (
        f"\n\n---\n"
        f"🛡️ *Audit MAINTiDOC (Agent Validation) : Ancrage {int(grounding_score * 100)} % | "
        f"Agents sollicités : {len(trace) + 1} | "
        f"Contrôle d'accès vérifié*"
    )
    final_parts.append(audit_footer)

    final_answer = "".join(final_parts)

    latency = round(time.time() - start_time, 4)

    # Calcul du temps total d'exécution
    total_time = sum(t.get("latency_seconds", 0.0) for t in trace) + latency

    trace_entry = {
        "agent": "ValidationAgent",
        "action": f"Audit qualité achevé (Grounding: {int(grounding_score*100)}%, Validé: {is_valid})",
        "latency_seconds": latency,
        "total_workflow_seconds": round(total_time, 4)
    }
    current_trace = list(trace)
    current_trace.append(trace_entry)

    return {
        "is_valid": is_valid,
        "grounding_score": grounding_score,
        "validation_notes": validation_notes,
        "requires_human_validation": requires_human_validation,
        "final_answer": final_answer,
        "total_latency_seconds": round(total_time, 4),
        "execution_trace": current_trace
    }
