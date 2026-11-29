"""
Tests d'integration de l'API FastAPI MAINTiDOC.
Verifie les codes HTTP, la validation Pydantic, et le blocage 403 sur violation ACL.
"""

import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_api_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert data["vector_db_points"] > 50


def test_api_search_authorized_pompe():
    payload = {
        "question": "Que signifie le code P-AL01 ?",
        "user_role": "techniciens_pompes",
        "equipment_id": "POMPE-PC-01",
        "top_k": 3
    }
    response = client.post("/documents/search", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["total_results"] > 0
    # Verifier qu'aucun document compresseur n'a fuite
    for s in data["sources"]:
        assert s["famille_equipement"] == "pompes_centrifuges"


def test_api_search_invalid_role():
    payload = {
        "question": "Pression refoulement",
        "user_role": "role_hacker_inconnu",
        "top_k": 3
    }
    response = client.post("/documents/search", json=payload)
    assert response.status_code == 403


def test_api_document_details_acl_authorized():
    # Technicien pompes consulte un document de pompe
    response = client.get("/documents/manuel_pompe_pc_01?user_role=techniciens_pompes")
    assert response.status_code == 200
    data = response.json()
    assert data["document_id"] == "manuel_pompe_pc_01"
    assert data["statut_acces"] == "AUTORISE"


def test_api_document_details_acl_forbidden():
    # Technicien pompes tente d'acceder aux details d'un compresseur
    response = client.get("/documents/manuel_compresseur_ca_01?user_role=techniciens_pompes")
    assert response.status_code == 403
    assert "Acces refuse" in response.json()["detail"]


def test_api_document_download_forbidden():
    # Technicien compresseur tente de telecharger un manuel de pompe
    response = client.get("/documents/manuel_pompe_pc_01/download?user_role=techniciens_compresseurs")
    assert response.status_code == 403


def test_api_document_not_found():
    response = client.get("/documents/doc_fantome_999?user_role=responsables")
    assert response.status_code == 404


def test_api_real_documents_list():
    response = client.get("/documents/real/list")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    filenames = [f["filename"] for f in data["documents"]]
    assert "manuel_pompe_summit_2196.pdf" in filenames


def test_api_real_document_answer():
    payload = {
        "question": "Quelles huiles recommandées dans le Tableau 4 ?",
        "doc_id": "manuel_pompe_summit_2196",
        "top_k": 3
    }
    response = client.post("/documents/real/answer", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "answered"
    assert len(data["citations"]) > 0
    assert "Page" in data["answer"]

