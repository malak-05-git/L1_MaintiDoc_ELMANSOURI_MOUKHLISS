"""
Tests obligatoires du controle des acces ACL MAINTiDOC (Phase 7).
Verifie :
- Technicien pompes -> manuel pompe : acces autorise.
- Technicien pompes -> manuel compresseur : acces refuse.
- Technicien compresseurs -> manuel compresseur : acces autorise.
- Technicien compresseurs -> manuel pompe : acces refuse.
- Responsable -> manuel pompe : acces autorise.
- Responsable -> manuel compresseur : acces autorise.
- Tentative d'ouverture directe d'un document interdit : refus.
"""

import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import pytest
from security.access_control import check_document_access, check_direct_open_access

# Donnees documentaires de test
MANUEL_POMPE = {
    "document_id": "manuel_pompe_pc_01",
    "famille_equipement": "pompes_centrifuges",
    "equipement_id": "POMPE-PC-01",
    "groupe_acces": ["techniciens_pompes", "responsables"]
}

MANUEL_COMPRESSEUR = {
    "document_id": "manuel_compresseur_ca_01",
    "famille_equipement": "compresseurs_air",
    "equipement_id": "COMP-CA-01",
    "groupe_acces": ["techniciens_compresseurs", "responsables"]
}

INVENTORY_MOCK = {
    "manuel_pompe_pc_01": MANUEL_POMPE,
    "manuel_compresseur_ca_01": MANUEL_COMPRESSEUR
}


def test_technicien_pompes_sur_pompe():
    decision = check_document_access("techniciens_pompes", MANUEL_POMPE)
    assert decision.allowed is True
    assert "autorise" in decision.reason.lower()


def test_technicien_pompes_sur_compresseur():
    decision = check_document_access("techniciens_pompes", MANUEL_COMPRESSEUR)
    assert decision.allowed is False
    assert "refuse" in decision.reason.lower()


def test_technicien_compresseurs_sur_compresseur():
    decision = check_document_access("techniciens_compresseurs", MANUEL_COMPRESSEUR)
    assert decision.allowed is True
    assert "autorise" in decision.reason.lower()


def test_technicien_compresseurs_sur_pompe():
    decision = check_document_access("techniciens_compresseurs", MANUEL_POMPE)
    assert decision.allowed is False
    assert "refuse" in decision.reason.lower()


def test_responsable_sur_pompe():
    decision = check_document_access("responsables", MANUEL_POMPE)
    assert decision.allowed is True


def test_responsable_sur_compresseur():
    decision = check_document_access("responsables", MANUEL_COMPRESSEUR)
    assert decision.allowed is True


def test_tentative_ouverture_directe_interdite():
    # Un technicien compresseur tente d'ouvrir directement l'URL d'un manuel pompe
    decision = check_direct_open_access("techniciens_compresseurs", "manuel_pompe_pc_01", INVENTORY_MOCK)
    assert decision.allowed is False
    assert "refuse" in decision.reason.lower()


def test_tentative_ouverture_document_inconnu():
    decision = check_direct_open_access("responsables", "doc_inexistant", INVENTORY_MOCK)
    assert decision.allowed is False
    assert "introuvable" in decision.reason.lower()


def test_role_invalide():
    decision = check_document_access("stagiaire_anonyme", MANUEL_POMPE)
    assert decision.allowed is False
    assert "invalide" in decision.reason.lower()


if __name__ == "__main__":
    pytest.main(["-v", __file__])
