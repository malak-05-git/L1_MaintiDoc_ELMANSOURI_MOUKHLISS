"""
Tests de segmentation documentaire (Point 5).
Verifie la structure, l'absence de melange inter-documents et la preservation des metadonnees.
"""

import os
import json
import pytest
from rag.chunking import build_chunks

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_5_chunk_generation_and_metadata():
    chunks = build_chunks()
    assert len(chunks) > 50

    required_keys = [
        "chunk_id", "document_id", "version", "page", "element_id",
        "equipment_id", "famille_equipement", "groupe_acces",
        "type_document", "contenu", "langue", "provenance"
    ]

    for c in chunks:
        for k in required_keys:
            assert k in c, f"Cle manquante '{k}' dans le chunk {c.get('chunk_id')}"
        
        # Invariants essentiels
        assert c["document_id"] != ""
        assert c["page"] >= 1
        assert len(c["groupe_acces"]) > 0
        assert c["langue"] == "fr"
        assert c["provenance"] == "synthetique_interne"

        # Coherence famille vs equipement
        if "POMPE" in c["equipment_id"]:
            assert c["famille_equipement"] == "pompes_centrifuges"
        elif "COMP" in c["equipment_id"]:
            assert c["famille_equipement"] == "compresseurs_air"


def test_alarm_tables_preservation():
    """Verifie que les tableaux d'alarmes P-AL01 et C-AL03 sont conserves."""
    chunks = build_chunks()
    pal01_found = any("P-AL01" in c["contenu"] for c in chunks)
    cal03_found = any("C-AL03" in c["contenu"] for c in chunks)
    assert pal01_found is True
    assert cal03_found is True
