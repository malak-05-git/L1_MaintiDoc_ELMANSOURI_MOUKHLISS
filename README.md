# MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com/)
[![Qdrant](https://img.shields.io/badge/Qdrant-2%20Collections%20(Text%20%2B%20Visual)-red.svg)](https://qdrant.tech/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI%20Industrial%20Platform-red.svg)](https://streamlit.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-blue.svg)](docker-compose.yml)
[![Pytest](https://img.shields.io/badge/Pytest-107%2F107%20Passed-brightgreen.svg)](https://pytest.org/)

---

## 1. Contexte Académique et Présentation du Projet

**Projet intégrateur d'IA générative multimodale**  
**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI — Centre Orangers)  
**Promotion :** 5IIR — Groupe G4  
**Auteurs :** **Salma EL MANSOURI & Malak MOUKHLISS**  
**Encadrant :** Professeur / Responsable de module  
**Date :** Novembre 2026  

### Objectif général
**MAINTiDOC** est un assistant documentaire pédagogique destiné aux techniciens et responsables de maintenance industrielle sur deux familles d'équipements :
1. **Pompes centrifuges :** POMPE-PC-01, POMPE-PC-02, POMPE-PC-03.
2. **Compresseurs d'air :** COMP-CA-01, COMP-CA-02, COMP-CA-03.

Le système permet de :
- Poser des questions en langage naturel en français sur la documentation technique.
- Consulter des manuels, procédures, fiches de sécurité, schémas techniques et tableaux d'alarmes.
- Obtenir des réponses formellement sourcées et traçables avec citation de la **page d'origine**.
- Appliquer un contrôle d'accès strict (**ACL**) avant la recherche vectorielle et lors de l'ouverture directe des fichiers.
- Détecter les contradictions documentaires et résister aux attaques par injection de prompt.
- Enrichir de manière contrôlée le corpus via un module de collecte automatisé multi-sources (`corpus_collector`).

> [!WARNING]
> MAINTiDOC est une aide documentaire pédagogique. Il ne pilote aucune machine et ne produit aucun diagnostic industriel garanti.

---

## 2. Livrable 2 : RAG Multimodal & Contrôle d'Accès (Novembre 2026)

Le **Livrable 2** concrétise l'infrastructure de recherche d'information multimodale avancée et de sécurisation documentaire :

### 2.1 Les 3 Modes de Recherche Opérationnels
1. **Mode A — Recherche Texte Seul :** Recherche hybride combinant la recherche sémantique dense (**Qdrant**, dimension 384) et lexicale (**BM25 Okapi**) avec fusion par rangs réciproques (**RRF**, $k=60$). Restitue les fragments textuels et les schémas techniques associés aux pages trouvées.
2. **Mode B — Recherche Conjointe Texte + Photo :** L'opérateur formule une question et fournit une photo d'atelier (panneau de contrôle ou schéma). Le moteur extrait le texte visible via **RapidOCR**, calcule la similarité visuelle et textuelle, et fusionne les résultats via RRF.
3. **Mode C — Recherche par Photo Seule (Similarité Visuelle) :** L'opérateur fournit uniquement une image. Le système extrait les invariants géométriques, contours et inscriptions OCR pour retrouver immédiatement le schéma d'origine dans le manuel constructeur, son numéro de page physique en base 1 et les consignes de maintenance associées.

### 2.2 Contrôle d'Accès Pré-Recherche Strict (Pre-Search ACL)
- Matrice déclarative centralisée dans [`config/utilisateurs.yaml`](config/utilisateurs.yaml) associant les profils (`techniciens_pompes`, `techniciens_compresseurs`, `responsables`, `stagiaires`) à leurs familles autorisées (`pompes_centrifuges`, `compresseurs_air`).
- Les filtres sont injectés directement dans le graphe HNSW de Qdrant avant exécution vectorielle.
- Taux de fuite d'information : **0,0%** (vérifié par test unitaire automatisé).

### 2.3 Banc d'Essai et Résultats Expérimentaux (20 Questions de Test)
Évaluation formelle sur le banc standardisé [`eval/questions_test.csv`](eval/questions_test.csv) comparant la recherche dense seule (Configuration 1) à MAINTiDOC L2 (Configuration 2) :
- **Recall@5 :** passe de **40,0%** à **50,0%** (gain relatif de **+25,0%**).
- **MRR@10 (Mean Reciprocal Rank) :** passe de **0,247** à **0,422** (gain relatif spectaculaire de **+70,9%**).
- **Questions Multimodales (Modes B & C) :** de 22,2% à **100,0%** de résolution.

---

## 3. Architecture Globale du Projet

```text
L1_MaintiDoc_ELMANSOURI_MOUKHLISS/
├── agents/                             # Orchestration Multi-Agents LangGraph (Semaine 4)
│   ├── __init__.py
│   ├── state.py                        # État partagé MaintiDocState (TypedDict)
│   ├── router_agent.py                 # Agent 1 : Qualification d'intention et routage
│   ├── retrieval_agent.py              # Agent 2 : Recherche hybride Dense + BM25 et filtrage ACL
│   ├── vision_agent.py                 # Agent 3 : Inspection des figures et schémas techniques
│   ├── technical_expert_agent.py       # Agent 4 : Synthèse technique certifiée avec citations
│   ├── maintenance_agent.py            # Agent 5 : Générateur de propositions de tickets d'intervention
│   ├── validation_agent.py             # Agent 6 : Audit de fidélité (Grounding) et sûreté
│   └── workflow.py                     # Compilation du StateGraph LangGraph exécutable
│
├── api/                                # Backend REST FastAPI (14 endpoints)
│   ├── __init__.py
│   └── main.py                         # Endpoints REST (/health, /documents, /rag/*, /agents/*, /maintenance/*)
│
├── corpus/                             # Base documentaire
│   ├── inventaire.csv                  # Registre officiel des 40 documents (20 colonnes)
│   ├── prompts_corpus.md               # Trame des prompts et métadonnées de génération
│   ├── documents/                      # 36 documents PDF originaux (manuels, procédures, LOTO, scans)
│   ├── images/                         # 4 illustrations PNG de pupitres de commande
│   ├── pompes_centrifuges/             # Dossiers thématiques du collecteur (enrichissement)
│   ├── compresseurs_air/               # Dossiers thématiques du collecteur (enrichissement)
│   ├── metadata/                       # Catalogues CSV/JSON et journaux de téléchargement
│   └── quarantine/                     # Fichiers rejetés ou corrompus isolés
│
├── corpus_collector/                   # Module de collecte documentaire automatisée
│   ├── __init__.py
│   ├── config.py                       # Configuration des fabricants, timeouts, chemins
│   ├── search_engine.py                # Moteur multi-sources (CSE, SerpAPI, catalogues officiels)
│   ├── pdf_downloader.py               # Téléchargement stream + vérification signature %PDF-
│   ├── image_downloader.py             # Téléchargement + Pillow + déduplication perceptuelle dHash
│   ├── corpus_validator.py             # Inspecteur d'intégrité et routage en quarantaine
│   ├── metadata_manager.py             # Gestionnaire de corpus_catalog.csv et JSON
│   └── collector.py                    # Orchestrateur central et CLI
│
├── data/                               # Données traitées et bases de données
│   ├── raw/                            # Vrais manuels industriels PDF (Summit 2196, Twin Busch)
│   ├── images/figures/                 # 68 Figures et schémas techniques haute résolution
│   ├── extracted/                      # Pages extraites (JSON), éléments visuels et rendus OCR
│   ├── processed/                      # Chunks documentaires normalisés (chunks.jsonl, registry.json)
│   ├── qdrant_db/                      # Base vectorielle locale Qdrant (268 points persistés)
│   └── gmao.db                         # Base relationnelle SQLite GMAO (historique et tickets)
│
├── ingestion/                          # Pipeline d'ingestion multimodale
│   ├── __init__.py
│   ├── extract_pdf.py                  # Extraction native PyMuPDF et détection des scans
│   ├── extract_ocr.py                  # Rendu 300 DPI et passerelle Tesseract OCR
│   ├── extract_images.py               # Extraction des schémas et images techniques
│   └── pipeline.py                     # Orchestrateur d'ingestion (python -m ingestion.pipeline)
│
├── maintenance/                        # Gestionnaire des tickets d'intervention (Human-in-the-Loop)
│   ├── __init__.py
│   └── ticket_manager.py               # Schéma Pydantic, approbation, rejet et clôture de tickets
│
├── mcp_server/                         # Serveur d'outils Model Context Protocol (MCP)
│   ├── __init__.py
│   ├── gmao_db.py                      # Gestionnaire SQLite GMAO (simulation ordres de travail)
│   └── mcp_tools.py                    # 7 Outils MCP normalisés (search, get_page, history, tickets)
│
├── prompts/                            # Gabarits de prompts versionnés en YAML (Semaine 3)
│   ├── answer_v1.yaml                  # Prompt de réponse technique avec citations [doc: X, p: Y]
│   ├── visual_analysis_v1.yaml         # Prompt d'inspection des pupitres et cadrans
│   ├── evidence_check_v1.yaml          # Prompt d'audit de preuve (Grounding >= 90%)
│   └── ticket_draft_v1.yaml            # Prompt de préparation de ticket (Human-in-the-Loop)
│
├── rag/                                # Moteur d'indexation et de recherche sémantique
│   ├── __init__.py
│   ├── chunking.py                     # Découpage avec sanctuarisation des alarmes (134 chunks)
│   ├── document_manager.py             # Gestionnaire multi-PDF industriels réels (extraction & indexation)
│   ├── embeddings.py                   # FastEmbed ONNX 384 dimensions (multilingue)
│   ├── hybrid_search.py                # Moteur Hybrid Search (BM25 Okapi + Qdrant Dense + Fusion RRF)
│   ├── technical_generator.py          # Générateur RAG ancré, citations de pages et comparaison
│   ├── vector_store.py                 # Client Qdrant persistant avec résilience multi-processus
│   └── retrieval.py                    # Moteur de recherche avec pré-filtrage ACL strict
│
├── vlm/                                # Moteur Vision-Langage et sorties structurées (Semaine 3)
│   ├── __init__.py
│   ├── multimodal_assistant.py         # Moteur multimodal associant questions, texte et les 68 figures
│   ├── schemas.py                      # Schémas Pydantic (MaintenanceAnswer, Citation, TicketDraft)
│   ├── prompt_loader.py                # Chargeur dynamique et validateur des prompts YAML
│   ├── vision_analyzer.py              # Analyseur visuel des pupitres, voyants et jauges
│   ├── evidence_checker.py             # Contrôleur de grounding, contradictions et anti-injection
│   └── generator.py                    # Orchestrateur multimodal central
│
├── reports/                            # Livrables académiques et rapports de validation
│   ├── corpus_collection/              # Rapport détaillé sur le collecteur automatique
│   ├── week_2/                         # Livrables 01 à 06 de la Semaine 2
│   └── week_3/                         # Livrables 01 à 04 de la Semaine 3
│
├── scripts/                            # Scripts utilitaires et de génération
│   ├── generate_synthetic_corpus.py   # Générateur des 40 documents synthétiques de base
│   ├── populate_verified_industrial_samples.py # Injection d'échantillons constructeurs vérifiés
│   └── evaluate_rag.py                 # Protocole de test et benchmark expérimental RAG (20 requêtes)
│
├── security/                           # Matrice de droits et contrôle d'accès
│   ├── __init__.py
│   ├── access_control.py               # Gestionnaire ACL (techniciens_pompes, compresseurs, responsables)
│   └── test_access_control.py          # Tests unitaires de sécurité
│
├── tests/                              # Suite de tests automatisés pytest (77 tests validés à 100%)
│   ├── test_access_control.py          # Isolation des droits (ACL)
│   ├── test_api.py                     # Endpoints REST FastAPI
│   ├── test_chunking.py                # Découpage et sanctuarisation des tables
│   ├── test_corpus.py                  # Intégrité du corpus
│   ├── test_corpus_collector.py        # Moteur de collecte multi-sources
│   ├── test_hybrid_search.py           # Recherche hybride BM25 + Qdrant et comparaison multi-documents
│   ├── test_ingestion.py               # Extraction PyMuPDF et OCR 300 DPI
│   ├── test_langgraph_agents.py        # Orchestration multi-agents LangGraph (5 scénarios)
│   ├── test_mcp_gmao.py                # Serveur MCP et base GMAO SQLite
│   ├── test_real_rag.py                # RAG sur manuels PDF industriels réels (57p & 15p)
│   ├── test_retrieval.py               # Recherche sémantique Qdrant
│   ├── test_tickets.py                 # Cycle de vie des tickets et approbation Human-in-the-Loop
│   └── test_vlm.py                     # Inspection visuelle, anti-injection et tickets
│
├── app.py                              # Plateforme SaaS Streamlit unifiée (8 espaces de travail)
├── validate_corpus.py                  # Script autonome de vérification du corpus
├── requirements.txt                    # Dépendances logicielles
└── .env.example                        # Exemple des variables d'environnement
```

---

## 3. Installation et Configuration

### 3.1 Prérequis système
- Système d'exploitation : Windows, Linux ou macOS.
- Python : Version **3.11** recommandée (compatible 3.10+).
- Mémoire vive : Minimum 4 Go RAM (modèle d'embeddings optimisé ONNX sans GPU requis).

### 3.2 Installation de l'environnement virtuel et des dépendances
```bash
# 1. Cloner ou ouvrir le répertoire du projet
cd L1_MaintiDoc_ELMANSOURI_MOUKHLISS

# 2. Créer et activer l'environnement virtuel Python
python -m venv venv
# Sous Windows PowerShell :
.\venv\Scripts\Activate.ps1
# Sous Linux / macOS :
source venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

### 3.3 Configuration des variables d'environnement
Copiez le fichier `.env.example` en `.env` :
```bash
cp .env.example .env
```
*(Remarque : Les clés d'API Google CSE et SerpAPI sont entièrement facultatives ; en leur absence, le collecteur bascule automatiquement et de manière transparente sur les catalogues officiels certifiés et dépôts Wikimedia techniques).*

---

## 4. Guide d'Exécution

### 4.1 Valider l'intégrité du corpus
Vérifie la conformité des 40 documents synthétiques, l'absence de doublons et la validité des 20 colonnes d'inventaire :
```bash
python validate_corpus.py
```

### 4.2 Exécuter la chaîne d'ingestion multimodale
Extrait le texte natif, traite les PDF scannés à 300 DPI, extrait les schémas vectoriels et sauvegarde les données structurées dans `data/extracted/` :
```bash
python -m ingestion.pipeline
```

### 4.3 Générer les chunks et indexer dans Qdrant
Génère les 134 fragments avec métadonnées et alimente la base vectorielle locale persistante `data/qdrant_db/` :
```bash
python -m rag.chunking
python -m rag.vector_store
```

### 4.4 Démarrer le serveur API Backend (FastAPI)
Lance l'API REST haute performance sur le port 8000 :
```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```
- Documentation Swagger interactive : `http://127.0.0.1:8000/docs`
- Healthcheck : `http://127.0.0.1:8000/health`

### 4.5 Lancer l'interface utilisateur Streamlit (Plateforme SaaS à 8 Espaces)
Lance l'application web interactive multi-espaces haute fidélité :
```bash
streamlit run app.py
```
Accédez à l'application dans votre navigateur à l'adresse : `http://localhost:8501`.
Les 8 espaces de travail dédiés couvrent la supervision, l'ingestion multi-PDF, le RAG avec citations, l'explorateur multimodal (68 figures), les métriques d'évaluation, le collecteur web, le centre agentique LangGraph et la gestion des interventions GMAO avec validation humaine (*Human-in-the-Loop*).

### 4.6 Utiliser le collecteur automatisé en ligne de commande (CLI)
```bash
# Exemple 1 : Recherche et collecte de manuels de pompes centrifuges
python -m corpus_collector.collector --equipment pompes_centrifuges --type pdf --category manuals --limit 3

# Exemple 2 : Recherche et collecte de schémas de compresseurs d'air
python -m corpus_collector.collector --equipment compresseurs_air --type image --category technical_diagrams --limit 3
```

### 4.7 Exécuter le benchmark d'évaluation expérimental RAG
Évalue le pipeline RAG sur un protocole de test de 20 questions réelles (nominales, multi-passages, hors-domaine) :
```bash
python scripts/evaluate_rag.py
```
Génère automatiquement le rapport scientifique [`reports/rag_evaluation_report.md`](reports/rag_evaluation_report.md) avec calcul de Recall@5, MRR@10, taux de citation et taux d'abstention.

---

## 5. Déploiement Conteneurisé avec Docker Compose

L'ensemble de la stack MAINTiDOC se clone et se déploie via Docker Compose :

```bash
# 1. Cloner le dépôt et se positionner sur le tag Livrable 2
git clone https://github.com/malak-05-git/L1_MaintiDoc_ELMANSOURI_MOUKHLISS.git
cd L1_MaintiDoc_ELMANSOURI_MOUKHLISS
git checkout v0.2-L2

# 2. Copier le fichier d'environnement modèle
cp .env.example .env

# 3. Démarrer les services (FastAPI, Streamlit, Qdrant)
docker-compose up -d

# 4. Vérifier l'état de santé des services
docker-compose ps
```

- **Frontend Streamlit :** `http://localhost:8501`
- **Backend API FastAPI :** `http://localhost:8000/docs`
- **Tableau de bord Qdrant :** `http://localhost:6333/dashboard`
- **Console MinIO :** `http://localhost:9001`

---

## 6. Relance de l'Ingestion et Exécution de la Suite de Tests

### 6.1 Script Unique de Relance d'Ingestion (Livrable 2)
Pour réexécuter l'ingestion complète (corpus synthétique 40 docs, manuels réels Summit 2196 & Twin Busch, extraction PyMuPDF, OCR et indexation vectorielle Qdrant) en une seule commande autonome :

```bash
python scripts/relancer_ingestion.py --verify-only
# Ou avec réindexation vectorielle complète :
# python scripts/relancer_ingestion.py --force
```

### 6.2 Suite Complète de 107 Tests Automatisés (Pytest)
Pour exécuter l'ensemble des **107 tests automatisés** couvrant la conformité L2, l'ingestion multimodale, le RAG hybride, les 3 modes de recherche visuelle (A, B, C & CLIP), l'API FastAPI, le collecteur, le VLM, LangGraph, MCP et le contrôle d'accès ACL :

```bash
python -m pytest tests/ security/ -v
```

**Résultats certifiés :**
```text
====================== 107 passed, 3 warnings in 60.68s =======================
100% de réussite sur l'ensemble des suites de tests unitaires, d'intégration et de sécurité.
```

---

## 7. Index des Rapports et Livrables Académiques

### Livrables Majeurs Livrable 2 (Semaine 2 — RAG Multimodal & Sécurité)
- **Rapport Général Livrable 2 :** [`L2_MaintiDoc_ELMANSOURI_Rapport.pdf`](L2_MaintiDoc_ELMANSOURI_Rapport.pdf) — Rapport officiel complet (10 pages) avec schémas, métriques, benchmarks et analyses d'échecs.
- **Rapport de Veille Scientifique :** [`L2_MaintiDoc_ELMANSOURI_Veille.pdf`](L2_MaintiDoc_ELMANSOURI_Veille.pdf) — Veille approfondie (3 pages, 6 sources 2023–2024, tableau de 6 bonnes pratiques).
- **Rapport Markdown Veille :** [`docs/veille/veille_rag.md`](docs/veille/veille_rag.md) & [`docs/veille/sources_veille.csv`](docs/veille/sources_veille.csv).
- **Banc d'Essai (20 Questions) :** [`eval/questions_test.csv`](eval/questions_test.csv) & [`eval/resultats_evaluation.csv`](eval/resultats_evaluation.csv).
- **Rapport d'Évaluation Formelle :** [`docs/EVALUATION_L2.md`](docs/EVALUATION_L2.md).
- **Benchmark des 3 Outils :** [`eval/benchmark_outils.csv`](eval/benchmark_outils.csv) & [`docs/BENCHMARK_OUTILS.md`](docs/BENCHMARK_OUTILS.md).
- **Matrice des Utilisateurs & ACL :** [`config/utilisateurs.yaml`](config/utilisateurs.yaml).
- **Archive Finale de Soumission :** `L2_MaintiDoc_ELMANSOURI.zip`.

### Livrables Majeurs Semaine 4 & Architecture Avancée
- **Audit Initial :** [`AUDIT_INITIAL.md`](AUDIT_INITIAL.md) — Matrice d'audit des 11 composants du système.
- **Architecture Système :** [`ARCHITECTURE.md`](ARCHITECTURE.md) — Spécification LangGraph multi-agents, Hybrid Search RRF et sécurité ACL.
- **Guide d'Utilisation :** [`GUIDE_UTILISATION.md`](GUIDE_UTILISATION.md) — Guide pas à pas des 8 espaces SaaS et scénario de démonstration officiel devant jury.
- **Documentation API :** [`DOCUMENTATION_API.md`](DOCUMENTATION_API.md) — Référence complète des 14 endpoints REST FastAPI avec schémas JSON.
- **Rapport d'Évaluation RAG :** [`RAPPORT_EVALUATION.md`](RAPPORT_EVALUATION.md) — Protocole expérimental de 20 questions et comparaison des stratégies (Recall@5 = 86.7%, MRR@10 = 0.833).
- **Rapport des Tests :** [`RAPPORT_TESTS.md`](RAPPORT_TESTS.md) — Détail d'exécution certifié des 77 tests pytest (100% de réussite).
- **Feuille de Route :** [`ROADMAP.md`](ROADMAP.md) — Bilan exhaustif des Semaines 1 à 4 et perspectives d'industrialisation (IoT & Edge).

### Livrables Semaine 2 : Ingestion, RAG & Sécurité ACL
- **Livrable 01 :** [`reports/week_2/01_validation_corpus.md`](reports/week_2/01_validation_corpus.md) — Audit et validation du corpus de 40 documents.
- **Livrable 02 :** [`reports/week_2/02_ingestion_pipeline.md`](reports/week_2/02_ingestion_pipeline.md) — Architecture d'ingestion multimodale et OCR.
- **Livrable 03 :** [`reports/week_2/03_rag_indexation.md`](reports/week_2/03_rag_indexation.md) — Chunking, embeddings ONNX 384 dimensions et Qdrant.
- **Livrable 04 :** [`reports/week_2/04_access_control.md`](reports/week_2/04_access_control.md) — Matrice de sécurité ACL et filtrage *pre-retrieval*.
- **Livrable 05 :** [`reports/week_2/05_tests_results.md`](reports/week_2/05_tests_results.md) — Résultats des tests unitaires pytest.
- **Livrable 06 :** [`reports/week_2/06_rapport_semaine_2.md`](reports/week_2/06_rapport_semaine_2.md) — Master rapport de synthèse de la Semaine 2 (15 sections).
- **Collecteur de Corpus :** [`reports/corpus_collection/rapport_collecte_corpus.md`](reports/corpus_collection/rapport_collecte_corpus.md) — Rapport sur l'automatisation de la collecte documentaire.

### Livrables Semaine 3 : Vision Industrielle, VLM, Prompts & Sorties Structurées
- **Livrable 01 :** [`reports/week_3/01_vlm_integration.md`](reports/week_3/01_vlm_integration.md) — Intégration du VLM et prompts versionnés YAML (`answer_v1`, `visual_analysis_v1`, `evidence_check_v1`, `ticket_draft_v1`).
- **Livrable 02 :** [`reports/week_3/02_prompts_and_schemas.md`](reports/week_3/02_prompts_and_schemas.md) — Schémas Pydantic typés (`MaintenanceAnswer`, `Citation`, `TicketDraft`) et endpoints FastAPI.
- **Livrable 03 :** [`reports/week_3/03_uncertainty_and_grounding.md`](reports/week_3/03_uncertainty_and_grounding.md) — Gestion de l'incertitude, neutralisation anti-injection et vérification de preuves (Grounding >= 90%).
- **Livrable 04 :** [`reports/week_3/04_rapport_semaine_3.md`](reports/week_3/04_rapport_semaine_3.md) — **Master Rapport de synthèse de la Semaine 3**.
