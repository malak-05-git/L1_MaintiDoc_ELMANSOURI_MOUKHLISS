# AUDIT TECHNIQUE INITIAL — PROJET MAINTiDOC

**Projet :** MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR — Groupe G4, Centre Orangers)  
**Date d'audit :** 22 Novembre 2026  
**Auditeur :** Équipe d'ingénierie senior IA, Big Data & Systèmes Agentiques  
**Version évaluée :** Post-Semaine 3 / RAG Multi-Documents Réels

---

## 1. Synthèse Exécutive de l'Audit

L'audit approfondi du repository démontre une base technique solide et opérationnelle :
- **40 documents synthétiques** et **2 véritables manuels industriels PDF complets** (Summit 2196 de 57 pages et Twin Busch TWKL-200 de 15 pages) sont présents et intégrés.
- **68 schémas techniques et figures haute résolution** ont été extraits des manuels réels.
- Le moteur vectoriel **Qdrant** local contient **268 points** indexés avec **FastEmbed multilingue** (384 dimensions).
- La suite de tests existante compte **60 tests unitaires et d'intégration réussis à 100% (60/60)** en 32.37 secondes.
- Une résilience multi-processus a été consolidée dans le connecteur Qdrant (`rag/vector_store.py`) pour permettre la coexistence sans verrouillage de Streamlit, FastAPI et Pytest.

Néanmoins, des opportunités d'amélioration majeures de niveau ingénieur 5ème année ont été identifiées :
1. **Recherche sémantique pure vs recherche hybride :** La recherche vectorielle dense seule peut être prise en défaut sur les références techniques exactes (codes d'alarmes, références de pièces détachées, désignations d'huiles normalisées comme ISO VG 68). L'introduction d'une recherche hybride (Dense Vector + BM25 Lexical avec fusion RRF) apportera un gain net de précision.
2. **IA Multimodale & exploitation des figures :** Les schémas extraits sont actuellement visualisables dans une galerie, mais ne sont pas automatiquement associés dynamiquement aux réponses textuelles quand la question le requiert (ex: localisation de vis de purge, bouchon de vidange).
3. **Orchestration Agentique :** Le système fonctionnait jusqu'ici en chaîne séquentielle RAG. Une orchestration multi-agents basée sur **LangGraph** avec 6 agents spécialisés et routage conditionnel est requise.
4. **Intégration MCP & GMAO :** Mise en place d'un serveur d'outils normalisé Model Context Protocol (MCP) et d'une base SQLite simulant un système GMAO (historique d'interventions, ordres de travail) avec garde-fou *Human-in-the-Loop*.
5. **Gestionnaire de tickets de maintenance :** Cycle de vie complet des propositions d'interventions (Brouillon -> En attente -> Validé/Rejeté) avec schéma Pydantic strict et approbation superviseur.
6. **Interface Streamlit :** Évolution vers une plateforme SaaS industrielle unifiée à 8 espaces de travail professionnels.

---

## 2. Matrice d'Audit des Composants

| Composant | État réel | Problèmes constatés | Améliorations prévues |
|---|---|---|---|
| **Corpus Documentaire** | **Opérationnel** (40 synthétiques + 2 manuels réels de 57p et 15p + 68 figures). | Corpus réel limité à deux équipements ; séparation des métadonnées constructeur vs synthétique. | Consolider le registre `data/processed/registry.json`, unifier les métadonnées pour recherche transverse et multi-documents. |
| **Ingestion PDF** | **Opérationnel** (PyMuPDF natif, OCR 300 DPI, extraction de figures PNG/JPEG). | Lenteur potentielle sur de très gros fichiers si l'OCR s'active inutilement ; fermeture des flux de fichiers. | Détection stricte des scans réels, extraction optimisée et conservation des métadonnées de page constructeur. |
| **Chunking** | **Opérationnel** (750 car. / chevauchement 100 car. + sanctuarisation alarmes). | Risque de tronquer des cellules de tableaux de lubrification ou de séparer un couple de serrage de son unité (N·m). | Chunking contextuel enrichi préservant l'intégrité des tableaux techniques, unités de mesure et consignes de sécurité. |
| **Embeddings** | **Opérationnel** (FastEmbed ONNX `paraphrase-multilingual-MiniLM-L12-v2`, 384 dim). | Modèle dense sensible au vocabulaire générique de maintenance sur des requêtes hors-domaine sans seuillage. | Conserver FastEmbed 384d (performant, CPU-friendly) et coupler avec BM25 pour former une recherche hybride équilibrée. |
| **Qdrant** | **Opérationnel** (Base locale `data/qdrant_db/`, collection `maintidoc_corpus`, 268 points). | Conflit de verrouillage SQLite/portalocker quand Streamlit et FastAPI tournent simultanément. | Résolu : Mécanisme de snapshot local isolé transparent en cas de verrouillage concurrent (haute disponibilité). |
| **Moteur RAG** | **Opérationnel** (`rag/technical_generator.py`, seuil 0.54, citations de pages). | Recherche purement dense ; difficulté sur les questions comparatives croisées entre deux manuels distincts. | Implémenter Hybrid Search (Vector + BM25 RRF) et un module de synthèse comparative multi-documents explicite. |
| **VLM & Vision** | **Opérationnel** (`vlm/vision_analyzer.py`, prompts YAML, 4 pupitres). | Déconnexion partielle entre les 68 figures extraites des manuels PDF et le moteur d'inférence visuelle. | Moteur multimodal liant question technique, identification de la figure correspondante, analyse et affichage conjoint. |
| **Sécurité ACL** | **Opérationnel** (Matrice 3 rôles : `techniciens_pompes`, `techniciens_compresseurs`, `responsables`). | Les nouveaux endpoints et futurs outils MCP doivent hériter rigoureusement du même contrôle d'accès pre-retrieval. | Propagation systématique du contexte utilisateur (rôle, permissions) dans LangGraph, MCP et FastAPI. |
| **FastAPI** | **Opérationnel** (`api/main.py` avec endpoints RAG, VLM et documents réels). | Manque d'endpoints REST pour l'orchestration LangGraph, la gestion des tickets et les outils MCP. | Ajout des endpoints `/rag/search`, `/rag/answer`, `/agents/run`, `/maintenance/tickets` avec validation Pydantic. |
| **Streamlit** | **Opérationnel** (`app.py`, 6 espaces de travail). | Manque les espaces dédiés aux agents LangGraph, à la GMAO SQLite, et à la gestion interactive des tickets. | Refonte en plateforme SaaS industrielle à 8 espaces de travail avec design dark moderne, graphiques et suivi agentique. |
| **Tests & Qualité** | **Opérationnel** (60/60 tests pytest réussis à 100 % en 32 s). | Absence de tests unitaires pour LangGraph, le serveur MCP, la recherche hybride et les tickets de maintenance. | Ajout de 4 nouvelles suites de tests couvrant LangGraph, MCP, la GMAO et la recherche hybride sans régression sur les 60 tests. |

---

## 3. Détail des Dépendances Logicielles et Environnement

- **Python :** 3.11.0 (Windows 64-bit)
- **Frameworks & Librairies clés :**
  - `langgraph` : 1.2.24 (installé et opérationnel)
  - `langchain-core` : 1.8.4 (installé et opérationnel)
  - `rank-bm25` : 0.2.2 (installé et opérationnel)
  - `qdrant-client` : 1.17.0
  - `fastembed` : 0.7.4
  - `pymupdf` (fitz) : 1.27.2
  - `fastapi` : 0.133.0
  - `uvicorn` : 0.41.0
  - `streamlit` : 1.54.0
  - `pydantic` : 2.14.2
  - `pytest` : 9.2.0

---

## 4. Feuille de Route d'Implémentation

1. **Phase 2 :** Consolidation du socle technique et résilience multi-processus.
2. **Phase 3 :** Moteur Hybrid Search (BM25 + Qdrant) et Comparateur Multi-Documents.
3. **Phase 4 :** Moteur Multimodal avancé liant questions, passages et figures extraites.
4. **Phase 5 :** Architecture Agentique LangGraph (6 agents spécialisés, StateGraph, routage dynamique).
5. **Phase 6 :** Serveur MCP & Base GMAO SQLite (historique d'interventions et ordres de travail simulés).
6. **Phase 7 :** Gestionnaire de Tickets de maintenance avec contrôle Human-in-the-Loop.
7. **Phase 8 :** Refonte de la plateforme Streamlit en 8 espaces industriels intégrés.
8. **Phase 9 :** Enrichissement des endpoints REST FastAPI.
9. **Phase 10 :** Banc de tests d'intégration complet et benchmark comparatif.
10. **Phase 11 :** Rédaction de la documentation académique et technique complète.
