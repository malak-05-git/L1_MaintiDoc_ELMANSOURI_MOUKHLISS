"""
Tests automatises de l'ingestion documentaire (PyMuPDF, OCR et Visuels).
Verifie les points 1, 2, 3, 4 du cahier des charges.
"""

import os
import pytest
from ingestion.extract_pdf import extract_pdf_pages
from ingestion.extract_ocr import run_ocr_on_pdf_page
from ingestion.pipeline import run_ingestion_pipeline

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_1_pdf_reading_and_2_text_extraction():
    """Points 1 & 2 : Lecture d'un PDF et extraction de texte native."""
    pdf_path = os.path.join(BASE_DIR, "corpus", "documents", "manuel_pompe_pc_01.pdf")
    pages = extract_pdf_pages(pdf_path, "manuel_pompe_pc_01")
    
    assert len(pages) == 3
    for p in pages:
        assert p["document_id"] == "manuel_pompe_pc_01"
        assert p["char_count"] > 100
        assert not p["is_empty"]
        assert "MAINTiDOC" in p["text"] or "POMPE-PC-01" in p["text"]


def test_3_scanned_document_handling():
    """Point 3 : Traitement d'un document scanne image-only."""
    scan_path = os.path.join(BASE_DIR, "corpus", "documents", "securite_energies_pc_100.pdf")
    pages = extract_pdf_pages(scan_path, "securite_energies_pc_100")
    
    assert len(pages) == 1
    assert pages[0]["is_scanned_candidate"] is True
    
    # Execution du module OCR (rendu 300 DPI + tentative Tesseract sans echec bloquant)
    ocr_out = os.path.join(BASE_DIR, "data", "extracted", "ocr_rendered")
    ocr_res = run_ocr_on_pdf_page(scan_path, 1, ocr_out)
    
    assert ocr_res["page"] == 1
    assert ocr_res["rendered_image_path"] is not None
    assert os.path.exists(ocr_res["rendered_image_path"])
    assert ocr_res["status"] in ["success", "tesseract_binary_not_found", "weak_extraction"]


def test_4_page_number_preservation():
    """Point 4 : Conservation stricte des numeros de pages (base 1)."""
    pdf_path = os.path.join(BASE_DIR, "corpus", "documents", "manuel_compresseur_ca_01.pdf")
    pages = extract_pdf_pages(pdf_path, "manuel_compresseur_ca_01")
    
    assert len(pages) == 3
    assert [p["page"] for p in pages] == [1, 2, 3]


def test_ingestion_pipeline_end_to_end():
    """Execution globale du pipeline d'ingestion."""
    summary = run_ingestion_pipeline(BASE_DIR)
    assert summary["status"] == "success"
    assert summary["documents_processed"] == 40
    assert summary["total_pages_extracted"] >= 50
    assert summary["visual_elements_cataloged"] >= 8
