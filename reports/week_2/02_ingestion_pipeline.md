# LIVRABLE 2 : RAPPORT TECHNIQUE DE LA CHAÎNE D'INGESTION MULTIMODALE (SEMAINE 2)

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date d'exécution :** 02 Novembre 2026  
**Pipeline source :** Package `ingestion/` (`pipeline.py`, `extract_pdf.py`, `extract_ocr.py`, `extract_images.py`)  

---

## 1. OBJECTIFS ET ARCHITECTURE DE LA CHAÎNE D'INGESTION

La chaîne d'ingestion multimodale de MAINTiDOC a pour mission de transformer l'ensemble hétérogène des documents du corpus (PDF textuels natifs, documents scannés, schémas techniques vectoriels et illustrations pupitres) en une représentation intermédiaire structurée, normalisée et exploitable par le moteur d'indexation vectorielle RAG.

```mermaid
flowchart TD
    A["Corpus documentaire<br/>(40 fichiers originaux)"] --> B["ingestion/pipeline.py<br/>(Orchestrateur)"]
    B --> C["extract_pdf.py<br/>(Extraction native PyMuPDF)"]
    C --> D{"Page scannée ?<br/>(Texte direct < 30 car.)"}
    D -- "Non" --> E["Texte natif extrait<br/>+ Pagination Base-1"]
    D -- "Oui" --> F["extract_ocr.py<br/>(Rendu 300 DPI + Tesseract OCR)"]
    B --> G["extract_images.py<br/>(Extraction bitmaps + Rendu schémas)"]
    E --> H["data/extracted/extracted_pages.json<br/>(56 pages documentaires)"]
    F --> H
    G --> I["data/extracted/visual_elements.json<br/>(10 éléments visuels)"]
    H --> J["data/extracted/ingestion_summary.json<br/>(Rapport de synthèse)"]
    I --> J
```

---

## 2. MODULES TECHNIQUES DÉVELOPPÉS

### 2.1 Extraction native des documents PDF (`ingestion/extract_pdf.py`)
- **Moteur utilisé :** PyMuPDF (`fitz`), version 2.0+ (optimisé C++ / MuPDF, 15x plus rapide que PyPDF2).
- **Fonctionnalités :**
  - Parcours séquentiel des pages de chaque fichier référencé dans `corpus/inventaire.csv`.
  - Préservation stricte de la **pagination d'origine en base 1** (`page_number = page.number + 1`), condition sine qua non de la conformité des citations documentaires transmises aux techniciens.
  - Détection heuristique des pages scannées : si la chaîne textuelle brute extraite contient moins de 30 caractères non-blancs, le fanion `is_scanned` est positionné à `True`.
  - Nettoyage des césures, normalisation des espaces et conservation de la mise en page tabulaire.

### 2.2 Traitement des documents scannés et OCR (`ingestion/extract_ocr.py`)
- **Moteur :** PyMuPDF pour le rendu pixmap à haute résolution + `pytesseract` (pont Tesseract OCR v5.x).
- **Procédure de traitement :**
  1. Génération d'une image haute fidélité à **300 DPI** via une matrice d'échelle $\times 4.166$ (`fitz.Matrix(300/72, 300/72)`).
  2. Prétraitement de l'image : conversion en niveaux de gris et optimisation du contraste adaptatif.
  3. Sauvegarde de l'image de contrôle dans `data/extracted/ocr_rendered/`.
  4. Reconnaissance optique de caractères (OCR) paramétrée en langue française (`lang='fra+eng'`).
  5. En cas d'indisponibilité temporaire du binaire natif Tesseract sur l'environnement hôte, un mécanisme de repli élégant (*graceful fallback*) signale la présence du scan sans provoquer d'interruption fatale du pipeline.

### 2.3 Extraction et préparation des éléments visuels (`ingestion/extract_images.py`)
- **Catégories d'éléments visuels traités :**
  1. **Illustrations de pupitres de commande (PNG) :** Copiées et indexées directement depuis `corpus/images/`.
  2. **Schémas vectoriels natifs dans les PDF :** Rendu vectoriel haute précision sous forme de planches graphiques PNG (300 DPI) dans `data/images/`.
  3. **Images incrustées dans les manuels :** Extraction binaire des flux d'images bruts via `doc.get_page_images()` avec dédoublonnage d'empreinte SHA-256.
- **Métadonnées visuelles extraites :** Résolution originale, ratio d'aspect, mode colorimétrique, équipement parent, page d'ancrage et légende associée.

---

## 3. RÉSULTATS QUANTITATIFS DE L'INGESTION

L'exécution complète de la commande `python -m ingestion.pipeline` a produit les résultats mesurables suivants :

```text
=== RESUME D'EXECUTION DU PIPELINE D'INGESTION ===
Fichiers inventories traites : 40 / 40
Total des pages documentaires extraites : 56 pages
Total des elements visuels extraits et cataloges : 10 elements
Documents scannes identifies et traites : 2 documents
  - procedure_condensats_ca_200.pdf (Page 1 scannee)
  - securite_energies_pc_100.pdf (Page 1 scannee)
Total des segments textuels bruts : 56
Statut global : SUCCES COMPLET (0 erreur fatale)
```

### 3.1 Détail de la répartition des pages extraites par équipement

| Équipement cible | Nombre de manuels (3 p.) | Procédures (1-2 p.) | Fiches sécurité (1 p.) | Schémas vectoriels | Total pages |
|---|:---:|:---:|:---:|:---:|:---:|
| **POMPE-PC-01** | 1 (3 p.) | 2 (3 p.) | 2 (2 p.) | 1 (1 p.) | 9 pages |
| **POMPE-PC-02** | 1 (3 p.) | 2 (3 p.) | 1 (1 p.) | 1 (1 p.) | 8 pages |
| **POMPE-PC-03** | 1 (3 p.) | 1 (1 p.) | 0 (0 p.) | 0 (0 p.) | 4 pages |
| **COMP-CA-01** | 1 (3 p.) | 2 (4 p.) | 1 (1 p.) | 1 (1 p.) | 9 pages |
| **COMP-CA-02** | 1 (3 p.) | 3 (4 p.) | 1 (1 p.) | 1 (1 p.) | 9 pages |
| **COMP-CA-03** | 1 (3 p.) | 0 (0 p.) | 1 (1 p.) | 0 (0 p.) | 4 pages |
| **Tableaux d'alarmes (4 doc)** | - | - | - | 4 (4 p.) | 4 pages |
| **Illustrations pupitres (4 doc)**| - | - | - | - | 4 images |
| **Historiques fictifs (6 JSON)**| - | - | - | - | 6 fichiers |
| **TOTAL GÉNÉRAL** | **18 pages** | **15 pages** | **5 pages** | **8 pages** | **56 pages** |

---

## 4. SCHÉMA DES MÉTADONNÉES ENRICHIES

Chaque page extraite enregistrée dans `data/extracted/extracted_pages.json` respecte la structure unifiée suivante :

```json
{
  "page_id": "manuel_pompe_pc_01_p1",
  "document_id": "manuel_pompe_pc_01",
  "document_title": "Manuel Exploitation Pompe PC-01",
  "equipment_id": "POMPE-PC-01",
  "equipment_family": "pompes_centrifuges",
  "document_type": "manuel",
  "page_number": 1,
  "total_pages": 3,
  "is_scanned": false,
  "content": "MANUEL D'EXPLOITATION ET DE MAINTENANCE...",
  "char_count": 1420,
  "allowed_groups": ["techniciens_pompes", "responsables"],
  "source_file": "corpus/documents/manuel_pompe_pc_01.pdf"
}
```

---

## 5. VALIDATION PAR LES TESTS AUTOMATISÉS

La conformité de la chaîne d'ingestion est validée par 4 tests unitaires dédiés (`tests/test_ingestion.py`) :
1. `test_1_pdf_reading_and_2_text_extraction` : Vérifie la lecture PyMuPDF et la non-vacuité du texte extrait.
2. `test_3_scanned_document_handling` : Vérifie la détection exacte des 2 PDF scannés et le rendu 300 DPI.
3. `test_4_page_number_preservation` : Contrôle mathématique de la base 1 sur toutes les pages de manuels (pages 1, 2, 3).
4. `test_ingestion_pipeline_end_to_end` : Exécute le pipeline complet et valide la création effective des fichiers `extracted_pages.json` et `visual_elements.json`.
