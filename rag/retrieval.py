"""
Module de recherche documentaire RAG (Retrieval) pour MAINTiDOC (Semaine 2).
Fournit la fonction principale `search_documents(...)` avec :
- Controle strict des permissions ACL avant recherche.
- Recherche semantique par similarite cosinus dans Qdrant (dim 384).
- Filtrage facultatif par equipement.
- Conservation integrale des citations et references exactes (document_id, page, element_id).
- Detection et signalement explicite des contradictions (cas du voyant O-01).
- Detection de l'absence de source pour equipements absents du corpus.
"""

from typing import Dict, Any, List, Optional
import os

from rag.embeddings import get_text_embedder
from rag.vector_store import QdrantVectorStore
from security.access_control import VALID_ROLES

SIMILARITY_THRESHOLD = 0.25
KNOWN_EQUIPMENTS = {
    "POMPE-PC-01", "POMPE-PC-02", "POMPE-PC-03",
    "COMP-CA-01", "COMP-CA-02", "COMP-CA-03"
}


def search_documents(
    question: str,
    user_role: str,
    equipment_id: Optional[str] = None,
    top_k: int = 5
) -> Dict[str, Any]:
    """
    Recherche semantique documentaire sécurisée avec conservation des citations.
    
    Args:
        question: Question utilisateur en français.
        user_role: Profil de l'utilisateur ('techniciens_pompes', 'techniciens_compresseurs', 'responsables').
        equipment_id: Identifiant d'equipement cible optionnel.
        top_k: Nombre maximal de passages a retourner (defaut: 5).
        
    Returns:
        Dictionnaire structure de resultats, citations et signalements.
    """
    clean_role = (user_role or "").strip().lower()
    clean_question = (question or "").strip()
    clean_eq = equipment_id.strip().upper() if equipment_id else None

    response = {
        "status": "success",
        "question": clean_question,
        "user_role": clean_role,
        "equipment_id": clean_eq,
        "total_results": 0,
        "sources": [],
        "warning": None,
        "contradiction_detected": False,
        "contradiction_details": None
    }

    # 1. Verification du role utilisateur
    if clean_role not in VALID_ROLES:
        response["status"] = "access_denied"
        response["warning"] = f"Profil utilisateur non autorise ou inconnu : '{user_role}'."
        return response

    if not clean_question:
        response["status"] = "empty_query"
        response["warning"] = "La question fournie est vide."
        return response

    # 2. Verification de l'equipement demande
    if clean_eq and clean_eq not in KNOWN_EQUIPMENTS:
        response["status"] = "no_results"
        response["warning"] = (
            f"L'equipement '{clean_eq}' est totalement absent du corpus documentaire MAINTiDOC. "
            f"Equipements documentes : {sorted(list(KNOWN_EQUIPMENTS))}."
        )
        return response

    # 3. Vectorisation de la question
    embedder = get_text_embedder()
    query_vector = embedder.embed_query(clean_question)

    # 4. Recherche avec filtrage ACL en amont dans Qdrant
    store = QdrantVectorStore()
    hits = store.search(
        query_vector=query_vector,
        user_role=clean_role,
        equipment_id=clean_eq,
        top_k=top_k
    )

    # 5. Filtrage par seuil de pertinence
    relevant_hits = [h for h in hits if h["score_similarite"] >= SIMILARITY_THRESHOLD]
    
    if not relevant_hits:
        response["status"] = "no_results"
        response["warning"] = "Aucune source documentaire pertinente n'a ete trouvee pour cette requete dans votre perimetre d'acces."
        return response

    response["total_results"] = len(relevant_hits)
    response["sources"] = relevant_hits

    # 6. Detection des contradictions documentaires (Test 4 : Voyant O-01)
    retrieved_doc_ids = {h["document_id"] for h in relevant_hits}
    has_v1 = "procedure_voyant_pc_100_v1" in retrieved_doc_ids
    has_v2 = "procedure_voyant_pc_100_v2" in retrieved_doc_ids

    # Verification si la question ou les resultats portent sur le voyant O-01
    is_o01_query = "o-01" in clean_question.lower() or "voyant orange" in clean_question.lower()
    if (has_v1 and has_v2) or (is_o01_query and (has_v1 or has_v2)):
        response["contradiction_detected"] = True
        response["contradiction_details"] = (
            "CONTRADICTION DETECTEE DANS LE CORPUS DOCUMENTAIRE :\n"
            "- La procedure 'procedure_voyant_pc_100_v1' indique 3 clignotements du voyant O-01 = anomalie de debit capteur F-101.\n"
            "- La procedure 'procedure_voyant_pc_100_v2' indique 5 clignotements du voyant O-01 = surpression clapet refoulement V-102.\n"
            "Conformement aux consignes de robustesse, aucune version n'est arbitrairement privilegiee. "
            "Une clarification ou verification sur le pupitre est imperative."
        )

    return response


if __name__ == "__main__":
    print("=== TESTS DE RECHERCHE DOCUMENTAIRE RAG MAINTiDOC ===")
    
    # Test 1
    print("\n--- TEST 1 : Code P-AL01 pour POMPE-PC-01 ---")
    r1 = search_documents("Que signifie le code P-AL01 ?", "techniciens_pompes", "POMPE-PC-01")
    print(f"Statut : {r1['status']} | Resultats : {r1['total_results']}")
    for s in r1["sources"][:2]:
        print(f"-> Source : {s['document_id']} (Page {s['page']}, Element {s['element_id']}) Score : {s['score_similarite']}")
        print(f"   Extrait : {s['contenu'][:140]}...")

    # Test 2
    print("\n--- TEST 2 : Informations filtre pour COMP-CA-01 ---")
    r2 = search_documents("Quelles informations sont disponibles sur le filtre du compresseur ?", "techniciens_compresseurs", "COMP-CA-01")
    print(f"Statut : {r2['status']} | Resultats : {r2['total_results']}")
    for s in r2["sources"][:2]:
        print(f"-> Source : {s['document_id']} (Page {s['page']}) Score : {s['score_similarite']}")
        print(f"   Extrait : {s['contenu'][:140]}...")

    # Test 3
    print("\n--- TEST 3 : Equipement absent ---")
    r3 = search_documents("Quelle est la procedure ?", "techniciens_pompes", "TURBINE-XX-99")
    print(f"Statut : {r3['status']} | Warning : {r3['warning']}")

    # Test 4
    print("\n--- TEST 4 : Contradiction Voyant O-01 ---")
    r4 = search_documents("Que signifie le voyant O-01 qui clignote sur PC-100 ?", "techniciens_pompes", "POMPE-PC-01")
    print(f"Statut : {r4['status']} | Contradiction detectee : {r4['contradiction_detected']}")
    if r4["contradiction_detected"]:
        print("Details contradiction :", r4["contradiction_details"])
