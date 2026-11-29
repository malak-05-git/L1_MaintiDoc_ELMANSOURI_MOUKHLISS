"""
Tests du moteur de recherche RAG (Points 6, 7, 8, 9, 11, 12).
Verifie :
- 6. Generation d'embeddings multilingues (dim 384).
- 7. Indexation Qdrant en local.
- 8. Recherche documentaire nominale.
- 9. Filtrage par equipement exact.
- 11. Gestion des equipements absents.
- 12. Detection et signalement des contradictions.
"""

import pytest
from rag.embeddings import get_text_embedder, EMBEDDING_DIM
from rag.vector_store import QdrantVectorStore
from rag.retrieval import search_documents


def test_6_embeddings_generation():
    embedder = get_text_embedder()
    vec = embedder.embed_query("Que signifie le code P-AL01 pour la pompe ?")
    assert len(vec) == EMBEDDING_DIM
    assert isinstance(vec[0], float)


def test_7_qdrant_vector_store():
    store = QdrantVectorStore()
    count = store.count()
    assert count > 50


def test_8_retrieval_scenario_pal01():
    """Scenario 1 : Que signifie le code P-AL01 ?"""
    res = search_documents("Que signifie le code P-AL01 ?", "techniciens_pompes", "POMPE-PC-01")
    assert res["status"] == "success"
    assert res["total_results"] > 0
    top_doc = res["sources"][0]
    assert "alarmes_codes_pompe_pc_01" in top_doc["document_id"] or "manuel_pompe_pc_01" in top_doc["document_id"]
    assert top_doc["equipment_id"] == "POMPE-PC-01"
    assert "P-AL01" in top_doc["contenu"] or "vibrations" in top_doc["contenu"].lower()


def test_8_retrieval_scenario_filter_ca01():
    """Scenario 2 : Filtre compresseur COMP-CA-01."""
    res = search_documents("Quelles informations sont disponibles sur le filtre du compresseur ?", "techniciens_compresseurs", "COMP-CA-01")
    assert res["status"] == "success"
    assert res["total_results"] > 0
    found_filter = any("filtre" in s["contenu"].lower() for s in res["sources"])
    assert found_filter is True


def test_9_equipment_filtering():
    """Point 9 : Filtrage strict par equipment_id."""
    res = search_documents("Procedure de demarrage", "techniciens_pompes", "POMPE-PC-01")
    for s in res["sources"]:
        assert s["equipment_id"] == "POMPE-PC-01"


def test_11_missing_equipment():
    """Point 11 : Gestion propre des equipements absents."""
    res = search_documents("Consignes d'entretien", "techniciens_pompes", "TURBINE-INEXISTANTE")
    assert res["status"] == "no_results"
    assert "absent du corpus" in res["warning"]


def test_12_contradiction_detection():
    """Point 12 : Detection et non-choix arbitraire sur le voyant O-01."""
    res = search_documents("Comment interpreter le voyant O-01 sur PC-100 ?", "techniciens_pompes", "POMPE-PC-01")
    assert res["contradiction_detected"] is True
    assert res["contradiction_details"] is not None
    assert "CONTRADICTION DETECTEE" in res["contradiction_details"]
