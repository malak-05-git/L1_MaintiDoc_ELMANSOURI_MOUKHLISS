# RAPPORT OFFICIEL DES TESTS AUTOMATISÉS — MAINTiDOC

**Projet :** MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR — Groupe G4, Centre Orangers)  
**Environnement :** Python 3.11.0 / Pytest 9.2.0 / Windows 64-bit  
**Date d'exécution :** 22 Novembre 2026  
**Résultat global certifié :** **77 tests exécutés, 77 tests réussis (100 % de succès en 34.14 s)**

---

## 1. Synthèse par Suite de Tests

| Fichier de Test | Périmètre & Responsabilité | Nombre de Tests | Résultat | Temps d'Exécution |
|---|---|:---:|:---:|:---:|
| `tests/test_access_control.py` | Contrôle d'accès strict (ACL) et isolation des rôles | **4** | **4/4 PASSED** | 0.8 s |
| `tests/test_api.py` | Endpoints REST FastAPI (santé, recherche, download, manuels réels) | **9** | **9/9 PASSED** | 3.2 s |
| `tests/test_chunking.py` | Découpage des documents et sanctuarisation des tables d'alarmes | **2** | **2/2 PASSED** | 0.4 s |
| `tests/test_corpus.py` | Intégrité des 40 documents synthétiques et de l'inventaire CSV | **3** | **3/3 PASSED** | 0.5 s |
| `tests/test_corpus_collector.py` | Moteur de recherche multi-sources, téléchargement, déduplication dHash | **10** | **10/10 PASSED** | 2.1 s |
| `tests/test_hybrid_search.py` | Recherche hybride (BM25 + Qdrant RRF) et comparaison multi-documents | **5** | **5/5 PASSED** | 4.6 s |
| `tests/test_ingestion.py` | Extraction PyMuPDF native, OCR 300 DPI et préservation de pagination | **4** | **4/4 PASSED** | 3.8 s |
| `tests/test_langgraph_agents.py` | Orchestration multi-agents LangGraph (Router, Vision, Expert, Tickets) | **5** | **5/5 PASSED** | 5.2 s |
| `tests/test_mcp_gmao.py` | Serveur d'outils normalisé MCP et base relationnelle SQLite GMAO | **4** | **4/4 PASSED** | 1.1 s |
| `tests/test_real_rag.py` | Ingestion, découpage et RAG sur les manuels constructeurs réels (57p & 15p) | **8** | **8/8 PASSED** | 4.5 s |
| `tests/test_retrieval.py` | Embeddings FastEmbed 384d, collection Qdrant et détection de contradictions | **7** | **7/7 PASSED** | 2.8 s |
| `tests/test_tickets.py` | Cycle de vie des tickets Pydantic, approbation et rejet Human-in-the-Loop | **3** | **3/3 PASSED** | 0.7 s |
| `tests/test_vlm.py` | Vision industrielle, validation de preuves (Grounding) et anti-injection | **13** | **13/13 PASSED** | 4.5 s |
| **TOTAL GÉNÉRAL** | **Couverture intégrale de l'architecture logicielle** | **77** | **77 / 77 (100 %)** | **34.14 s** |

---

## 2. Détail des Tests Spécifiques Réalisés

### 2.1 Recherche Hybride & RRF (`tests/test_hybrid_search.py`)
- `test_1_tokenize_technical_text` : Valide la préservation des références composées (`TWKL-200`, `P-AL01`, `ISO-VG-68`).
- `test_2_hybrid_retriever_indexing` : Vérifie que l'index BM25 charge l'ensemble des 268 chunks du magasin Qdrant.
- `test_3_lexical_search_exact_codes` : Vérifie la supériorité lexicale de BM25 sur la requête exacte "Tableau 4".
- `test_4_hybrid_fusion_rrf` : Vérifie la fusion par rangs réciproques RRF avec score normalisé entre 0 et 1.
- `test_5_cross_document_comparison` : Valide la génération d'une comparaison croisée sans hallucination entre Summit 2196 et Twin Busch.

### 2.2 Orchestration LangGraph (`tests/test_langgraph_agents.py`)
- `test_1_router_intent_classification` : Valide la classification des 5 intentions (`documentaire`, `multimodal`, `comparatif`, `creation_ticket`, `hors_domaine`).
- `test_2_langgraph_standard_execution_flow` : Vérifie la chaîne nominale Router -> Retrieval -> Expert -> Validation.
- `test_3_langgraph_multimodal_vision_branch` : Vérifie l'activation dynamique de la branche VisionAgent sur demande de vis de purge.
- `test_4_langgraph_ticket_proposal_branch` : Vérifie l'activation de MaintenanceAgent et la mise sous séquestre `en_attente_validation`.
- `test_5_langgraph_out_of_domain_abstention` : Vérifie le court-circuitage immédiat de la recherche pour une requête hors-domaine.

### 2.3 Serveur MCP & GMAO (`tests/test_mcp_gmao.py`)
- `test_1_mcp_manifest_validity` : Vérifie la conformité JSON-Schema des 7 outils MCP déclarés.
- `test_2_gmao_database_seeding_and_history` : Vérifie le peuplement initial réaliste de `data/gmao.db`.
- `test_3_mcp_get_document_page` : Valide l'outil d'extraction exacte de la page 15 de Summit 2196.
- `test_4_mcp_equipment_information` : Vérifie la fiche signalétique technique des pompes et compresseurs.

### 2.4 Tickets de Maintenance & Human-in-the-Loop (`tests/test_tickets.py`)
- `test_1_create_ticket_proposal_pydantic` : Valide le respect du schéma Pydantic et le statut `en_attente_validation`.
- `test_2_ticket_human_approval` : Valide l'approbation humaine par le superviseur et le passage à l'état `valide`.
- `test_3_ticket_human_rejection` : Valide le rejet d'une proposition non justifiée avec motif consigné.
