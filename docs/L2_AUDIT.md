# AUDIT TECHNIQUE INITIAL & PLAN D'ACTION — LIVRABLE 2 (L2)
## MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle

**Projet :** MAINTiDOC  
**Établissement :** EMSI Centre Orangers – 5IIR Groupe G4  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS  
**Date d'audit :** 29 Novembre 2026  
**Périmètre de l'audit :** Livrable 2 — RAG multimodal : Ingestion, Indexation, Recherche et Contrôle d'accès  

---

## 1. ÉTAT INITIAL DU PROJET

L'audit approfondi de l'arborescence et des modules existants montre un projet particulièrement riche, développé au cours des étapes précédentes :
- **Corpus documentaire :**
  - 40 documents synthétiques d'atelier (36 PDF de procédures, fiches d'alarmes, consignes LOTO + 4 photographies haute résolution de pupitres de commande), inventoriés dans `corpus/inventaire.csv`.
  - 2 manuels constructeurs réels authentiques dans `data/raw/` :
    - `manuel_pompe_summit_2196.pdf` (57 pages de texte, 59 pages physiques).
    - `manuel_compresseur_twinbusch.pdf` (15 pages de texte, 16 pages physiques).
- **Indexation vectorielle textuelle :**
  - Collection Qdrant `maintidoc_corpus` stockée localement dans `data/qdrant_db/` contenant **268 points / fragments** (dim 384) encodés via FastEmbed ONNX (`paraphrase-multilingual-MiniLM-L12-v2`).
- **Recherche hybride :**
  - Module `rag/hybrid_search.py` combinant Qdrant (dense) et BM25 Okapi (lexical) avec fusion RRF ($k=60$).
- **Contrôle d'accès (ACL) :**
  - Matrice codée en dur dans `security/access_control.py` cloisonnant `techniciens_pompes`, `techniciens_compresseurs` et `responsables`.
- **Interface & Backend :**
  - Application Streamlit refondue (`app.py`, `styles/theme.css`, `components/`) sur 8 espaces de travail.
  - API FastAPI avec 19 endpoints dans `api/main.py`.
  - Banc de tests pytest validant 77 tests avec 100 % de réussite.

---

## 2. ANALYSE DE CONFORMITÉ PAR RAPPORT AUX EXIGENCES DU LIVRABLE 2

### A. Composants Déjà Conformes
1. **Extraction PyMuPDF :**
   - Extraction de texte page par page avec conservation stricte du document et du numéro de page (`rag/document_manager.py`).
2. **Découpage sémantique (Chunking) :**
   - Découpage adapté (750 caractères, chevauchement 100 caractères), respectant les tableaux et consignes de sécurité (`rag/chunking.py`).
3. **Extraction des figures :**
   - 68 figures PNG haute résolution (300 DPI) cataloguées dans `data/images/figures/` avec mapping exact vers les pages d'origine.
4. **Recherche hybride textuelle (Dense + BM25 + RRF) :**
   - Fusion de rangs réciproques opérationnelle pour les requêtes textuelles.
5. **Robustesse et tests :**
   - 77 tests unitaires et d'intégration validés sans régression.

### B. Composants Partiellement Conformes (Nécessitant une mise à niveau)
1. **Gestion des utilisateurs et profils de test :**
   - *Existant :* Rôles codés en dur dans Python (`security/access_control.py`).
   - *Exigence L2 :* Fichier déclaratif structuré `config/utilisateurs.yaml` contenant des profils fictifs complets (techniciens pompes, techniciens compresseurs, stagiaires, superviseurs) avec identifiants, tokens, groupes et autorisations explicites.
2. **Contrôle d'accès pré-recherche strict et protection des figures :**
   - *Existant :* Filtrage dans `retrieval.py` pour le texte.
   - *Exigence L2 :* Pré-filtrage strict dans Qdrant AVANT l'exécution de la recherche vectorielle, AVANT la recherche lexicale, et AVANT la recherche visuelle. Protection stricte de l'accès direct aux pages et aux fichiers images via endpoints sécurisés.
3. **Évaluation expérimentale sur 20 questions :**
   - *Existant :* Banc de test centré sur la pompe Summit (`scripts/evaluate_rag.py`).
   - *Exigence L2 :* Fichier normé `eval/questions_test.csv` (20 questions, $\ge 5$ avec photo, $\ge 3$ cas ambigus/contradictoires, couverture pompes et compresseurs, questions d'accès refusé) et exécution comparative Texte seul vs Multimodal avec script `scripts/evaluer_recherche.py` consignant `eval/resultats_evaluation.csv`.

### C. Composants Manquants (À développer intégralement)
1. **Index visuel & Encodeur compatible CLIP :**
   - Le système dispose des 68 figures mais n'a pas encore d'index vectoriel visuel dédié basé sur un encodeur CLIP multilingue permettant :
     - La recherche d'une figure à partir d'une requête textuelle en français (*cross-modal text-to-image*).
     - La recherche d'une figure par similarité visuelle à partir d'une photo soumise par l'opérateur (*image-to-image*).
2. **Benchmark des encodeurs texte-image et OCR :**
   - Fichier normé `eval/benchmark_outils.csv` comparant sur la même machine :
     - Au moins 2 encodeurs texte-image (ex: `Qdrant/clip-ViT-B-32` vs `jinaai/jina-clip-v1`).
     - Au moins 2 outils d'OCR sur les pages scannées (ex: `pytesseract` vs PyMuPDF OCR / EasyOCR).
     - Justification comparative du modèle d'embeddings textuels (BGE-M3 vs FastEmbed ONNX MiniLM).
3. **Moteur de recherche multimodale à trois modes (A, B, C) avec fusion RRF :**
   - Mode A : Question textuelle seule.
   - Mode B : Question textuelle + photo.
   - Mode C : Photo seule (recherche visuelle).
   - Fusion des résultats avec restitution du Top-5, miniatures, provenance, extraits et scores.
4. **Architecture d'infrastructure reproductible :**
   - `docker-compose.yml`, `.env.example` enrichi, configuration PostgreSQL pour les métadonnées et compatibilité MinIO / stockage d'objets.
5. **Veille scientifique et technique :**
   - `docs/veille/veille_rag.md` (3-4 pages) et `docs/veille/sources_veille.csv` avec $\ge 5$ sources vérifiées (depuis 2023) et tableau de synthèse de 6 bonnes pratiques.
6. **Rapports officiels PDF :**
   - Rapport technique `L2_MaintiDoc_ELMANSOURI_Rapport.pdf` (8 à 12 pages).
   - Document de veille `L2_MaintiDoc_ELMANSOURI_Veille.pdf` (3 à 4 pages).
   - Archive livrable `L2_MaintiDoc_ELMANSOURI.zip` et tag Git `v0.2-L2`.

---

## 3. PLAN D'ACTION TECHNIQUE EN 8 ÉTAPES

```
┌────────────────────────────────────────────────────────────────────────┐
│                   PLAN DE RÉALISATION DU LIVRABLE 2                    │
├────────────────────────────────────────────────────────────────────────┤
│ Étape 1 : Configuration & Profils Utilisateurs (config/utilisateurs.yaml) │
│ Étape 2 : Ingestion OCR & Benchmark Outils (benchmark_outils.csv)      │
│ Étape 3 : Index Visuel CLIP & Benchmark Encodeurs Texte-Image          │
│ Étape 4 : Moteur de Recherche Multimodale (Modes A, B, C + Fusion RRF) │
│ Étape 5 : Contrôle d'Accès Pré-Recherche Strict & Tests (test_acces.py)│
│ Étape 6 : Jeu d'Évaluation (20 questions) & Script (evaluer_recherche) │
│ Étape 7 : Veille RAG Multimodal & Sources Vérifiées (veille_rag.md)    │
│ Étape 8 : Interface Streamlit, API, Rapports PDF, Docker & ZIP Final   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 4. DÉCISIONS TECHNIQUES JUSTIFIÉES

1. **Choix de l'encodeur visuel CLIP :**
   - Utilisation de `fastembed.ImageEmbedding` avec `Qdrant/clip-ViT-B-32-vision` (dim 512, licence MIT) pour la vectorisation d'images et `Qdrant/clip-ViT-B-32-text` pour la vectorisation des requêtes textuelles vers l'espace visuel, comparé à `jinaai/jina-clip-v1` (dim 768). Ces modèles fonctionnent en local sur CPU via ONNX Runtime sans nécessiter de GPU volumineux.
2. **Choix du modèle textuel (MiniLM vs BGE-M3) :**
   - `paraphrase-multilingual-MiniLM-L12-v2` (384 dimensions) est conservé et benchmarké face à BGE-M3 : il offre un compromis vitesse/mémoire optimal sur CPU d'atelier (latence d'inférence < 25 ms, empreinte mémoire < 500 Mo) tout en assurant 86.7 % de Recall@5 lorsqu'il est couplé à BM25 Okapi.
3. **Méthode de fusion multimodale :**
   - Reciprocal Rank Fusion (RRF, $k=60$) : Permet d'additionner les rangs normalisés des résultats textuels et des résultats visuels sans biais d'échelle de scores, garantissant une intégration sans doublon.
4. **Gestion de PostgreSQL et MinIO :**
   - Mise à disposition d'une configuration Docker Compose standardisée couplée à une couche d'abstraction logicielle garantissant la compatibilité locale continue (SQLite / Système de fichiers local) tout en permettant le basculement transparent vers PostgreSQL et MinIO via variables d'environnement.
