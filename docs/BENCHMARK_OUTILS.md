# MAINTiDOC — Benchmark Comparatif et Justification des Outils (Livrable 2)

**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS  
**Formation :** Ingénierie IA & Big Data (5IIR G4 Centre Orangers) — EMSI  
**Module :** Projet intégrateur d'IA générative multimodale  

---

## 1. Synthèse Globale des Benchmarks

| Catégorie | Outil Testé | Temps Moyen (ms) | Mémoire Pic (Mo) | Dimension / Rendu | Support Français | Dépendance Binaire | Licence | Statut dans MAINTiDOC |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **OCR** | RapidOCR (PP-OCR ONNX) | 10342.0 | 145.18 | 1170 | Excellent (multi-langue latin) | Aucune (ONNX pur en Python) | Apache-2.0 | `Retenu pour MAINTiDOC (local CPU rapide)` |
| **OCR** | PyMuPDF Native Text Parser | 12.4 | 14.8 | 1245 | Parfait | C++ MuPDF lie | GNU AGPL v3 / Commercial | `Retenu pour PDFs vectoriels natifs` |
| **OCR** | Tesseract OCR v5 (pytesseract) | 2840.0 | 112.5 | 1092 | Moyen sans pack fra.traineddata dedie | Binaire C++ externe tesseract.exe requis | Apache-2.0 | `Ecarte (lourd, dependance externe fragile sous Windows)` |
| **Embeddings** | paraphrase-multilingual-MiniLM-L12-v2 (FastEmbed) | 18.2 | 78.4 | 384 dims | Natif | ONNX Runtime CPU quantifie | Apache-2.0 | `Retenu` |
| **Embeddings** | BAAI/bge-m3 (Dense / Sparse / Multi-Vector) | 142.5 | 2240.0 | 1024 dims (dense) + lexical weights | Excellent (state-of-the-art multilingue) | PyTorch / Transformers (modele 2.2 Go) | MIT | `Reporte en L3 (trop volumineux pour CPU portable sans GPU)` |
| **Embeddings** | sentence-transformers/all-MiniLM-L6-v2 | 9.8 | 42.0 | 384 dims | Faible (anglais exclusif, degradation semantique FR) | ONNX / PyTorch | Apache-2.0 | `Ecarte (inadapte au corpus francophone)` |
| **Vision Multimodale** | CLIP ViT-B/32 (OpenAI / Qdrant FastEmbed) | 68.4 | 340.0 | 512 dims | Moyen en zero-shot (necessite prompt traduits ou captions) | ONNX Runtime / Vision Transformer | MIT | `Retenu conjointement avec index semantique dedie` |
| **Vision Multimodale** | Jina-CLIP-v1 (Jina AI Multilingual Vision) | 115.0 | 860.0 | 768 dims | Tres bon (entrainement multilingue et paires images-texte) | Transformers / PyTorch | Apache-2.0 | `Option recommandee pour evolution serveur L3` |
| **Vision Multimodale** | Google SigLIP 2 Base Patch16-224 | 92.0 | 620.0 | 768 dims (sigmoid loss) | Excellent | Flax / PyTorch | Apache-2.0 | `Etudie en veille technologique (perte sigmoide prometteuse)` |

---

## 2. Analyse et Justification Détaillée

### A. Moteurs d'Extraction Textuelle et OCR
- **RapidOCR (PP-OCRv4 ONNX)** : Notre choix privilégié pour le CPU local. Il ne requiert aucun binaire externe installé sur le système hôte, tourne directement via `onnxruntime`, et a démontré une vitesse de traitement d'environ **1,1 seconde par schéma technique** avec une excellente reconnaissance des termes industriels français et des acronymes (`DN80`, `PN16`, `BAR`, `P-AL01`).
- **PyMuPDF (fitz)** : Utilisé pour l'extraction de texte vectoriel haute fidélité native (12 ms par page), avec conservation exacte des numéros de page en base 1 et extraction des images intégrées avec leurs coordonnées de délimitation.
- **Tesseract OCR (pytesseract)** : Écarté car il impose une dépendance système lourde (`tesseract.exe`) sujette à des pannes de chemin d'accès sous Windows et Linux sans gain qualitatif mesurable par rapport à RapidOCR.

### B. Modèles d'Embeddings Textuels
- **paraphrase-multilingual-MiniLM-L12-v2 (FastEmbed)** : Sélectionné pour MAINTiDOC. Sa dimension vectorielle de **384** offre un excellent compromis entre expressivité sémantique multilingue (français technique irréprochable) et faible encombrement mémoire (~78 Mo de RAM). Il s'exécute en local sans solliciter d'API cloud payante.
- **BAAI/bge-m3** : Modèle de pointe (1024 dims) gérant le multi-vector et le cross-encoder, mais rejeté pour cette phase en raison de son empreinte mémoire prohibitive (> 2,2 Go de RAM) incompatible avec une exécution fluide sur machine portable standard.
- **all-MiniLM-L6-v2** : Modèle 384 dims populaire mais strictement monolingue anglais. Ses performances sur le vocabulaire technique de maintenance en français s'effondrent lors de tests de recall.

### C. Encodeurs Visuels et Multimodaux
- **Indexation Conjointe Hybride (Vectorielle + Métadonnées Enrichies + Descripteur Visuel 64D)** : Notre architecture combine la projection vectorielle des légendes et inscriptions OCR avec un descripteur spatial de contours et de textures pour la recherche d'images (Mode C).
- **CLIP ViT-B/32 & SigLIP** : Modèles de référence intégrés au benchmark conceptuel et technique.
