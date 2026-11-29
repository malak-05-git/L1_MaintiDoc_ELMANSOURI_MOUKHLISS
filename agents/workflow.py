"""
Workflow d'orchestration multi-agents LangGraph pour MAINTiDOC.
Construit un StateGraph exécutable reliant les 6 agents spécialisés :
Router -> Retrieval -> (Vision / Maintenance si nécessaire) -> Technical Expert -> Validation -> END.
"""

from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, START, END

from agents.state import MaintiDocState
from agents.router_agent import router_agent_node
from agents.retrieval_agent import retrieval_agent_node
from agents.vision_agent import vision_agent_node
from agents.technical_expert_agent import technical_expert_agent_node
from agents.maintenance_agent import maintenance_agent_node
from agents.validation_agent import validation_agent_node


def route_after_router(state: MaintiDocState) -> str:
    """Aiguillage conditionnel après qualification de l'intention."""
    intent = state.get("intent", "documentaire")
    if intent == "hors_domaine":
        # Saut direct à l'expert pour formuler l'abstention
        return "technical_expert"
    return "retrieval"


def route_after_retrieval(state: MaintiDocState) -> str:
    """Aiguillage conditionnel après recherche documentaire."""
    intent = state.get("intent", "documentaire")
    if intent == "multimodal":
        return "vision"
    elif intent == "creation_ticket":
        return "maintenance"
    return "technical_expert"


def create_maintidoc_graph() -> StateGraph:
    """Construit et configure le graphe d'états LangGraph de MAINTiDOC."""
    workflow = StateGraph(MaintiDocState)

    # 1. Ajout des nœuds des 6 agents spécialisés
    workflow.add_node("router", router_agent_node)
    workflow.add_node("retrieval", retrieval_agent_node)
    workflow.add_node("vision", vision_agent_node)
    workflow.add_node("technical_expert", technical_expert_agent_node)
    workflow.add_node("maintenance", maintenance_agent_node)
    workflow.add_node("validation", validation_agent_node)

    # 2. Définition des transitions
    workflow.add_edge(START, "router")

    # Transition conditionnelle depuis Router
    workflow.add_conditional_edges(
        "router",
        route_after_router,
        {
            "technical_expert": "technical_expert",
            "retrieval": "retrieval"
        }
    )

    # Transition conditionnelle depuis Retrieval
    workflow.add_conditional_edges(
        "retrieval",
        route_after_retrieval,
        {
            "vision": "vision",
            "maintenance": "maintenance",
            "technical_expert": "technical_expert"
        }
    )

    # Vision mène à l'expert technique
    workflow.add_edge("vision", "technical_expert")

    # Maintenance mène à l'expert technique
    workflow.add_edge("maintenance", "technical_expert")

    # Technical Expert mène toujours à la Validation
    workflow.add_edge("technical_expert", "validation")

    # Validation clôture le workflow
    workflow.add_edge("validation", END)

    return workflow


# Compilation du graphe LangGraph
_COMPILED_GRAPH = create_maintidoc_graph().compile()


def run_agentic_workflow(
    question: str,
    user_role: str = "responsables",
    doc_id: Optional[str] = None,
    equipment_family: Optional[str] = None,
    equipment_id: Optional[str] = None
) -> MaintiDocState:
    """
    Point d'entrée pour exécuter le workflow multi-agents LangGraph complet.
    Retourne l'état final enrichi avec la réponse, les citations, les figures et la trace d'exécution.
    """
    initial_state: MaintiDocState = {
        "question": question,
        "user_role": user_role,
        "doc_id": doc_id,
        "equipment_family": equipment_family,
        "equipment_id": equipment_id,
        "intent": "",
        "reasoning": "",
        "retrieved_chunks": [],
        "citations": [],
        "retrieval_mode": "",
        "associated_figures": [],
        "visual_explanation": None,
        "gmao_history": [],
        "draft_answer": "",
        "is_comparative": False,
        "ticket_proposal": None,
        "is_valid": False,
        "grounding_score": 0.0,
        "validation_notes": [],
        "requires_human_validation": False,
        "final_answer": "",
        "execution_trace": [],
        "total_latency_seconds": 0.0,
        "error": None
    }

    result = _COMPILED_GRAPH.invoke(initial_state)
    return result
