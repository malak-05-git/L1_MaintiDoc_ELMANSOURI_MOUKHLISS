# FEUILLE DE ROUTE ACADÉMIQUE ET INDUSTRIELLE — MAINTiDOC

**Projet :** MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR — Groupe G4, Centre Orangers)  
**Date :** Novembre 2026  

---

## 1. Bilan d'Avancement par Phase du Projet

```mermaid
flowchart TD
    S1["Semaine 1 : Cadrage & Corpus de Base (40 Docs)"] --> S2["Semaine 2 : Ingestion, Qdrant & Sécurité ACL"]
    S2 --> S3["Semaine 3 : Vision VLM & Validation de Preuves"]
    S3 --> S4["Semaine 4 : RAG Multi-Documents Réels, LangGraph & MCP"]
    S4 --> FUT["Perspectives Industrielles : IoT & Edge Deployment"]
    
    style S1 fill:#10B981,stroke:#059669,color:#fff
    style S2 fill:#10B981,stroke:#059669,color:#fff
    style S3 fill:#10B981,stroke:#059669,color:#fff
    style S4 fill:#3B82F6,stroke:#1D4ED8,color:#fff
    style FUT fill:#64748B,stroke:#475569,color:#fff
```

### ✅ Semaine 1 : Cadrage, Corpus & Inventaire
- Définition du périmètre : Pompes centrifuges et compresseurs d'air industriels.
- Rédaction de l'inventaire officiel de 40 documents synthétiques (`corpus/inventaire.csv`).
- Matrice des 20 colonnes de métadonnées et cas particuliers (scans dégradés, contradictions de voyants, attaques par injection de prompts).

### ✅ Semaine 2 : Ingestion Multimodale, Vector Store & ACL
- Ingestion native PyMuPDF et OCR 300 DPI pour les documents numérisés.
- Découpage documentaire (750 car. / overlap 100 car.) avec sanctuarisation des tables d'alarmes.
- Vectorisation locale FastEmbed multilingue ONNX (dim 384) et indexation Qdrant.
- Matrice de sécurité ACL (`techniciens_pompes`, `techniciens_compresseurs`, `responsables`) appliquée en *pre-retrieval*.
- Première API REST FastAPI et première interface Streamlit.

### ✅ Semaine 3 : Vision Industrielle, VLM & Preuves (Grounding)
- Gabarits de prompts YAML versionnés (`answer_v1`, `visual_analysis_v1`, `evidence_check_v1`, `ticket_draft_v1`).
- Analyseur visuel des pupitres de commande PC-100/200 et CA-100/200.
- Contrôleur de preuve et détection des contradictions de couleur de voyants.
- Neutralisation des injections de prompt dans les fiches de sécurité.

### ✅ Semaine 4 (Livrée) : RAG Multi-Documents Réels, LangGraph, MCP & Plateforme SaaS
- Ingestion de **deux véritables manuels industriels complets** : Summit 2196 (57 pages) et Twin Busch TWKL-200 (15 pages).
- Extraction et catalogage de **68 figures techniques haute résolution**.
- Implémentation du moteur **Hybrid Search** (Dense Vector + BM25 Okapi avec Reciprocal Rank Fusion RRF).
- Implémentation de la **synthèse comparative multi-documents** sans extrapolation.
- Implémentation du **système multi-agents LangGraph** avec 6 agents spécialisés et StateGraph exécutable.
- Serveur d'outils normalisé **Model Context Protocol (MCP)** avec 7 outils exposés.
- Base de données relationnelle **GMAO SQLite** (`data/gmao.db`) avec historique et tickets.
- Gestionnaire de tickets de maintenance avec schéma Pydantic et approbation **Human-in-the-Loop**.
- Refonte complète de la plateforme **Streamlit en 8 espaces de travail industriels**.
- Enrichissement de l'API REST FastAPI avec 14 endpoints documentés.
- Suite de tests portée à **77 tests pytest validés à 100 %**.

---

## 2. Perspectives et Évolutions Futures

1. **Interconnexion IoT et Télémétrie Temps Réel :**
   Intégration d'un connecteur MQTT pour remonter en direct les vibrations des paliers de la pompe Summit et la pression du compresseur Twin Busch, déclenchant automatiquement des alertes préventives dans l'espace de supervision.
2. **Déploiement Edge & Conteneurisation Docker :**
   Création d'une image Docker multi-stage optimisée (Python 3.11-slim + ONNX runtime CPU) pour déploiement sur passerelles industrielles d'usine sans connexion Internet obligatoire.
3. **Connecteur SAP PM / IBM Maximo :**
   Passage de la base de simulation SQLite GMAO vers une passerelle d'API REST standardisée OData pour synchronisation bidirectionnelle avec les systèmes ERP d'entreprise.
