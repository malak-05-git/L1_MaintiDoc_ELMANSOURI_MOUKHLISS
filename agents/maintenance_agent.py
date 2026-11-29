"""
Agent 5 : Maintenance Agent pour MAINTiDOC.
Prépare des propositions structurées d'ordres d'intervention / tickets GMAO
avec schéma validé et soumission obligatoire à validation humaine.
"""

import time
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from agents.state import MaintiDocState


def maintenance_agent_node(state: MaintiDocState) -> Dict[str, Any]:
    """Nœud du Maintenance Agent dans le workflow LangGraph."""
    start_time = time.time()
    question = state["question"]
    citations = state.get("citations", [])
    doc_id = state.get("doc_id", "")
    equipment_id = state.get("equipment_id")

    # Déterminer l'équipement concerné
    q_lower = question.lower()
    if not equipment_id:
        if "twin" in q_lower or "compresseur" in q_lower:
            equipment_id = "COMP-TWINBUSCH-200"
            equip_name = "Compresseur d'air Twin Busch TWKL-200"
            default_priority = "haute" if "pression" in q_lower or "fuite" in q_lower else "moyenne"
        elif "summit" in q_lower or "pompe" in q_lower:
            equipment_id = "POMPE-SUMMIT-2196"
            equip_name = "Pompe centrifuge Summit 2196"
            default_priority = "haute" if "vibration" in q_lower or "surchauffe" in q_lower else "moyenne"
        else:
            equipment_id = "EQ-MAINT-GEN"
            equip_name = "Équipement industriel général"
            default_priority = "moyenne"
    else:
        equip_name = equipment_id

    # Déterminer la source documentaire de référence
    source_ref = "Documentation constructeur générale"
    if citations:
        c = citations[0]
        source_ref = f"{c.get('document_title', 'Manuel')} (Page {c.get('page', 1)})"

    ticket_id = f"TICK-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    # Déterminer le type d'intervention
    if any(k in q_lower for k in ["panne", "anomalie", "bloqu", "urgence", "alarme", "bruit"]):
        maint_type = "corrective"
    elif any(k in q_lower for k in ["vidange", "filtre", "purge", "graissage", "préventif"]):
        maint_type = "preventive"
    else:
        maint_type = "inspection"

    ticket_proposal = {
        "ticket_id": ticket_id,
        "equipment_id": equipment_id,
        "equipment_name": equip_name,
        "title": f"Demande d'intervention : {question[:60]}...",
        "description": f"Symptôme / demande signalée : {question}",
        "maintenance_type": maint_type,
        "priority": default_priority,
        "source_document": source_ref,
        "recommended_actions": [
            "Consignation électrique et isolement des énergies (Procédure LOTO).",
            "Vérification des paramètres de fonctionnement et inspection visuelle.",
            f"Application des consignes issues de {source_ref}.",
            "Essai à vide puis sous charge avec enregistrement des mesures."
        ],
        "created_at": datetime.now().isoformat(),
        "status": "en_attente_validation",
        "requires_human_validation": True,
        "validation_comment": None
    }

    latency = round(time.time() - start_time, 4)
    trace_entry = {
        "agent": "MaintenanceAgent",
        "action": f"Proposition de ticket générée ({ticket_id}) - Soumise à validation humaine",
        "ticket_id": ticket_id,
        "latency_seconds": latency
    }
    current_trace = list(state.get("execution_trace", []))
    current_trace.append(trace_entry)

    return {
        "ticket_proposal": ticket_proposal,
        "requires_human_validation": True,
        "execution_trace": current_trace
    }
