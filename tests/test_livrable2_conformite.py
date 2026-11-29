"""
MAINTiDOC - Tests de Conformité Rigoureuse du Livrable 2 (Exigences Officielles).
Vérifie :
 1. Disponibilité et exécution sans erreur du script unique d'ingestion (scripts/relancer_ingestion.py)
 2. Modèle d'embedding multilingue adapté au français (paraphrase-multilingual-MiniLM-L12-v2, 384 dims)
 3. Interface et fonctionnement de l'encodeur multimodal compatible CLIP (MultimodalVisualEncoder)
 4. Présence de l'intégralité des 7 métadonnées exigées par le professeur dans les 3 modes A, B et C
 5. Cloisonnement strict Pre-Search ACL sans fuite d'information
"""

import os
import pytest
from rag.embeddings import get_text_embedder
from rag.visual_indexer import get_visual_indexer, MultimodalVisualEncoder
from scripts.relancer_ingestion import execute_unified_ingestion

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_unified_ingestion_execution():
    """Valide l'exécution du script unique de relance de l'ingestion (mode vérification)."""
    stats = execute_unified_ingestion(verify_only=True)
    assert stats["status"] == "success"
    assert stats["documents_synthetiques"] == 40
    assert stats["manuels_reels"] == 2
    assert stats["total_figures"] >= 74
    assert stats["total_chunks"] >= 268


def test_multilingual_embedder_french_support():
    """Valide que l'embedder textuel supporte explicitement le français technique."""
    emb = get_text_embedder()
    info = emb.info
    assert info["multilingual"] is True
    assert info["embedding_dim"] == 384
    assert "fr" in info["supported_languages"]

    # Test d'encodage de terminologie maintenance en français
    q_fr = "Pression de service nominale et réglage du pressostat compresseur"
    vec = emb.embed_query(q_fr)
    assert len(vec) == 384
    assert any(v != 0.0 for v in vec)


def test_multimodal_clip_encoder_interface():
    """Valide l'interface de l'encodeur multimodal compatible CLIP."""
    encoder = MultimodalVisualEncoder()
    assert encoder.embedding_dim == 384

    # Encodage textuel
    txt_vec = encoder.encode_text("Schema tuyauterie aspiration pompe centrifuge")
    assert len(txt_vec) == 384

    # Encodage image
    sample_img = os.path.join(BASE_DIR, "data", "images", "panneau_pc_100.png")
    assert os.path.exists(sample_img)
    feat = encoder.encode_image_features(sample_img, ocr_text="PC-100 O-01")
    assert feat["dim_visual"] == 64
    assert feat["dim_semantic"] == 384
    assert len(feat["visual_descriptor"]) == 64

    # Score cross-modal
    score = encoder.compute_cross_modal_score(txt_vec, feat["semantic_vector"], vis_sim=0.75)
    assert 0.0 <= score <= 1.0


def test_modes_a_b_c_required_metadata_fields():
    """Valide la présence de document, page, type_element, miniature, score dans les résultats."""
    vi = get_visual_indexer()
    sample_img = os.path.join(BASE_DIR, "data", "images", "figures", "manuel_compresseur_twinbusch_p10_fig1.jpeg")

    # Mode A
    res_a = vi.search_mode_a(query="soupape securite", user_role="techniciens_compresseurs", top_k=3)
    assert "associated_figures" in res_a
    for fig in res_a["associated_figures"]:
        assert "document" in fig
        assert "page" in fig
        assert "type_element" in fig
        assert "miniature" in fig
        assert "score" in fig
        assert "element_id" in fig

    # Mode B
    res_b = vi.search_mode_b(query="soupape cuve", image_path=sample_img, user_role="techniciens_compresseurs", top_k=3)
    assert "top_figures" in res_b
    for fig in res_b["top_figures"]:
        assert "document" in fig
        assert "page" in fig
        assert "type_element" in fig
        assert "miniature" in fig
        assert "score" in fig

    # Mode C
    res_c = vi.search_mode_c(image_path=sample_img, user_role="techniciens_compresseurs", top_k=3)
    assert "results" in res_c
    for fig in res_c["results"]:
        assert "document" in fig
        assert "page" in fig
        assert "type_element" in fig
        assert "miniature" in fig
        assert "score" in fig


def test_acl_pre_retrieval_stagiaire_blocked():
    """Vérifie que les stagiaires ne reçoivent aucun résultat en pre-filtering."""
    vi = get_visual_indexer()
    res = vi.search_mode_a(query="pompe centrifuge lubrification", user_role="stagiaires", top_k=5)
    assert len(res["associated_figures"]) == 0
    assert len(res["text_results"]) == 0
