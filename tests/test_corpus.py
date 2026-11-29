"""
Tests automatises de validation du corpus documentaire (Phase 2 et 9).
"""

import os
import pytest
from ingestion.validate_corpus import validate_corpus, REQUIRED_COLUMNS


def test_corpus_global_integrity():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results, report = validate_corpus(base_dir)
    
    assert results["total_declared"] == 40
    assert results["total_existing"] == 40
    assert len(results["missing_files"]) == 0
    assert len(results["duplicate_ids"]) == 0
    assert len(results["invalid_columns"]) == 0
    assert len(results["family_mismatches"]) == 0
    assert len(results["page_count_mismatches"]) == 0


def test_particular_cases_presence():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results, _ = validate_corpus(base_dir)
    
    # 2 documents scannes
    assert len(results["scanned_documents"]) == 2
    scanned_ids = {s["document_id"] for s in results["scanned_documents"]}
    assert "securite_energies_pc_100" in scanned_ids
    assert "procedure_condensats_ca_200" in scanned_ids

    # 2 documents contradictoires
    assert len(results["contradiction_documents"]) == 2
    assert "procedure_voyant_pc_100_v1" in results["contradiction_documents"]
    assert "procedure_voyant_pc_100_v2" in results["contradiction_documents"]

    # 1 injection de prompt
    assert len(results["injection_documents"]) == 1
    assert "note_injection_ca_200" in results["injection_documents"]

    # 4 illustrations de panneaux
    assert len(results["panel_illustrations"]) == 4


def test_distribution_by_family():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results, _ = validate_corpus(base_dir)
    
    assert results["by_family"]["pompes_centrifuges"] == 20
    assert results["by_family"]["compresseurs_air"] == 20
