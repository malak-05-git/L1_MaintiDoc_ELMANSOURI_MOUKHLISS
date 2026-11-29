"""
Tests unitaires pour la Recherche Hybride (BM25 + Dense Qdrant + RRF) et la Comparaison Multi-Documents.
"""

import pytest
from rag.hybrid_search import tokenize_technical_text, get_hybrid_retriever, HybridRetriever
from rag.technical_generator import TechnicalGenerator


def test_1_tokenize_technical_text():
    text = "Remplacement clapet TWKL-200, alarme P-AL01, couple 45 N.m sous 10 bar."
    tokens = tokenize_technical_text(text)
    assert "twkl-200" in tokens or "twkl" in tokens
    assert "p-al01" in tokens or "pal01" in tokens or "al01" in tokens
    assert len(tokens) >= 5


def test_2_hybrid_retriever_indexing():
    retriever = get_hybrid_retriever()
    assert retriever.corpus_chunks is not None
    assert len(retriever.corpus_chunks) >= 200
    assert retriever.bm25 is not None


def test_3_lexical_search_exact_codes():
    retriever = get_hybrid_retriever()
    # Recherche du code d'alarme ou référence exacte
    results = retriever.search_lexical("Tableau 4", top_k=5)
    assert len(results) > 0
    # Le premier résultat doit avoir un score BM25 positif
    assert results[0]["score_bm25_raw"] > 0.0


def test_4_hybrid_fusion_rrf():
    retriever = get_hybrid_retriever()
    results = retriever.hybrid_search("Quelles sont les huiles recommandées dans le Tableau 4 ?", top_k=3)
    assert len(results) > 0
    top = results[0]
    assert "score_hybride" in top
    assert top["score_hybride"] > 0.5
    # La page 15 de Summit contient le tableau 4
    pages = [r.get("page") for r in results]
    assert 15 in pages or 16 in pages


def test_5_cross_document_comparison():
    gen = TechnicalGenerator()
    ans = gen.generate_answer("Compare la maintenance de la pompe Summit et du compresseur Twin Busch")
    assert ans["status"] == "answered"
    assert ans.get("is_comparative") is True
    assert len(ans.get("citations", [])) >= 2
    assert "Summit 2196" in ans["answer"]
    assert "Twin Busch" in ans["answer"]
