# SYSTÈME DE DESIGN VISUEL (DESIGN SYSTEM) — MAINTiDOC
## Plateforme Intelligente d'IA pour la Maintenance Industrielle

**Projet :** MAINTiDOC  
**Sous-titre :** Intelligent Industrial Maintenance Platform  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR - Centre Orangers)  
**Version :** 2.1.0-PROD (Design System v2.0)  
**Public cible :** Ingénieurs maintenance, techniciens industriels, superviseurs d'usine, directeurs techniques  

---

## 1. VISION ET DIRECTION ARTISTIQUE

L'interface de **MAINTiDOC** a été conçue pour rompre radicalement avec l'esthétique par défaut des applications Streamlit (boutons gris, alignements basiques, manque de hiérarchie visuelle).  
Elle incarne les standards graphiques et ergonomiques des **logiciels SaaS industriels et plateformes d'IA d'entreprise de dernière génération** :

- **Élégance industrielle & Sûreté :** Un environnement visuel sobre, structuré et contrasté inspiré des interfaces de supervision SCADA et des centres de contrôle modernes.
- **Transparence algorithmique (Explainable AI) :** Des composants dédiés à la mise en valeur des citations de pages, des scores de pertinence (Dense vs BM25 vs RRF), des indices de confiance (Grounding) et des traces d'exécution pas-à-pas des agents.
- **Hiérarchie de l'information :** Bannières d'en-tête immersives, grilles de cartes KPI avec indicateurs de tendance, typographie soignée et graphiques interactifs vectoriels (Plotly).

---

## 2. PALETTE DE COULEURS OFFICIELLE

La palette chromatique est rigoureusement alignée sur le cahier des charges et le thème industriel :

| Rôle Visuel | Nom Chromatique | Code Hexadécimal | Exemple d'Application |
|---|---|:---:|---|
| **Fond Primaire Sombre** | Bleu nuit | `#101B2D` | Bannières Hero, en-tête de cartes, arrière-plan de sidebar |
| **Fond Secondaire Sombre** | Bleu marine | `#172B4D` | Dégradé de la sidebar, en-tête des tableaux |
| **Accent Électrique** | Bleu électrique | `#367BF5` | Boutons primaires, bordures actives, sélecteurs, barres de progression |
| **Accent Industriel / Sûreté** | Turquoise (Teal) | `#18B6A4` | Badges de validation, métriques optimales, fusion RRF, KPI clés |
| **Arrière-Plan Global** | Fond clair | `#F4F7FB` | Couleur d'arrière-plan de l'espace de travail principal |
| **Surfaces & Cartes** | Blanc pur | `#FFFFFF` | Cartes KPI, conteneurs de contenu, bulles de dialogue |
| **Texte Secondaire & Bords** | Gris ardoise | `#718096` | Sous-titres, libellés de métriques, séparateurs subtils |
| **Alerte & Attente (HITL)** | Jaune ambre | `#EAB308` | Badges de statut "En attente de validation", points d'attention |
| **Rejet / Alarme critique** | Rouge carmin | `#EF4444` | Badges de statut "Rejeté", alarmes critiques de pression |

---

## 3. TYPOGRAPHIE & ICONOGRAPHIE

- **Famille typographique principale :** `Inter`, `-apple-system`, `BlinkMacSystemFont`, `"Segoe UI"`, `Roboto`, sans-serif.
- **Famille typographique technique (code/citations) :** `JetBrains Mono`, `Consolas`, monospace.
- **Règles de hiérarchie :**
  - **Titres de bannière (Hero) :** 1.75rem / 800 (ExtraBold), interlettrage -0.03em.
  - **Titres de section :** 1.15rem / 700 (Bold), interlettrage -0.02em.
  - **Valeurs KPI :** 2.0rem / 800 (ExtraBold), interlettrage -0.04em, hauteur de ligne compacte.
  - **Corps de texte technique :** 0.95rem / 400 (Regular), hauteur de ligne 1.65.
  - **Badges et citations :** 0.72rem - 0.78rem / 700 (Bold), majuscules discrètes, chasse fixe pour les références machines (`DOC-PC-01`, `P-AL01`).
- **Iconographie :** Glyphes industriels vectoriels stylisés intégrés dans des conteneurs carrés arrondis (`border-radius: 8px`) avec opacité d'accentuation (10%).

---

## 4. ANATOMIE DES COMPOSANTS FRONTEND

### A. La Barre Latérale (Sidebar)
- **Boîte d'identité de marque (Brand Box) :**
  - Badge pulsant `⚡ INDUSTRIAL AI`.
  - Logotype typographique `MAINTiDOC` avec accentuation électrique sur `DOC`.
  - Sous-titre : `Intelligent Industrial Maintenance Platform`.
- **Navigation Numérotée (01 à 08) :**
  - `01 — Dashboard`
  - `02 — Document Management`
  - `03 — AI Assistant`
  - `04 — Multimodal Explorer`
  - `05 — RAG Analytics`
  - `06 — Corpus Collector`
  - `07 — AI Agents Center`
  - `08 — Maintenance Management`
  - Sélecteurs radios transformés en boutons interactifs avec effet hover et état sélectionné avec bordure électrique `#367BF5`.
- **Sélecteur de Rôle Métier (ACL) :**
  - Menu déroulant avec icônes de fonction : Responsable GMAO, Technicien Pompes, Technicien Compresseurs.
- **Carte d'État Système en Direct (Live Status Footer) :**
  - Points lumineux verts pulsants (`#18B6A4`) pour Qdrant (268 pts), RAG Hybride (RRF), LangGraph (6 agents), FastAPI (19 routes) et GMAO SQLite (HITL).

### B. Bannières Hero (`components/kpi_cards.py`)
Chaque page s'ouvre sur un bloc en dégradé `#101B2D` $\rightarrow$ `#172B4D` $\rightarrow$ `#1E3A8A` avec lueur diffuse turquoise, badge d'état système et horodatage dynamique.

### C. Cartes KPI Modernes (`components/kpi_cards.py`)
- Fond blanc avec bordure subtile `#E2E8F0` et bande d'accentuation verticale à gauche (bleue ou turquoise).
- Icône sur fond transparent teinté.
- Grand chiffre d'indicateur avec badge delta vert pour les taux de conformité.
- Effet d'élévation fluide au survol (`translateY(-3px)` + `box-shadow: 0 4px 12px rgba(16, 27, 45, 0.08)`).

### D. Visualisations Graphiques Plotly (`components/charts.py`)
- Remplacement intégral des graphiques natifs bruts par des figures Plotly vectorielles réactives.
- Graphique en anneau (Donut) pour la répartition des 42 documents et pages du corpus.
- Graphique à barres groupées comparant la recherche dense, lexicale et hybride.
- Diagramme radar illustrant les gains de la fusion RRF sur 5 axes industriels.
- Barres comparatives multi-scores (Dense vs BM25 vs RRF) pour l'inspection de fragments.

### E. Assistant Conversationnel Structuré (`components/chat_ui.py`)
- Barre de progression animée pendant le calcul, affichant les 5 étapes réelles (Analyse, Recherche Hybride, Vision, Synthèse, Validation).
- Boîte de réponse délimitée par une bordure gauche bleue électrique.
- Indice de confiance documentaire (Grounding Score) certifié en pourcentage.
- Badges de citations de pages au format monospace.
- Accordéon refermable contenant les extraits originaux vérifiés du constructeur.
- Galerie de schémas techniques haute résolution associée à la question.

### F. Centre de Supervision Multi-Agents (`components/agent_graph.py`)
- 6 cartes descriptives des agents (Router, Retrieval, Vision, Maintenance, Technical Expert, Validation) avec badges d'outils MCP associés.
- Diagramme interactif Mermaid représentant fidèlement le `StateGraph` compilé.
- Ruban de trace d'exécution pas-à-pas affichant chaque agent intervenant, son action et sa latence en millisecondes.

### G. Console GMAO & Workflow Human-in-the-Loop
- Badges d'état colorés : `EN ATTENTE VALIDATION` (ambre), `VALIDE` (turquoise), `REJETE` (rouge), `CLOTURE` (gris).
- Boutons interactifs primaires permettant au superviseur d'approuver ou rejeter une proposition en direct, avec mise à jour immédiate de la base SQLite `data/gmao.db` et rafraîchissement d'interface.
