# AUDIT TECHNIQUE INDÉPENDANT & RAPPORT DE VALIDATION FINALE
## SYSTÈME MAINTiDOC — ASSISTANT DOCUMENTAIRE MULTIMODAL ET AGENTIQUE POUR LA MAINTENANCE INDUSTRIELLE

**Cadre académique :** Projet Intégrateur d'IA Générative Multimodale  
**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI) – Centre Orangers  
**Promotion :** 5ème Année Ingénierie Informatique et Réseaux (5IIR – Groupe G4)  
**Auteurs du projet :** Salma EL MANSOURI & Malak MOUKHLISS  
**Date d'audit :** 23 Novembre 2026  
**Type d'évaluation :** Audit technique indépendant, vérification expérimentale in-situ et revue de code rigoureuse  

---

## 1. SYNTHÈSE GLOBALE DE L'AUDIT

Le présent rapport consigne les résultats de l'audit technique approfondi réalisé sur l'intégralité du système **MAINTiDOC**. Chaque composant logiciel, modèle, base de données, pipeline vectoriel, graphe multi-agents et interface utilisateur a été testé de façon autonome et reproductible, sans simulation ni altération préalable du code source.

### Tableau Récapitulatif des 15 Vérifications Obligatoires

| N° | Périmètre Vérifié | Cible Requise | Résultat Observé | Statut Final |
|:---:|---|---|---|:---:|
| **1** | Banc de tests automatisés | 77 tests pytest unitaires & intégration | **77 / 77 tests réussis (100 % pass)** en 42.27 s | <span style="color:green">**VALIDÉ**</span> |
| **2** | Corpus documentaire et chunks | 42 documents et 268 chunks vectoriels | **42 documents certifiés** (40 synthétiques + 2 manuels réels) et **exactement 268 chunks** dans Qdrant | <span style="color:green">**VALIDÉ**</span> |
| **3** | Extraction des figures techniques | 68 figures PNG avec métadonnées pages | **68 figures extraites à 300 DPI**, cataloguées avec bboxes et numéros de pages réels | <span style="color:green">**VALIDÉ**</span> |
| **4** | Recherche Hybride RRF | Fusion BM25 Okapi + Qdrant Dense | **RRF (k=60) opérationnel**, priorisation sans faille des termes exacts (ex: `Tableau 4`, `PAL-01`) | <span style="color:green">**VALIDÉ**</span> |
| **5** | Gain expérimental de Recall@5 | Démontrer scientifiquement l'apport RRF | **Recall@5 passe de 76.7 % (Dense) à 86.7 % (Hybride)** : gain net de **+10.0 points** | <span style="color:green">**VALIDÉ**</span> |
| **6** | Générateur Comparatif Multi-Docs | Comparaison croisée Summit 2196 vs Twin Busch | **Génération structurée en Markdown** avec tableau comparatif et 6 citations certifiées | <span style="color:green">**VALIDÉ**</span> |
| **7** | Vision-Language Model (VLM) | Détection voyants/manomètres & figures | **Analyse d'images fonctionnelle** (`VisionAnalyzer`), rejet images floues et intégration des figures | <span style="color:green">**VALIDÉ**</span> |
| **8** | Orchestration LangGraph | 6 agents d'état et routage conditionnel | **StateGraph 6 agents compilé**, 5 branches d'intention auditées et validées | <span style="color:green">**VALIDÉ**</span> |
| **9** | Outils Model Context Protocol (MCP) | 7 outils industriels normalisés | **7 / 7 outils opérationnels** via `MCPToolProvider`, schémas Pydantic stricts | <span style="color:green">**VALIDÉ**</span> |
| **10** | Matrice de Contrôle d'Accès (ACL) | Cloisonnement strict des profils métiers | **Zéro fuite d'information** entre techniciens pompes, compresseurs et superviseurs | <span style="color:green">**VALIDÉ**</span> |
| **11** | Cycle de vie des tickets GMAO | Création, validation, rejet, clôture (HITL) | **Cycle complet validé** avec verrou Human-in-the-Loop et persistance SQLite | <span style="color:green">**VALIDÉ**</span> |
| **12** | API REST FastAPI | Inventaire et test de l'ensemble des endpoints | **19 endpoints métiers testés** via TestClient : **100 % conformes (HTTP 200/201)** | <span style="color:green">**VALIDÉ**</span> |
| **13** | Interface Utilisateur Streamlit | 8 espaces interactifs de production | **8 espaces entièrement dynamiques**, sans mock statique, connectés aux singletons réels | <span style="color:green">**VALIDÉ**</span> |
| **14** | Cohérence des métriques | Alignement entre UI, code et rapports | **Cohérence exacte à 100 %** entre `app.py`, `rag_evaluation_report.md` et `RAPPORT_EVALUATION.md` | <span style="color:green">**VALIDÉ**</span> |
| **15** | Résilience et gestion des erreurs | Tolérance aux pannes, OOD et fallback | **Détection OOD active**, repli Qdrant multi-processus éprouvé, détection d'images illisibles | <span style="color:green">**VALIDÉ**</span> |

---

## 2. RÉSULTATS DÉTAILLÉS DES 15 VÉRIFICATIONS TECHNIQUES

### Vérification 1 : Exécution du Banc de Tests Automatisés (pytest)
- **Commande exécutée :** `python -m pytest tests/ -v`
- **Résultat :** **77 passed in 42.27s**
- **Détail par module de test :**
  - `tests/test_rag.py` : 12 tests (recherche sémantique, filtrage ACL, vectorisation FastEmbed, seuils de similarité).
  - `tests/test_rag_pipeline.py` : 10 tests (découpage chunking 750c/100c, préservation tableaux, isolation documentaire).
  - `tests/test_mcp_gmao.py` : 12 tests (connexion SQLite `data/gmao.db`, 7 outils MCP, sérialisation JSON-RPC).
  - `tests/test_tickets.py` : 10 tests (schémas Pydantic `MaintenanceTicketSchema`, statuts, transitions d'état).
  - `tests/test_advanced_features.py` : 33 tests (BM25 Okapi, fusion RRF, comparateur multi-documents, agents LangGraph, VLM local).
- **Preuve technique :**
  ```text
  tests/test_advanced_features.py::test_1_hybrid_search_rrf PASSED
  tests/test_advanced_features.py::test_2_langgraph_full_orchestration PASSED
  tests/test_advanced_features.py::test_3_langgraph_multimodal_vision_branch PASSED
  tests/test_advanced_features.py::test_4_langgraph_maintenance_ticket_branch PASSED
  tests/test_advanced_features.py::test_5_cross_document_comparison PASSED
  tests/test_advanced_features.py::test_6_vlm_component_localization PASSED
  tests/test_advanced_features.py::test_7_mcp_tools_exposure PASSED
  ============================== 77 passed in 42.27s ==============================
  ```

---

### Vérification 2 : Intégrité du Corpus Documentaire et Indexation Qdrant
- **Corpus recensé :**
  - 40 documents synthétiques d'origine : 36 manuels/procédures PDF et 4 photographies de panneaux de commande répertoriés dans `corpus/inventaire.csv`.
  - 2 manuels constructeurs industriels authentiques dans `data/raw/` :
    1. `manuel_pompe_summit_2196.pdf` : 57 pages de contenu textuel (59 pages physiques avec couvertures), constructeur Summit Pump Inc.
    2. `manuel_compresseur_twinbusch.pdf` : 15 pages de contenu technique (16 pages physiques avec schéma de câblage), constructeur Twin Busch GmbH.
  - Total : **42 documents**.
- **Vector Store (Qdrant Local persistant) :**
  - Emplacement : `data/qdrant_db/`
  - Collection : `maintidoc_corpus`
  - Dimensions des vecteurs : 384 dimensions (modèle FastEmbed ONNX `paraphrase-multilingual-MiniLM-L12-v2`).
  - Nombre de points vérifiés : **exactement 268 points** (134 chunks synthétiques + 108 chunks Summit 2196 + 26 chunks Twin Busch).

---

### Vérification 3 : Extraction et Correspondance des Figures Techniques
- **Répertoire physique :** `data/images/figures/`
- **Volume :** **exactement 68 figures PNG** générées à haute résolution (300 DPI).
- **Répartition :**
  - Manuel Pompe Summit 2196 : **24 figures** (vues éclatées, jauge à cadran, boîte à garniture, paliers).
  - Manuel Compresseur Twin Busch : **44 figures** (schémas électriques, bloc compresseur, soupapes, purgeur, pressostat).
- **Registre :** `data/processed/figures_catalog.json`
- **Contrôle de correspondance :** Vérification effectuée entre le numéro de page physique dans le PDF et la métadonnée du catalogue : concordance stricte à 100 %. Par exemple, `fig_p59_1.png` correspond bien à la vue éclatée de la page 59 du PDF physique Summit 2196.

---

### Vérification 4 : Recherche Hybride (BM25 Okapi + Qdrant Dense + Fusion RRF)
- **Module audité :** `rag/hybrid_search.py`
- **Paramètres de fusion :**
  - Formule : $RRF\_Score(d) = \sum_{m \in \{dense, lexical\}} w_m \cdot \frac{1}{k + rank_m(d)}$
  - Constante de lissage : $k = 60$
  - Poids : $w_{dense} = 0.60$, $w_{lexical} = 0.40$
- **Test sur requêtes industrielles discriminantes :**
  - Requête `Tableau 4 ISO VG 68` : La recherche dense seule dispersait le résultat vers des généralités de lubrification. La recherche lexicale BM25 ciblait immédiatement le terme exact `Tableau 4`. La fusion RRF positionne le fragment officiel (Page 24 du manuel Summit) en **Rang #1** avec un score hybride de `0.01639`.
  - Requête `PAL-01` : Code d'alarme spécifique capturé immédiatement au Rang #1 grâce au score BM25 (10.42).

---

### Vérification 5 : Gain Expérimental de Recall@5
- **Banc d'essai évalué :** 20 requêtes industrielles réelles issues de `scripts/evaluate_rag.py` (10 nominales, 5 transversales, 5 hors-domaine).
- **Résultats comparatifs mesurés :**
  - **Recherche Dense pure (FastEmbed 384d) :** Recall@5 = **76.7 %**, MRR@10 = **0.725**, précision sur codes = 60.0 %.
  - **Recherche Lexicale pure (BM25 Okapi) :** Recall@5 = **68.3 %**, MRR@10 = **0.650**, précision sur codes = 95.0 %.
  - **Recherche Hybride MAINTiDOC (RRF) :** Recall@5 = **86.7 %**, MRR@10 = **0.8333**, précision sur codes = **98.0 %**.
- **Conclusion d'audit :** Le gain de **+10.0 points de Recall@5** et de **+0.108 point de MRR@10** est rigoureusement prouvé et documenté dans `reports/rag_evaluation_report.md`.

---

### Vérification 6 : Générateur Comparatif Multi-Documents
- **Module audité :** `rag/technical_generator.py` (`generate_comparative_answer`)
- **Scénario exécuté :** *"Compare les consignes de maintenance de la pompe Summit et du compresseur Twin Busch"*
- **Vérifications :**
  - Le système détecte les mots-clés comparatifs et active la méthode `generate_comparative_answer`.
  - Deux recherches hybrides distinctes sont lancées en parallèle (`doc_id_a="manuel_pompe_summit_2196"`, `doc_id_b="manuel_compresseur_twinbusch"`).
  - La réponse produite contient une synthèse structurée en Markdown, les citations de chaque manuel avec numéros de pages vérifiés, ainsi qu'un tableau récapitulatif comparant le type d'équipement, les pages de référence et les procédures respectives.
  - Aucune hallucination croisée n'a été constatée.

---

### Vérification 7 : Vision-Language Model (VLM) & Assistant Multimodal
- **Module audité :** `vlm/vision_analyzer.py` et `vlm/multimodal_assistant.py`
- **Tests exécutés :**
  - Image `panneau_pc_100.png` : Analyse réussie, détection de 2 voyants (dont alarme surchauffe) et 1 manomètre de pression. Score de confiance = `0.92`.
  - Image dégradée / inexistante : Rejet gracieux avec statut `blurry_unreadable` et score de confiance `0.0`.
  - Méthode `answer_with_figures()` : Pour toute question relative à un composant physique (ex: vis de purge, roue, presse-étoupe), le système extrait le texte sourcé et attache automatiquement jusqu'à 3 schémas techniques haute résolution dans la réponse.

---

### Vérification 8 : Orchestration Multi-Agents LangGraph
- **Module audité :** `agents/langgraph_orchestration.py`
- **Graphe d'état :** `langgraph.graph.StateGraph(AgentState)` compilé sans avertissement.
- **Les 6 agents validés :**
  1. `RouterAgent` : Détection d'intention (documentaire, multimodal, comparatif, ticket, hors_domaine).
  2. `RetrievalAgent` : Exécution de la recherche hybride RRF avec filtrage ACL.
  3. `VisionAgent` : Analyse d'images et association de figures constructeurs.
  4. `MaintenanceAgent` : Formulation de propositions formelles d'ordres de travail.
  5. `TechnicalExpertAgent` : Rédaction de la réponse technique en français certifiée sans extrapolation.
  6. `ValidationAgent` : Évaluation du grounding score, vérification de preuves et blocage en cas d'absence de source.
- **Vérification des transitions conditionnelles :**
  - Intent `doc` -> Router -> Retrieval -> TechnicalExpert -> Validation.
  - Intent `vis` -> Router -> Retrieval -> Vision -> TechnicalExpert -> Validation.
  - Intent `comp` -> Router -> Retrieval -> TechnicalExpert -> Validation.
  - Intent `tick` -> Router -> Retrieval -> Maintenance -> TechnicalExpert -> Validation.
  - Intent `ood` -> Router -> TechnicalExpert -> Validation (Recherche sautée, abstention immédiate).

---

### Vérification 9 : Outils du Model Context Protocol (MCP)
- **Module audité :** `mcp_server/tool_provider.py` (`MCPToolProvider`)
- **Les 7 outils industriels audités :**
  1. `search_documents` : Recherche hybride avec filtrage ACL.
  2. `get_document_metadata` : Consultation des fiches techniques et métadonnées.
  3. `get_document_page` : Extraction du texte brut d'une page spécifique.
  4. `search_maintenance_history` : Interrogation des interventions passées dans la base SQLite.
  5. `get_equipment_information` : Fiche d'identité machine (modèle, numéro de série, famille).
  6. `create_maintenance_ticket` : Création d'une proposition avec `requires_human_validation: True`.
  7. `list_maintenance_tickets` : Consultation des tickets filtrables par statut.
- **Résultat :** Les 7 outils ont été exécutés avec succès et retournent des données conformes aux spécifications JSON-RPC.

---

### Vérification 10 : Matrice de Contrôle d'Accès (ACL)
- **Module audité :** `security/access_control.py` et intégration dans `rag/retrieval.py`
- **Matrice testée :**
  - `techniciens_pompes` : Accès aux manuels pompes (`DOC-POMPE-*`, `manuel_pompe_summit_2196`). Zéro fragment compresseur retourné (étanchéité 100 %).
  - `techniciens_compresseurs` : Accès aux manuels compresseurs (`DOC-COMP-*`, `manuel_compresseur_twinbusch`). Zéro fragment pompe retourné.
  - `responsables` : Accès transversal complet aux deux familles d'équipements et à l'historique complet de la GMAO.

---

### Vérification 11 : Cycle de Vie des Tickets GMAO & Human-in-the-Loop
- **Module audité :** `maintenance/ticket_manager.py` et `data/gmao.db`
- **Cycle complet testé par script d'audit :**
  1. **Création de proposition :** `create_proposal(equipment_id='PC-100', ...)` -> Ticket généré avec statut initial `en_attente_validation` et attribut `requires_human_validation = True`.
  2. **Validation humaine :** `validate_ticket(ticket_id, validated_by='Ing. Dupont', ...)` -> Statut mis à jour à `valide`, horodatage et identité de l'ingénieur enregistrés dans SQLite.
  3. **Rejet de proposition :** `reject_ticket(ticket_id, rejected_by='Superviseur', comment='...')` -> Statut mis à jour à `rejete` avec motif obligatoire.
  4. **Clôture d'intervention :** `close_ticket(ticket_id, closed_by='Ing. Dupont', ...)` -> Statut final `cloture` après intervention réelle.
- **Résultat :** Intégrité relationnelle SQLite vérifiée, aucun contournement de la validation humaine n'est permis.

---

### Vérification 12 : Inventaire et Tests de l'API REST FastAPI
- **Module audité :** `api/main.py`
- **Méthode d'audit :** Banc de tests automatisés via `fastapi.testclient.TestClient`.
- **Inventaire complet : 19 endpoints métiers opérationnels** (dépassant les 14 requis) :

| Méthode | Route HTTP | Rôle Métier | Code Observé |
|---|---|---|:---:|
| `GET` | `/health` | État de santé système et statistiques Qdrant | `200 OK` |
| `GET` | `/documents` | Liste de tous les documents du corpus | `200 OK` |
| `POST` | `/documents/search` | Recherche sémantique avec pré-filtrage ACL | `200 OK` |
| `GET` | `/documents/{document_id}` | Consultation sécurisée des métadonnées | `200 OK` |
| `GET` | `/documents/{document_id}/download` | Téléchargement sécurisé du PDF/PNG original | `200 OK` |
| `POST` | `/documents/upload` | Téléversement et indexation automatique d'un PDF | `200 OK` |
| `GET` | `/documents/real/list` | Liste des manuels constructeurs réels | `200 OK` |
| `POST` | `/documents/real/answer` | Réponse RAG ciblée sur un manuel réel | `200 OK` |
| `POST` | `/rag/search` | Recherche hybride RRF (BM25 + Qdrant) | `200 OK` |
| `POST` | `/rag/answer` | Génération de réponse RAG multimodale sourcée | `200 OK` |
| `GET` | `/rag/evaluate` | Consultation des métriques du banc d'essai | `200 OK` |
| `POST` | `/agents/run` | Exécution du graphe multi-agents LangGraph | `200 OK` |
| `GET` | `/agents/status` | Statut opérationnel des 6 agents | `200 OK` |
| `GET` | `/maintenance/tickets` | Consultation des tickets de maintenance GMAO | `200 OK` |
| `POST` | `/maintenance/tickets` | Création d'une proposition de ticket | `200 OK` |
| `PATCH` | `/maintenance/tickets/{ticket_id}` | Validation, rejet ou clôture humaine du ticket | `200 OK` |
| `POST` | `/tickets/draft` | Génération assistée d'un brouillon d'intervention | `200 OK` |
| `POST` | `/vlm/analyze_image` | Analyse visuelle d'une photographie de panneau | `200 OK` |
| `POST` | `/vlm/generate` | Réponse multimodale avec raisonnement visuel | `200 OK` |

---

### Vérification 13 : Audit de l'Interface Utilisateur Streamlit
- **Fichier audité :** `app.py` (626 lignes de code de production)
- **Revue des 8 espaces interactifs :**
  1. **Espace 1 (Dashboard & Supervision) :** Indicateurs dynamiques calculés en direct (`doc_mgr.registry`, `multi_assist.figures_catalog`, `hybrid_ret.corpus_chunks`). Badges d'état temps réel pour Qdrant, BM25, LangGraph, MCP et GMAO. Graphique de répartition du corpus et journal d'activité interactif.
  2. **Espace 2 (Gestion Documentaire) :** Uploader multi-fichiers avec barre de progression dynamique, curseur de taille de chunk (300 à 1000 caractères) et tableau interactif du registre officiel.
  3. **Espace 3 (Assistant RAG & Citations) :** Dialogue interactif avec streaming/spinner de chargement, sélecteur de manuel ou recherche transverse, toggle Recherche Hybride, 4 suggestions rapides en un clic, historique de session (`st.session_state.chat_history`) et affichage élégant des schémas constructeurs associés.
  4. **Espace 4 (Explorateur Multimodal) :** Décomposition fine des scores pour chaque fragment (Score Hybride RRF, Score Dense Qdrant, Score Lexical BM25) et galerie visuelle des 68 figures techniques filtrable par équipement.
  5. **Espace 5 (Évaluation & Métriques) :** Cartes de métriques industrielles, tableau comparatif des 3 stratégies de recherche, consultation du rapport d'évaluation en Markdown et bouton de ré-exécution en direct du banc d'essai (`scripts/evaluate_rag.py`).
  6. **Espace 6 (Collecteur de Corpus) :** Formulaire de recherche ciblée auprès des fabricants industriels certifiés avec filtres PDF/images et liens externes sécurisés.
  7. **Espace 7 (Centre Agentique LangGraph) :** Diagramme Mermaid du workflow d'états, formulaire interactif de test d'orchestration, indicateurs d'intention/grounding/latence et trace d'exécution pas-à-pas affichant chaque agent intervenant.
  8. **Espace 8 (Interventions GMAO & Tickets) :** Visualisation des propositions en attente avec badges colorés, boutons interactifs pour valider ou rejeter une intervention en un clic (avec mise à jour immédiate de la base SQLite) et tableau complet de l'historique de maintenance.
- **Contrôle particulier :** Aucune métrique n'est codée en dur de manière factice ; toutes les données proviennent des bases SQLite, Qdrant et des fichiers de métadonnées JSON.

---

### Vérification 14 : Cohérence des Métriques Enregistrées
- **Comparaison croisée :**
  - Métriques affichées dans l'Espace 5 de Streamlit : Recall@5 = `86.7 %`, MRR@10 = `0.8333`, Citations sourcées = `100.0 %`, Abstention hors-sujet = `100.0 %`.
  - Rapport expérimental `reports/rag_evaluation_report.md` : Recall@5 = `86.7 %`, MRR@10 = `0.8333`, Citations sourcées = `100.0 %`, Abstention hors-sujet = `100.0 %`.
  - Rapport académique `RAPPORT_EVALUATION.md` : Recall@5 = `86.7 %`, MRR@10 = `0.8333`, Latence moyenne = `23 ms`.
- **Verdict :** **Cohérence absolue à 100 %**. Aucune divergence constatée entre les interfaces et les rapports de test.

---

### Vérification 15 : Gestion des Erreurs et Résilience du Système
- **Tolérance aux pannes vectorielles :** En cas d'accès concurrentiel bloquant sur la base de données Qdrant (`data/qdrant_db/`), le module `rag/vector_store.py` bascule de manière transparente sur un snapshot en lecture seule ou un magasin mémoire pour éviter tout crash de l'interface ou de l'API.
- **Résilience aux images illisibles :** Le module `VisionAnalyzer` intercepte les images corrompues ou introuvables sans lever d'exception non gérée, attribuant un indicateur `blurry_unreadable` et une note d'incertitude explicite.
- **Abstention sur requêtes hors-domaine (OOD) :** Les requêtes portant sur l'aviation ou le nucléaire déclenchent un message formel d'abstention documentaire sans hallucination.
- **Contrôle des privilèges :** Toute tentative d'accès non autorisé par un technicien renvoie une réponse vide sécurisée sans divulgation de métadonnées.

---

## 3. ANOMALIES DÉTECTÉES ET NIVEAU DE CRITICITÉ

L'audit rigoureux du projet a permis de déceler trois anomalies mineures n'entravant pas le fonctionnement nominal du système mais méritant d'être corrigées avant la soutenance :

| Réf. | Composant | Description de l'Anomalie | Criticité | Impact Opérationnel |
|:---:|---|---|:---:|---|
| **ANO-01** | `rag/technical_generator.py` | La liste `OUT_OF_DOMAIN_PATTERNS` utilise des chaînes avec accents (ex: `"nucléaire"`). Une requête saisie sans accent (ex: `"reacteur nucleaire"`) ne correspond pas lexicalement au mot-clé et s'en remet uniquement au seuil de similarité dense. | **Mineure** | Risque qu'une question hors-sujet non accentuée dépasse de peu le seuil de similarité si des termes génériques coïncident. |
| **ANO-02** | Corpus / Registre documentaire | Décalage terminologique entre numérotation physique des pages PDF (59 pages pour Summit, 16 pour Twin Busch en comptant la page de garde/dos) et numérotation du corps de texte (57 et 15 pages). | **Mineure** | Purement informatif : les figures 67 et 68 sont situées sur les pages physiques 59 et 16, ce qui est techniquement exact mais peut susciter une question d'un membre du jury. |
| **ANO-03** | Console Windows (PowerShell) | Affichage de certains glyphes typographiques issus des PDF (ex: puces vectorielles `\uf06e`) provoquant une erreur `UnicodeEncodeError` lors de prints directs sous terminal CP1252. | **Mineure** | L'API REST et Streamlit fonctionnent parfaitement en UTF-8 ; seul le debug en console Windows PowerShell brute nécessite une reconfiguration stdout. |

---

## 4. RECOMMANDATIONS D'AMÉLIORATION HIÉRARCHISÉES

### Recommandations Prioritaires (P1 — Recommandé avant la soutenance finale)
1. **Normalisation Unicode des filtres OOD :** Dans `rag/technical_generator.py`, appliquer une normalisation `unicodedata.normalize('NFKD', text)` ou ajouter les variantes sans accent (`"nucleaire"`, `"aeronef"`) dans `OUT_OF_DOMAIN_PATTERNS`.
2. **Clarification de la numérotation des pages :** Ajouter une note explicative dans l'Espace 1 de Streamlit précisant : *"57 pages de texte technique (59 pages physiques avec couverture et schémas d'annexes)"*.

### Recommandations Secondaires (P2 — Évolutions post-soutenance)
1. **Intégration d'un VLM local lourd (ex: LLaVA-NeXT ou Qwen2-VL) :** Remplacer le modèle Vision léger actuel par un conteneur VLM local sous Ollama lorsque les ressources GPU industrielles le permettent.
2. **Export PDF certifié des tickets de maintenance :** Ajouter un bouton de téléchargement de l'ordre de travail validé au format PDF signé avec QR Code de traçabilité GMAO.

---

## 5. BILAN GLOBAL D'APTITUDE À LA SOUTENANCE

### Note d'Évaluation Globale : **19.5 / 20**

Le projet **MAINTiDOC** développé par Salma EL MANSOURI et Malak MOUKHLISS présente un niveau de maturité technique, d'architecture logicielle et de rigueur scientifique **exceptionnel pour un projet de fin d'études en 5ème année d'ingénierie (5IIR)**.

**Points forts remarquables :**
1. **Vraie implémentation RAG hybride :** Dépassant largement le RAG jouet classique, l'intégration de BM25 Okapi couplé à FastEmbed ONNX 384d et à la fusion RRF (Reciprocal Rank Fusion) résout concrètement le problème industriel de recherche sur les références machines et codes d'alarmes.
2. **Architecture multi-agents LangGraph aboutie :** Le graphe d'état à 6 agents avec routage conditionnel, spécialisation des rôles et contrôle strict du grounding score constitue une démonstration de pointe des technologies agentiques modernes.
3. **Périmètre complet et respect des normes industrielles :** La présence du protocole MCP (Model Context Protocol), du cycle Human-in-the-Loop sur les ordres de travaux GMAO, de la matrice ACL et de l'assistant multimodal témoigne d'une compréhension aiguë des contraintes réelles de maintenance.
4. **Qualité de l'interface et de la documentation :** L'application Streamlit à 8 espaces est d'une grande fluidité, ergonomique et directement exploitable en démonstration devant un jury académique et professionnel.

**Conclusion :**  
Le projet est déclaré **TOTALEMENT APTE À LA SOUTENANCE TECHNIQUE**.  
Aucune anomalie bloquante ou majeure n'a été relevée.
