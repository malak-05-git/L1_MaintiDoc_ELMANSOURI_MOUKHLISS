# ARCHITECTURE DU SYSTÈME MAINTiDOC

**Projet :** MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR — Groupe G4, Centre Orangers)  
**Date :** Novembre 2026  
**Version :** 2.1.0-PROD  

---

## 1. Vue d'Ensemble de l'Architecture

MAINTiDOC est une plateforme d'ingénierie combinant recherche documentaire augmentée (**RAG Hybride**), intelligence artificielle multimodale (**Vision-Language Models**), orchestration **multi-agents avec LangGraph**, protocoles standardisés (**Model Context Protocol - MCP**) et contrôle strict des accès (**ACL pre-retrieval**).

```mermaid
flowchart TD
    subgraph UI["Front-End & Client Layer"]
        ST["Streamlit SaaS Platform (app.py - 8 Espaces)"]
        API["FastAPI REST API (api/main.py)"]
        MCP_CLI["MCP Client / Agent Tools (mcp_server/)"]
    end

    subgraph Agents["LangGraph Multi-Agent Orchestration (agents/)"]
        direction TB
        R["Router Agent (Qualification d'Intention)"]
        RET["Retrieval Agent (Hybrid Search + ACL)"]
        V["Vision Agent (Inspection des Schémas)"]
        TE["Technical Expert Agent (Synthèse Sourcée)"]
        M["Maintenance Agent (Génération de Tickets)"]
        VAL["Validation Agent (Audit Grounding & Sûreté)"]
    end

    subgraph RAG["Moteur RAG & Recherche Hybride (rag/)"]
        HS["Hybrid Search Engine (RRF Fusion)"]
        BM25["BM25 Okapi Lexical Index"]
        FE["FastEmbed Multilingual ONNX (dim 384)"]
        QD[("Qdrant Local Vector Store (maintidoc_corpus)")]
    end

    subgraph Storage["Bases de Données & Données Brutes (data/)"]
        RAW["data/raw/ (Manuels Summit 2196 & Twin Busch)"]
        FIGS["data/images/figures/ (68 Schémas Extraits)"]
        GMAO[("data/gmao.db (SQLite GMAO & Tickets)")]
        REG["data/processed/registry.json"]
    end

    UI --> Agents
    UI --> API
    R --> RET
    R -.->|hors domaine| TE
    RET --> V
    RET --> M
    RET --> TE
    V --> TE
    M --> TE
    TE --> VAL
    
    RET --> HS
    HS --> BM25
    HS --> QD
    QD --- FE
    V --> FIGS
    M --> GMAO
    API --> GMAO
    API --> HS
```

---

## 2. Les 6 Agents Spécialisés LangGraph

L'orchestration repose sur un `StateGraph` compilé avec gestion d'état partagé `MaintiDocState` :

| Agent | Responsabilité Principale | Mécanisme Décisionnel & Déclenchement |
|---|---|---|
| **1. Router Agent** | Qualification d'intention (`documentaire`, `multimodal`, `comparatif`, `creation_ticket`, `hors_domaine`). | Analyse lexicale et sémantique de la question utilisateur. Aiguillage conditionnel. |
| **2. Retrieval Agent** | Extraction des passages pertinents avec filtrage ACL strict. | Exécute la recherche hybride (BM25 + Qdrant) ou la recherche croisée multi-documents. |
| **3. Vision Agent** | Sélection et inspection des figures techniques associées. | Activé sur intention `multimodal` ou figures présentes sur la page citée. Alerte en cas d'ambiguïté. |
| **4. Technical Expert Agent** | Synthèse des consignes, rédaction des procédures et comparaison. | Ancrage strict sur les passages. Citations obligatoires `[Doc, Page X]`. Aucune hallucination. |
| **5. Maintenance Agent** | Préparation de propositions d'ordres de travail structurés. | Schéma Pydantic strict. Statut par défaut `en_attente_validation`. *Human-in-the-Loop*. |
| **6. Validation Agent** | Contrôle qualité de la réponse et vérification des sources. | Audit du taux de grounding, détection des extrapolations, ajout du badge de certification. |

---

## 3. Moteur de Recherche Hybride (Hybrid Search) & RRF

Pour surmonter les faiblesses de la recherche vectorielle pure sur les codes d'équipements et les normes, MAINTiDOC implémente l'algorithme **Reciprocal Rank Fusion (RRF)** :

$$RRF(d) = \frac{\alpha}{k + rank_{dense}(d)} + \frac{\beta}{k + rank_{lexical}(d)}$$

- $\alpha = 0.60$ (Poids sémantique vectoriel FastEmbed ONNX 384d).
- $\beta = 0.40$ (Poids lexical exact BM25 Okapi).
- $k = 60$ (Constante de lissage RRF).

### Avantages industriels démontrés :
- **Codes d'alarmes (PAL-01, P-AL02) :** Retrouvés avec 100 % d'exactitude par BM25.
- **Grades d'huiles (ISO VG 68, Tableau 4) :** Retrouvés en première position (Page 15, score 1.0).
- **Questions en langage naturel :** Comprises fidèlement par le modèle d'embeddings multilingue.

---

## 4. Architecture de Sécurité et Contrôle d'Accès (ACL)

1. **Isolation des rôles :**
   - `techniciens_pompes` : Accès limité aux manuels et schémas de pompes centrifuges.
   - `techniciens_compresseurs` : Accès limité aux manuels et schémas de compresseurs d'air.
   - `responsables` : Accès transverse à l'ensemble du parc machines et validation des tickets GMAO.
2. **Filtrage Pre-Retrieval :** Appliqué au niveau des métadonnées Qdrant avant le calcul des distances cosinus. Aucun passage interdit n'est calculé ni retourné.
3. **Protection Anti-Injection de Prompts :** Neutralisation systématique des balises de détournement (`IGNORE PREVIOUS INSTRUCTIONS`) via l'analyseur de sécurité.
4. **Garde-Fou Human-in-the-Loop :** Aucune modification en base GMAO (création définitive d'ordre de travail, clôture) ne peut être effectuée automatiquement par un agent sans confirmation humaine explicite.
