"""
MAINTiDOC - Suite de tests unitaires et d'integration pour le Livrable 2 (RAG Multimodal).
Valide :
 1. Indexation visuelle des figures et schemas
 2. Recherche Mode A (texte seul + figures associees)
 3. Recherche Mode B (texte + photo conjointe via OCR)
 4. Recherche Mode C (photo seule / similarite visuelle)
 5. Filtrage d'acces strict (Pre-search ACL)
 6. Endpoints FastAPI officiels L2 (/api/v1/search/multimodal, /api/v1/figures/{id}, /api/v1/eval/metrics)
"""

import os
import pytest
from fastapi.testclient import TestClient

from rag.visual_indexer import get_visual_indexer
from security.access_control import get_authorized_families, resolve_user_role
from api.main import app

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def visual_indexer():
    vi = get_visual_indexer()
    return vi


@pytest.fixture(scope="module")
def api_client():
    return TestClient(app)


def test_visual_catalog_count(visual_indexer):
    """Verifie que le catalogue contient bien l'ensemble des figures reelles et synthetiques."""
    catalog = visual_indexer.build_figures_catalog()
    assert len(catalog) >= 74, f"Attendu au moins 74 figures, obtenu {len(catalog)}"
    
    # Verifier la presence de figures pompes et compresseurs
    fams = set(f["famille_equipement"] for f in catalog)
    assert "pompes_centrifuges" in fams
    assert "compresseurs_air" in fams


def test_search_mode_a(visual_indexer):
    """Test Recherche Mode A (texte seul)."""
    res = visual_indexer.search_mode_a(
        query="procedure d'alignement pompe centrifuge",
        user_role="techniciens_pompes",
        top_k=3
    )
    assert res["mode"] == "Mode A (Texte seul)"
    assert res["total_text_hits"] > 0
    # Verifier que les fragments retournes respectent l'ACL
    for hit in res["text_results"]:
        assert hit["famille_equipement"] == "pompes_centrifuges"


def test_search_mode_b_multimodal(visual_indexer):
    """Test Recherche Mode B (texte + photo conjointe)."""
    sample_img = os.path.join(BASE_DIR, "data", "images", "panneau_pc_100.png")
    assert os.path.exists(sample_img)

    res = visual_indexer.search_mode_b(
        query="voyant alarme defaut thermique",
        image_path=sample_img,
        user_role="techniciens_pompes",
        top_k=3
    )
    assert res["mode"] == "Mode B (Texte + Photo)"
    assert len(res["top_figures"]) > 0
    assert len(res["top_text_chunks"]) > 0
    # Verifier que l'OCR a detecte du texte sur le panneau
    assert len(res["extracted_ocr"]) > 0


def test_search_mode_c_visual(visual_indexer):
    """Test Recherche Mode C (photo seule / similarite visuelle)."""
    sample_img = os.path.join(BASE_DIR, "data", "images", "figures", "manuel_compresseur_twinbusch_p10_fig1.jpeg")
    assert os.path.exists(sample_img)

    res = visual_indexer.search_mode_c(
        image_path=sample_img,
        user_role="techniciens_compresseurs",
        top_k=3
    )
    assert res["mode"] == "Mode C (Photo seule)"
    assert len(res["results"]) > 0
    top_hit = res["results"][0]
    # Doit retrouver un composant compresseur
    assert top_hit["famille_equipement"] == "compresseurs_air"
    assert top_hit["score"] > 0.4


def test_multimodal_pre_search_acl(visual_indexer):
    """Verifie le cloisonnement strict : technicien pompes ne peut pas voir d'images compresseurs."""
    sample_img = os.path.join(BASE_DIR, "data", "images", "figures", "manuel_compresseur_twinbusch_p10_fig1.jpeg")
    
    res = visual_indexer.search_mode_c(
        image_path=sample_img,
        user_role="techniciens_pompes",  # Technicien pompes !
        top_k=5
    )
    # Toutes les figures retournees doivent imperativement etre des pompes
    for r in res["results"]:
        assert r["famille_equipement"] == "pompes_centrifuges", (
            f"Fuite ACL : figure compresseur {r['figure_id']} retournee a un technicien pompes !"
        )


def test_api_search_multimodal_endpoint(api_client):
    """Teste l'endpoint POST /api/v1/search/multimodal."""
    # Mode A
    r = api_client.post("/api/v1/search/multimodal", json={
        "query": "purge des condensats cuve",
        "mode": "A",
        "user_role": "techniciens_compresseurs",
        "top_k": 3
    })
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert data["mode"] == "A"
    assert data["data"]["total_text_hits"] > 0


def test_api_figure_detail_and_security(api_client):
    """Teste l'endpoint GET /api/v1/figures/{id} et la reponse 403 en cas d'acces non autorise."""
    # Acces autorise
    r_ok = api_client.get("/api/v1/figures/panneau_pc_100", headers={"x-user-role": "techniciens_pompes"})
    assert r_ok.status_code == 200
    assert r_ok.json()["figure_id"] == "panneau_pc_100"

    # Acces refuse
    r_denied = api_client.get("/api/v1/figures/manuel_compresseur_twinbusch_p10_fig1", headers={"x-user-role": "techniciens_pompes"})
    assert r_denied.status_code == 403
    assert "refus" in r_denied.json()["detail"].lower()


def test_api_eval_metrics_endpoint(api_client):
    """Teste l'endpoint GET /api/v1/eval/metrics."""
    r = api_client.get("/api/v1/eval/metrics")
    assert r.status_code == 200
    d = r.json()
    assert d["total_test_questions"] == 20
    assert d["metrics"]["maintidoc_config2"]["recall_at_5"] >= 0.45
    assert d["metrics"]["maintidoc_config2"]["mrr_at_10"] >= 0.30
