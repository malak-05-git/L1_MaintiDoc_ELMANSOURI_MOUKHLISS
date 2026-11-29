"""
Tests unitaires pour le Serveur d'Outils MCP et la base GMAO SQLite.
"""

import pytest
from mcp_server import get_mcp_provider, get_gmao_db


def test_1_mcp_manifest_validity():
    provider = get_mcp_provider()
    manifest = provider.get_tools_manifest()
    assert len(manifest) >= 7
    names = [t["name"] for t in manifest]
    assert "search_documents" in names
    assert "get_document_metadata" in names
    assert "get_document_page" in names
    assert "search_maintenance_history" in names
    assert "get_equipment_information" in names
    assert "create_maintenance_ticket" in names
    assert "list_maintenance_tickets" in names


def test_2_gmao_database_seeding_and_history():
    db = get_gmao_db()
    history = db.get_equipment_history(limit=10)
    assert len(history) >= 4
    # Vérifier la présence de nos équipements cibles
    equipments = [h["equipment_id"] for h in history]
    assert any("SUMMIT" in eq for eq in equipments)
    assert any("TWINBUSCH" in eq for eq in equipments)


def test_3_mcp_get_document_page():
    provider = get_mcp_provider()
    page_data = provider.get_document_page("manuel_pompe_summit_2196", 15)
    assert "error" not in page_data
    assert page_data["page_number"] == 15
    assert page_data["char_count"] > 100
    assert "huile" in page_data["text"].lower() or "tableau" in page_data["text"].lower()


def test_4_mcp_equipment_information():
    provider = get_mcp_provider()
    info_pompe = provider.get_equipment_information("POMPE-SUMMIT-2196")
    assert "Summit Pump" in info_pompe["constructeur"]
    assert info_pompe["pages_manuels"] == 57

    info_comp = provider.get_equipment_information("COMP-TWINBUSCH-200")
    assert "Twin Busch" in info_comp["constructeur"]
    assert info_comp["pression_max"] == "10 bar"
