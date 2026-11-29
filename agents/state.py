"""
État partagé (State) pour le graphe d'orchestration multi-agents LangGraph de MAINTiDOC.
Définit l'ensemble des données transitant entre les agents spécialisés.
"""

from typing import List, Dict, Any, Optional, TypedDict


class MaintiDocState(TypedDict):
    """État global partagé du workflow multi-agents."""
    # Entrées utilisateur
    question: str
    user_role: str
    doc_id: Optional[str]
    equipment_family: Optional[str]
    equipment_id: Optional[str]

    # Analyse d'intention (Router Agent)
    intent: str  # 'documentaire' | 'multimodal' | 'comparatif' | 'historique_gmao' | 'creation_ticket' | 'hors_domaine'
    reasoning: str

    # Données documentaires (Retrieval Agent)
    retrieved_chunks: List[Dict[str, Any]]
    citations: List[Dict[str, Any]]
    retrieval_mode: str  # 'hybrid' | 'dense' | 'cross_document'

    # Données visuelles (Vision Agent)
    associated_figures: List[Dict[str, Any]]
    visual_explanation: Optional[str]

    # Données GMAO / Historique (MCP / GMAO)
    gmao_history: List[Dict[str, Any]]

    # Synthèse d'expertise (Technical Expert Agent)
    draft_answer: str
    is_comparative: bool

    # Proposition d'intervention (Maintenance Agent)
    ticket_proposal: Optional[Dict[str, Any]]

    # Audit & Contrôle qualité (Validation Agent)
    is_valid: bool
    grounding_score: float
    validation_notes: List[str]
    requires_human_validation: bool

    # Résultat final et traçabilité
    final_answer: str
    execution_trace: List[Dict[str, Any]]
    total_latency_seconds: float
    error: Optional[str]
