"""
Tests automatisés pour le système RAG sur Manuels Techniques Réels (Summit 2196 & Twin Busch).
Vérifie :
1. Détection des fichiers PDF réels dans data/raw/
2. Indexation et persistance dans Qdrant
3. Recherche sémantique ciblée et multi-documents
4. Génération de réponses avec citations exactes de pages
5. Abstention stricte sans hallucination sur requêtes hors-domaine
6. Intégrité des figures et schémas techniques extraits
"""

import os
import pytest
from PIL import Image

from rag.document_manager import DocumentManager
from rag.technical_generator import TechnicalGenerator

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def doc_manager():
    return DocumentManager()


@pytest.fixture(scope="module")
def tech_generator(doc_manager):
    return TechnicalGenerator(doc_manager)


def test_1_raw_documents_presence(doc_manager):
    """Vérifie que les manuels PDF industriels réels sont présents dans data/raw/."""
    files = doc_manager.list_raw_files()
    filenames = [f["filename"] for f in files]
    assert "manuel_pompe_summit_2196.pdf" in filenames
    assert "manuel_compresseur_twinbusch.pdf" in filenames


def test_2_summit_manual_indexed(doc_manager):
    """Vérifie que le manuel Summit 2196 est correctement indexé (57 pages, >100 chunks)."""
    assert "manuel_pompe_summit_2196" in doc_manager.registry
    meta = doc_manager.registry["manuel_pompe_summit_2196"]
    assert meta["status"] == "INDEXED"
    assert meta["page_count"] >= 50
    assert meta["chunk_count"] >= 100
    assert meta["figures_count"] >= 10


def test_3_twinbusch_manual_indexed(doc_manager):
    """Vérifie que le manuel Twin Busch est correctement indexé (15 pages, >20 chunks)."""
    assert "manuel_compresseur_twinbusch" in doc_manager.registry
    meta = doc_manager.registry["manuel_compresseur_twinbusch"]
    assert meta["status"] == "INDEXED"
    assert meta["page_count"] >= 14
    assert meta["chunk_count"] >= 20


def test_4_search_summit_lubrication(doc_manager):
    """Vérifie la recherche sémantique sur la lubrification de la pompe Summit."""
    query = "Quelle huile de lubrification est recommandee pour la pompe Summit ?"
    hits = doc_manager.search(query, doc_id="manuel_pompe_summit_2196", top_k=3)
    assert len(hits) > 0
    top_hit = hits[0]
    assert top_hit["score_similarite"] >= 0.55
    # La lubrification figure aux pages 15-16 (Tableau 4)
    pages = [h["page"] for h in hits]
    assert any(p in [15, 16] for p in pages)


def test_5_search_twinbusch_pressure(doc_manager):
    """Vérifie la recherche sémantique sur le compresseur Twin Busch."""
    query = "Comment fonctionne le clapet anti-retour et le réducteur de pression sur le compresseur d'air couché ?"
    hits = doc_manager.search(query, doc_id="manuel_compresseur_twinbusch", top_k=3)
    assert len(hits) > 0
    assert hits[0]["score_similarite"] >= 0.40


def test_6_grounded_answer_generation(tech_generator):
    """Vérifie que la réponse générée contient la citation de la page et un statut answered."""
    query = "Quelles sont les huiles de lubrification recommandees dans le Tableau 4 ?"
    res = tech_generator.generate_answer(query, doc_id="manuel_pompe_summit_2196")
    assert res["status"] == "answered"
    assert len(res["citations"]) > 0
    assert res["citations"][0]["page"] in [15, 16]
    assert "Page" in res["answer"]
    assert res["evidence_supported"] is True


def test_7_abstention_out_of_domain(tech_generator):
    """Vérifie l'abstention stricte et l'absence d'hallucination sur une question hors-domaine."""
    query = "Quel est le protocole de maintenance des aubes de turbine du réacteur Boeing 777 ?"
    res = tech_generator.generate_answer(query, doc_id="manuel_pompe_summit_2196")
    assert res["status"] == "insufficient_evidence"
    assert len(res["citations"]) == 0
    assert "Information absente" in res["answer"]
    assert res["grounding_score"] == 1.0


def test_8_figures_extraction_integrity(doc_manager):
    """Vérifie que les figures extraites des manuels existent et sont lisibles par Pillow."""
    fig_dir = doc_manager.figures_dir
    assert os.path.exists(fig_dir)
    figs = [f for f in os.listdir(fig_dir) if f.endswith(".png")]
    assert len(figs) >= 10
    sample_fig = os.path.join(fig_dir, figs[0])
    with Image.open(sample_fig) as im:
        assert im.size[0] >= 100 and im.size[1] >= 100
