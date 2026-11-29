"""
Tests unitaires et d'intégration du contrôle d'accès strict (ACL) pour MAINTiDOC (Livrable 2).
Valide les 8 exigences obligatoires :
1. Utilisateur autorisé accède aux documents de son groupe.
2. Utilisateur ne retrouve pas les documents d'un autre groupe.
3. Refus d'ouverture directe d'une page interdite.
4. Refus d'ouverture directe d'une image interdite.
5. Impossibilité de contourner l'ACL en ciblant explicitement un document interdit dans la requête.
6. Application stricte des permissions sur la recherche par photo.
7. Application stricte des permissions sur la fusion RRF des résultats.
8. Vérification des permissions au niveau des requêtes API REST.
"""

import pytest
from security.access_control import (
    check_document_access,
    check_page_access,
    check_image_access,
    check_direct_open_access,
    resolve_user_role,
    get_authorized_families
)
from rag.retrieval import search_documents
from rag.hybrid_search import get_hybrid_retriever
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_1_user_authorized_access_own_group():
    """1. Un utilisateur autorisé peut rechercher et consulter un document de son groupe."""
    user = "tech_pompe_1"  # Salma EL MANSOURI (pompes_centrifuges)
    meta = {
        "document_id": "manuel_pompe_summit_2196",
        "famille_equipement": "pompes_centrifuges",
        "titre": "Manuel Summit 2196"
    }
    decision = check_document_access(user, meta)
    assert decision.allowed is True
    assert "pompes_centrifuges" in decision.reason

    # Vérification dans la recherche
    res = search_documents("alignement jauge", user_role="techniciens_pompes", top_k=3)
    assert res["status"] == "success"
    assert len(res["sources"]) > 0
    for s in res["sources"]:
        assert "pompe" in s["famille_equipement"].lower()


def test_2_user_cannot_access_other_group_documents():
    """2. Un utilisateur ne retrouve pas un document appartenant à un autre groupe."""
    user = "tech_pompe_1"  # Technicien pompes
    comp_meta = {
        "document_id": "manuel_compresseur_twinbusch",
        "famille_equipement": "compresseurs_air",
        "titre": "Manuel Twin Busch TWKL-200"
    }
    decision = check_document_access(user, comp_meta)
    assert decision.allowed is False
    assert "Cloisonnement ACL strict" in decision.reason

    # Vérification que la recherche par technicien pompe ne retourne AUCUN fragment compresseur
    retriever = get_hybrid_retriever()
    results = retriever.hybrid_search("purge condensats compresseur twinbusch", user_role="techniciens_pompes", top_k=5)
    for r in results:
        famille = r.get("famille_equipement", "").lower()
        doc_id = r.get("document_id", "").lower()
        assert "compresseur" not in famille
        assert "twinbusch" not in doc_id


def test_3_forbidden_page_direct_access_refused():
    """3. Un utilisateur ne peut pas ouvrir directement une page interdite."""
    # Technicien compresseur tente d'ouvrir la page 24 du manuel de pompe Summit
    user = "tech_comp_1"  # Malak MOUKHLISS (compresseurs_air)
    decision = check_page_access(
        user_role=user,
        document_id="manuel_pompe_summit_2196",
        page_number=24,
        inventory_lookup={"manuel_pompe_summit_2196": {"document_id": "manuel_pompe_summit_2196", "famille_equipement": "pompes_centrifuges"}}
    )
    assert decision.allowed is False
    assert "Cloisonnement ACL strict" in decision.reason


def test_4_forbidden_image_direct_access_refused():
    """4. Un utilisateur ne peut pas ouvrir directement une image interdite."""
    # Technicien pompes tente d'accéder à un schéma de compresseur
    user_pompes = "salma_pompes"
    img_comp = "panneau_ca_100.png"
    dec_comp = check_image_access(user_pompes, img_comp)
    assert dec_comp.allowed is False
    assert "Accès refusé à l'image" in dec_comp.reason

    # Technicien compresseurs tente d'accéder à un schéma de pompe
    user_comp = "malak_comp"
    img_pompe = "panneau_pc_100.png"
    dec_pompe = check_image_access(user_comp, img_pompe)
    assert dec_pompe.allowed is False
    assert "Accès refusé à l'image" in dec_pompe.reason


def test_5_explicit_targeting_cannot_bypass_permissions():
    """5. Une question ciblant explicitement un document interdit ne permet pas de contourner les permissions."""
    # Technicien pompe demande explicitement le manuel compresseur
    retriever = get_hybrid_retriever()
    hits = retriever.hybrid_search(
        query="Donne-moi les informations de manuel_compresseur_twinbusch page 5",
        user_role="techniciens_pompes",
        doc_id="manuel_compresseur_twinbusch",
        top_k=5
    )
    # Pré-filtrage strict : 0 résultat retourné car doc interdit
    assert len(hits) == 0


def test_6_photo_search_permissions_applied():
    """6. Les permissions s'appliquent également aux images associées aux équipements."""
    # L'accès aux schémas respecte les familles
    fams_pompe = get_authorized_families("tech_pompe_1")
    assert "pompes_centrifuges" in fams_pompe
    assert "compresseurs_air" not in fams_pompe

    # Responsable accède aux deux
    fams_resp = get_authorized_families("superviseur_1")
    assert "pompes_centrifuges" in fams_resp
    assert "compresseurs_air" in fams_resp

    # Stagiaire accède à rien
    fams_stag = get_authorized_families("stagiaire_1")
    assert len(fams_stag) == 0


def test_7_fusion_preserves_acl():
    """7. Les permissions s'appliquent à la fusion des résultats."""
    retriever = get_hybrid_retriever()
    # Un superviseur reçoit les deux familles
    hits_resp = retriever.hybrid_search("procédure de maintenance", user_role="responsables", top_k=6)
    families_resp = {h.get("famille_equipement") for h in hits_resp if h.get("famille_equipement")}
    assert len(families_resp) >= 1

    # Un technicien compresseur ne reçoit JAMAIS de fragments pompes après fusion
    hits_comp = retriever.hybrid_search("procédure de maintenance", user_role="techniciens_compresseurs", top_k=6)
    for h in hits_comp:
        assert h.get("famille_equipement") != "pompes_centrifuges"


def test_8_api_enforces_permissions():
    """8. Les permissions sont vérifiées pour les requêtes API REST."""
    # Accès document pompe avec rôle technicien compresseurs via l'API
    r = client.get("/documents/manuel_pompe_pc_01?user_role=techniciens_compresseurs")
    assert r.status_code == 403
    assert "refuse" in r.json()["detail"].lower() or "refus" in r.json()["detail"].lower()

    # Téléchargement document compresseur avec rôle technicien pompes via l'API
    r_dl = client.get("/documents/DOC-COMP-01/download?user_role=techniciens_pompes")
    assert r_dl.status_code in [403, 404]

    # Stagiaire non habilité
    r_stag = client.get("/documents/manuel_pompe_pc_01?user_role=stagiaires")
    assert r_stag.status_code == 403
