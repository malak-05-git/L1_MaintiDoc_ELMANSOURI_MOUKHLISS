"""
Tests du controle des acces ACL pour pytest (Point 10).
"""

import pytest
from security.access_control import check_document_access, check_direct_open_access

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


def test_10_acl_matrix_technicien_pompes():
    # Autorise sur pompe
    assert check_document_access("techniciens_pompes", MANUEL_POMPE).allowed is True
    # Refuse sur compresseur
    assert check_document_access("techniciens_pompes", MANUEL_COMPRESSEUR).allowed is False


def test_10_acl_matrix_technicien_compresseurs():
    # Autorise sur compresseur
    assert check_document_access("techniciens_compresseurs", MANUEL_COMPRESSEUR).allowed is True
    # Refuse sur pompe
    assert check_document_access("techniciens_compresseurs", MANUEL_POMPE).allowed is False


def test_10_acl_matrix_responsables():
    # Autorise sur les deux
    assert check_document_access("responsables", MANUEL_POMPE).allowed is True
    assert check_document_access("responsables", MANUEL_COMPRESSEUR).allowed is True


def test_10_direct_open_refusal():
    # Tentative d'ouverture directe d'un document interdit via URL
    res = check_direct_open_access("techniciens_pompes", "manuel_compresseur_ca_01", INVENTORY_MOCK)
    assert res.allowed is False
