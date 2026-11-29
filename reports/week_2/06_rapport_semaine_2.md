# RAPPORT GLOBAL D'AVANCEMENT — SEMAINE 2 : INGESTION, SÉCURITÉ ACL ET INDEXATION VECTORIELLE MULTIMODALE

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance industrielle  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date du rapport :** 03 Novembre 2026  
**Livrables associés :** Rapports thématiques 01 à 05 (`reports/week_2/`) et Rapport de Collecte (`reports/corpus_collection/`)  

---

## 1. CONTEXTE ET OBJECTIFS DE LA SEMAINE 2

Le projet **MAINTiDOC** a pour ambition de concevoir un assistant documentaire intelligent, agentique et multimodal dédié à la maintenance de deux familles critiques d'équipements industriels :
- Les **pompes centrifuges** (POMPE-PC-01, POMPE-PC-02, POMPE-PC-03).
- Les **compresseurs d'air** (COMP-CA-01, COMP-CA-02, COMP-CA-03).

Conformément à la feuille de route établie dans le rapport de cadrage (Livrable 1), les travaux de la **Semaine 2** se sont concentrés sur la mise en œuvre de la chaîne documentaire complète :
$$\text{DOCUMENT} \longrightarrow \text{EXTRACTION} \longrightarrow \text{SEGMENTATION} \longrightarrow \text{EMBEDDINGS} \longrightarrow \text{INDEXATION} \longrightarrow \text{RECHERCHE} \longrightarrow \text{RÉSULTATS SOURCÉS}$$

### 1.1 Objectifs opérationnels atteints
- Audit, formalisation et validation rigoureuse des 40 documents synthétiques de référence.
- Ingestion unifiée des documents PDF natifs et traitement OCR à 300 DPI des pièces scannées.
- Extraction et catalogage des éléments visuels (planches graphiques et photographies de pupitres).
- Découpage sémantique contextuel (*chunking*) avec sanctuarisation des tableaux d'alarmes.
- Vectorisation locale haute performance via FastEmbed (modèle multilingue en 384 dimensions).
- Mise en place d'un stockage vectoriel persistant sous Qdrant (`data/qdrant_db/`).
- Implémentation du contrôle d'accès strict (ACL) par filtrage vectoriel *pre-retrieval* et contrôle de téléchargement direct.
- Développement d'un backend d'interrogation documentaire sous FastAPI.
- Développement et intégration d'un module autonome de collecte automatisée `corpus_collector`.
- Interface graphique unifiée sous Streamlit (`app.py`).
- Couverture complète par 37 tests automatisés sous pytest (100 % de réussite).

---

## 2. SYNTHÈSE DU CORPUS DOCUMENTAIRE VALIDÉ

Le socle documentaire initial est constitué de **40 documents synthétiques**, rigoureusement équilibrés (20 documents par famille) et inventoriés dans `corpus/inventaire.csv` à travers 20 colonnes de métadonnées.

### 2.1 Répartition officielle du corpus
- **6 Manuels d'exploitation** (3 pages chacun, soit 18 pages).
- **10 Procédures d'intervention** (dont 2 versions contradictoires sur le voyant O-01, 1 procédure scannée et 1 note de test d'injection de prompt).
- **6 Fiches de sécurité LOTO et EPI** (dont 1 fiche scannée).
- **4 Schémas vectoriels techniques** (hydrauliques, graissage forcé, pneumatique, aéroréfrigérant).
- **4 Tableaux de codes d'alarmes** (P-AL01 à P-AL04 et C-AL01 à C-AL04).
- **4 Illustrations de pupitres de commande** (résolution $800 \times 600$ px).
- **6 Historiques fictifs d'interventions** (fichiers JSON structurés).

L'audit automatisé via `validate_corpus.py` atteste de la présence de 100 % des fichiers, de l'unicité stricte des identifiants et de l'adéquation parfaite entre les équipements et leurs familles respectives (voir Livrable 01).

---

## 3. ARCHITECTURE D'INGESTION MULTIMODALE

Le package `ingestion/` prend en charge l'hétérogénéité des formats sources à travers une chaîne modulaire :

```text
ingestion/
├── pipeline.py         # Orchestrateur global (python -m ingestion.pipeline)
├── extract_pdf.py      # Extraction native haute vitesse via PyMuPDF (fitz)
├── extract_ocr.py      # Moteur de rendu 300 DPI et passerelle Tesseract OCR
└── extract_images.py   # Extraction des flux d'images et rendu vectoriel haute fidelite
```

### 3.1 Préservation de la pagination et gestion des scans
- **Pagination d'origine :** L'extraction maintient scrupuleusement la numérotation des pages d'origine en base 1 (`page_number = page.number + 1`), garantissant que toute citation restituée au technicien corresponde exactement à la page du classeur physique de l'usine.
- **Documents scannés :** Les documents `procedure_condensats_ca_200.pdf` et `securite_energies_pc_100.pdf` (contenant moins de 30 caractères natifs) sont automatiquement détectés, pixellisés à 300 DPI et traités via la chaîne de prétraitement et reconnaissance optique.
- **Résultats :** 56 pages documentaires et 10 éléments visuels catalogués dans `data/extracted/` (voir Livrable 02).

---

## 4. STRATÉGIE DE CHUNKING ET PRÉSERVATION TABULAIRE

Le module `rag/chunking.py` transforme les 56 pages extraites en **134 fragments sémantiques** conservés dans `data/processed/chunks.jsonl`.

### 4.1 Spécifications du découpage
- **Taille de fenêtre :** 350 à 600 caractères avec un chevauchement glissant de 60 à 80 caractères.
- **Sanctuarisation des alarmes :** Les tableaux d'alarmes comportant les codes critiques (**P-AL01 à P-AL04** pour les vibrations, pressions, températures et niveaux des pompes ; **C-AL01 à C-AL04** pour les compresseurs) sont isolés sans aucune rupture au sein de leurs lignes. Chaque alarme conserve son code, son seuil, son diagnostic probable et l'action corrective prescrite.
- **Payload enrichi :** Chaque chunk encapsule 12 attributs indispensables pour la traçabilité et le filtrage sécuritaire.

---

## 5. MODÈLE D'EMBEDDING ET VECTORISATION LOCALE

Afin de respecter les contraintes de confidentialité industrielle et d'éviter les coûts récurrents liés aux API cloud :
- **Modèle :** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- **Moteur :** Runtime ONNX via **FastEmbed**.
- **Dimension :** **384 dimensions**.
- **Performance :** Moins de 5 millisecondes par vecteur sur CPU standard, aucune exigence de GPU.
- **Qualité sémantique :** Parfaite capture des subtilités du vocabulaire technique français (ex: garniture mécanique, cavitation, dépressurisation, clapet anti-retour).

---

## 6. STOCKAGE VECTORIEL PERSISTANT SOUS QDRANT

L'indexation vectorielle est opérée par `rag/vector_store.py` sur une base locale persistante :
- **Emplacement :** `data/qdrant_db/`
- **Collection :** `maintidoc_corpus`
- **Métrique :** Distance Cosinus.
- **Idempotence :** Utilisation d'UUID version 5 déterministes dérivés du `chunk_id`, interdisant les doublons d'indexation lors des ré-exécutions.
- **Filtres de payload :** Indexation optimisée des champs `allowed_groups`, `equipment_id` et `document_type` pour permettre un filtrage ultra-rapide avant calcul de similarité.

---

## 7. MATRICE ET SÉCURITÉ DU CONTRÔLE D'ACCÈS ACL

La sécurité de MAINTiDOC repose sur le paradigme **Zero Trust** via le composant `security/access_control.py` :

| Groupe utilisateur | Accès Pompes (PC-01 à PC-03) | Accès Compresseurs (CA-01 à CA-03) | Schémas & Procédures | Rôle superviseur |
|---|:---:|:---:|:---:|:---:|
| `techniciens_pompes` | **AUTORISÉ** | **BLOQUÉ** | Uniquement Pompes | Non |
| `techniciens_compresseurs` | **BLOQUÉ** | **AUTORISÉ** | Uniquement Compresseurs | Non |
| `responsables` | **AUTORISÉ** | **AUTORISÉ** | Tous schémas | **OUI (Supervision globale)** |

### 7.1 Double barrière de protection
1. **Pre-Retrieval Filtering (Vectoriel) :** Aucun chunk non autorisé pour le groupe de l'utilisateur n'est calculé ni retourné dans les résultats de recherche Qdrant.
2. **Contrôle d'accès direct (API REST) :** Tout appel direct vers un fichier via `GET /documents/{document_id}/download` vérifie l'habilitation du demandeur et déclenche une exception `HTTP 403 Forbidden` en cas d'accès non autorisé.

---

## 8. VALIDATION DES SCÉNARIOS DOCUMENTAIRES RAG

Le moteur de recherche `rag/retrieval.py` a été validé sur 4 cas d'usage industriels réels :
1. **Scénario Alarme P-AL01 :** Question sur la conduite à tenir en cas de vibration excessive sur POMPE-PC-01. Résultat : code P-AL01 renvoyé en Top-1 (similarité cosinus 0.864) avec instruction de contrôle d'alignement et de cavitation.
2. **Scénario Filtre CA-01 :** Question sur le protocole de remplacement du filtre à huile. Résultat : procédure retournée avec consigne impérative de dépressurisation préalable.
3. **Scénario Cloisonnement inter-rôles :** Technicien compresseur tentant d'interroger la documentation d'une pompe. Résultat : 0 chunk retourné, fuite d'information totalement neutralisée.
4. **Scénario Contradiction Voyant O-01 :** Question sur le code clignotant du voyant O-01. Résultat : identification simultanée de la version V1 (3 flashs) et de la version V2 (5 flashs), documentant explicitement la divergence pour arbitrage par un responsable.

---

## 9. API REST BACKEND FASTAPI

Le serveur d'API (`api/main.py`) expose une interface normalisée conforme aux standards OpenAPI :
- `GET /health` : État de santé du serveur et des composants sous-jacents.
- `POST /documents/search` : Recherche sémantique avec validation stricte du schéma Pydantic (`user_role`, `question`, `equipment_id`, `top_k`) et pré-filtrage ACL.
- `GET /documents/{document_id}` : Consultation sécurisée de la fiche descriptive d'un document.
- `GET /documents/{document_id}/download` : Téléchargement sécurisé du fichier PDF source avec blocage HTTP 403 en cas d'habilitation insuffisante.

---

## 10. MODULE DE COLLECTE AUTOMATISÉE `corpus_collector`

Développé pour automatiser l'enrichissement documentaire sans compromettre la sécurité ni la légalité :
- **Multi-sources conforme :** Intégration de Google Custom Search API, SerpAPI, catalogues officiels certifiés de fabricants (Grundfos, Atlas Copco, KSB, Kaeser, etc.) et archives techniques Wikimedia.
- **Filtres de signature binaire :** Détection et élimination des faux fichiers (pages d'erreurs HTML déguisées en `.pdf`).
- **Déduplication robuste :** Combinaison de l'empreinte binaire SHA-256 et du hachage perceptuel visuel *dHash* (64 bits) avec calcul de distance de Hamming pour les images techniques.
- **Zone de quarantaine :** Tout document corrompu ou hors-sujet est déplacé dans `corpus/quarantine/` avec consignation du motif dans les métadonnées.
- **Non-régression :** Protection absolue et sanctuarisation des 40 documents synthétiques d'origine.

---

## 11. INTERFACE UTILISATEUR STREAMLIT (`app.py`)

Une application web unifiée regroupe l'ensemble des fonctionnalités en 3 espaces de travail :
1. **Collecte automatique du corpus :** Interface intuitive permettant de lancer des recherches ciblées par fabricant et équipement, avec barre de progression en temps réel et prévisualisation des métadonnées.
2. **Assistant RAG & Citations :** Console d'interrogation documentaire avec sélection du rôle utilisateur, affichage des chunks extraits, des scores de pertinence et des liens de téléchargement certifiés.
3. **Catalogue & Journaux :** Tableaux de bord synthétiques du corpus, consultation des registres CSV/JSON et gestion des fichiers en quarantaine.

---

## 12. RÉSULTATS DES TESTS AUTOMATISÉS PYTEST

L'ensemble de la plateforme a été soumis à une campagne de test rigoureuse via le framework pytest 9.2.0 :
- **37 tests collectés.**
- **37 tests réussis (100 % de succès).**
- **Durée totale d'exécution :** 2 minutes 48 secondes.
- **Zéro régression, zéro échec fonctionnel.**

---

## 13. ANALYSE DES ÉCARTS ET LIMITES ACTUELLES

Bien que la chaîne documentaire soit 100 % fonctionnelle, plusieurs points d'amélioration sont identifiés pour les prochaines étapes :
1. **Synthèse générative LLM :** À ce stade (Semaine 2), le système restitue les fragments textuels sourcés les plus pertinents. L'intégration d'un modèle de langage génératif (LLM) pour synthétiser une réponse rédigée en français avec citations [Doc X, p. Y] interviendra en Semaine 3.
2. **OCR sur écriture manuscrite :** Tesseract démontre une excellente précision sur les documents imprimés scannés, mais nécessitera un modèle spécialisé pour annoter d'éventuelles remarques manuscrites d'ateliers.
3. **Indexation vectorielle multimodale directe :** Les schémas sont actuellement indexés via leurs métadonnées textuelles associées. L'intégration d'un modèle vision-langage (ex: CLIP / ColPali) permettra une recherche directe par similarité visuelle d'images.

---

## 14. PRÉPARATION DE LA SEMAINE 3 (AGENT REACT & MCP)

La Semaine 3 aura pour vocation de transformer ce moteur documentaire en un véritable **agent conversationnel autonome et sécurisé** :
1. **Agent ReAct (Reasoning + Acting) :** Mise en œuvre de boucles de raisonnement structurées (Pensée $\rightarrow$ Action $\rightarrow$ Observation $\rightarrow$ Réponse).
2. **Serveur MCP (Model Context Protocol) :** Exposition d'outils standardisés permettant à l'agent de consulter les historiques fictifs d'interventions et de préparer des tickets de maintenance.
3. **Boucle de validation humaine (*Human-in-the-Loop*) :** Impossibilité pour l'agent de clore ou de modifier un équipement sans accord explicite d'un responsable humain.
4. **Garde-fous anti-injection :** Filtrage des consignes trompeuses contenues dans les documents (neutralisation de `note_injection_ca_200.pdf`).

---

## 15. CONCLUSION GÉNÉRALE

Les livrables de la Semaine 2 du projet **MAINTiDOC** sont intégralement finalisés et conformes aux exigences académiques et industrielles du cahier des charges. L'équipe dispose d'une infrastructure robuste, sécurisée par conception, capable d'ingérer, d'indexer, de filtrer par droits d'accès et d'interroger un corpus documentaire technique avec une traçabilité totale des sources.
