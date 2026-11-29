"""
Tests unitaires pour l'Orchestration Multi-Agents LangGraph.
Valide le routage conditionnel, la propagation d'état et les 6 agents spécialisés.
"""

import pytest
from agents import run_agentic_workflow
from agents.router_agent import router_agent_node
from agents.state import MaintiDocState


def test_1_router_intent_classification():
    # Test 1 : Requête documentaire
    s1: MaintiDocState = {"question": "Quelles sont les huiles de lubrification ?", "execution_trace": []}  # type: ignore
    r1 = router_agent_node(s1)
    assert r1["intent"] == "documentaire"

    # Test 2 : Requête multimodale
    s2: MaintiDocState = {"question": "Où se trouve la vis de purge sur le schéma ?", "execution_trace": []}  # type: ignore
    r2 = router_agent_node(s2)
    assert r2["intent"] == "multimodal"

    # Test 3 : Requête comparative
    s3: MaintiDocState = {"question": "Compare la pompe Summit et le compresseur Twin Busch", "execution_trace": []}  # type: ignore
    r3 = router_agent_node(s3)
    assert r3["intent"] == "comparatif"

    # Test 4 : Demande de création de ticket
    s4: MaintiDocState = {"question": "Créer un ticket pour fuite d'huile sur la pompe", "execution_trace": []}  # type: ignore
    r4 = router_agent_node(s4)
    assert r4["intent"] == "creation_ticket"

    # Test 5 : Demande hors domaine
    s5: MaintiDocState = {"question": "Consommation d'un réacteur Boeing 777", "execution_trace": []}  # type: ignore
    r5 = router_agent_node(s5)
    assert r5["intent"] == "hors_domaine"


def test_2_langgraph_standard_execution_flow():
    res = run_agentic_workflow("Quelle est la durée de la garantie Summit Pump ?")
    assert res["intent"] == "documentaire"
    trace = [s["agent"] for s in res["execution_trace"]]
    assert "RouterAgent" in trace
    assert "RetrievalAgent" in trace
    assert "TechnicalExpertAgent" in trace
    assert "ValidationAgent" in trace
    assert res["is_valid"] is True
    assert len(res["final_answer"]) > 50


def test_3_langgraph_multimodal_vision_branch():
    res = run_agentic_workflow("Où se trouve la vis de purge du compresseur ?")
    assert res["intent"] == "multimodal"
    trace = [s["agent"] for s in res["execution_trace"]]
    assert "VisionAgent" in trace
    assert len(res["associated_figures"]) > 0
    assert "Page" in res["final_answer"]


def test_4_langgraph_ticket_proposal_branch():
    res = run_agentic_workflow("Créer un ticket pour anomalie de pression sur le compresseur Twin Busch")
    assert res["intent"] == "creation_ticket"
    trace = [s["agent"] for s in res["execution_trace"]]
    assert "MaintenanceAgent" in trace
    assert res["ticket_proposal"] is not None
    assert res["requires_human_validation"] is True
    assert res["ticket_proposal"]["status"] == "en_attente_validation"


def test_5_langgraph_out_of_domain_abstention():
    res = run_agentic_workflow("Quelle est la consommation d'un turboréacteur Boeing ?")
    assert res["intent"] == "hors_domaine"
    trace = [s["agent"] for s in res["execution_trace"]]
    # RetrievalAgent doit être ignoré
    assert "RetrievalAgent" not in trace
    assert "périmètre" in res["final_answer"].lower() or "hors" in res["final_answer"].lower()
