# JOURNAL DES MODIFICATIONS FRONTEND (UI CHANGELOG)
## Refonte Visuelle Complète de l'Interface Streamlit de MAINTiDOC

**Date des modifications :** 23 Novembre 2026  
**Version logicielle :** 2.1.0-PROD (Interface v2.0)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR - G4)  

---

## 1. INVENTAIRE DES FICHIERS CRÉÉS ET MODIFIÉS

### A. Fichiers de Styles & Composants Développés
- `styles/theme.css` : Feuille de style globale (520 lignes) implémentant la palette officielle (`#101B2D`, `#172B4D`, `#367BF5`, `#18B6A4`, `#F4F7FB`, `#FFFFFF`, `#718096`), la typographie `Inter`, les ombres subtiles, le style de la sidebar, les cartes KPI, les bulles de dialogue RAG et les badges de statut.
- `components/__init__.py` : Initialisation du package de composants réutilisables.
- `components/kpi_cards.py` : Fonctions de rendu HTML pour la bannière Hero (`render_hero_banner`), les cartes KPI avec bordure d'accentuation et tendance delta (`render_kpi_card`), et les badges de statut (`render_badge`).
- `components/charts.py` : Module de génération de graphiques vectoriels haute performance avec Plotly (`create_document_distribution_chart`, `create_rag_comparison_chart`, `create_chunk_scores_chart`, `create_strategy_radar_chart`).
- `components/sidebar.py` : Composant de barre latérale moderne intégrant le logo vectoriel industriel, la navigation numérotée `01 — Dashboard` à `08 — Maintenance Management`, le sélecteur de rôle ACL et la carte d'état système en temps réel.
- `components/chat_ui.py` : Moteur de rendu conversationnel structuré en 6 blocs distincts et barre de progression dynamique des étapes réelles de calcul (`render_query_progress`, `render_structured_answer`).
- `components/agent_graph.py` : Composants de cartographie et de suivi de l'orchestration LangGraph (`render_agent_grid`, `render_state_graph_diagram`, `render_step_trace`).

### B. Fichiers Applicatifs Modifiés
- `app.py` : Refactorisation intégrale du point d'entrée Streamlit (626 lignes). Connexion propre aux singletons backend, élimination des affichages bruts par défaut, injection du CSS personnalisé et implémentation complète des 8 espaces de travail.

### C. Documentation et Livrables
- `UI_DESIGN.md` : Guide complet du système de design (Design System), palette chromatique, typographie, anatomie des composants.
- `UI_CHANGELOG.md` : Présent journal exhaustif des évolutions, des composants et des validations visuelles.

---

## 2. MODIFICATIONS DÉTAILLÉES PAR ESPACE DE TRAVAIL

### Page 01 — Dashboard & Supervision Globale
- **Avant :** Simples métriques textuelles Streamlit, graphiques barres natifs monochromes, absence d'en-tête immersif.
- **Après :**
  - Bannière Hero industrielle en dégradé bleu nuit avec lueur turquoise et statut live.
  - 6 Cartes KPI modernes avec icônes colorées, valeurs contrastées et badges de conformité (`Documents`, `Chunks Qdrant`, `Figures`, `Requêtes Session`, `Tickets GMAO`, `Banc de Tests 77/77`).
  - Graphique Donut Plotly de répartition du volume de pages entre documents synthétiques et manuels authentiques (Summit 2196 & Twin Busch).
  - Graphique radar Plotly illustrant la supériorité de la recherche hybride RRF sur 5 axes de performance.
  - Journal d'activité récent avec cartes d'historique de requêtes interactives.

### Page 02 — Document Management & Ingestion Multi-PDF
- **Avant :** Formulaire standard de fichier sans mise en valeur des métadonnées ni distinction visuelle claire des documents réels.
- **Après :**
  - Zone d'importation PDF modernisée (drag & drop) avec sélecteur de famille d'équipement et curseur de taille de chunk.
  - Onglet "Bibliothèque & Registre" présentant un tableau interactif stylisé et une grille de fiches techniques avec badges distinctifs : `CONSTRUCTEUR AUTHENTIQUE` (bleu nuit) vs `DOCUMENT SYNTHÉTIQUE` (gris ardoise).
  - Affichage clair des pages, chunks et figures extraites pour chaque document.

### Page 03 — AI Assistant & Citations Certifiées
- **Avant :** Zone de chat basique Streamlit, texte brut monolithique, schémas placés en dessous sans liaison contextuelle forte.
- **Après :**
  - Sélecteur de ciblage supérieur (choix du manuel ou recherche transverse multi-documents) avec toggle Recherche Hybride RRF.
  - 4 cartes de requêtes types cliquables (Huiles Tableau 4, Alignement cadran Summit, Purge condensats, Comparaison croisée Summit vs Twin Busch).
  - Barre de progression animée reflétant les 5 étapes réelles (Analyse $\rightarrow$ Recherche Hybride $\rightarrow$ Vision VLM $\rightarrow$ Synthèse $\rightarrow$ Contrôle de Grounding).
  - Réponse découpée en 6 blocs rigoureusement structurés :
    1. En-tête avec indice de confiance (Grounding %) et latence d'inférence.
    2. Réponse technique rédigée en français clair et professionnel.
    3. Pilules de citations avec numéros de pages vérifiés.
    4. Accordéon refermable contenant les passages textuels originaux du constructeur.
    5. Galerie de schémas techniques haute résolution associée à la machine inspectée.

### Page 04 — Multimodal Explorer & Schémas Techniques
- **Avant :** Liste brute d'images et champ texte basique.
- **Après :**
  - Module d'inspection des fragments avec calcul graphique Plotly comparant le score Dense Qdrant, le score BM25 et le score fusionné RRF.
  - Galerie interactive des 68 figures techniques (300 DPI) organisée en grille de 4 colonnes, avec filtre par manuel constructeur et recherche rapide par numéro de page ou mot-clé.

### Page 05 — RAG Analytics & Banc d'Essai
- **Avant :** Simples métriques statiques et tableau brut.
- **Après :**
  - 5 Cartes de métriques clés : Recall@5 (86.7%), MRR@10 (0.8333), Citations (100%), Abstention (100%), Latence (23 ms).
  - Graphique à barres groupées Plotly comparant directement la recherche vectorielle pure, la recherche lexicale pure et le RAG hybride MAINTiDOC.
  - Accordéon intégrant le rapport d'évaluation expérimental officiel complet (`reports/rag_evaluation_report.md`).
  - Bouton interactif permettant de ré-exécuter le banc d'essai sur les 20 requêtes industrielles en direct avec recalcul automatique.

### Page 06 — Corpus Collector & Console Web
- **Avant :** Liste de liens statiques sans hiérarchie.
- **Après :**
  - Console de recherche de catalogues constructeurs avec paramètres (équipement, type de ressource PDF/image, nombre limite, mots-clés).
  - Présentation des résultats sous forme de cartes élégantes avec constructeur certifié, catégorie, description et bouton d'action d'importation.

### Page 07 — AI Agents Center & Supervision LangGraph
- **Avant :** Schéma texte statique.
- **Après :**
  - 6 Cartes descriptives des agents du workflow (Router, Retrieval, Vision, Maintenance, Technical Expert, Validation) avec badges d'outils MCP associés et statut "Actif".
  - Diagramme officiel du `StateGraph` Mermaid avec style personnalisé et couleurs d'états.
  - Console interactive permettant de formuler une requête et d'observer le flux pas-à-pas : indicateurs d'intention, grounding, latence totale et ruban d'étapes (step pills) détaillant chaque agent intervenant.

### Page 08 — Maintenance Management & GMAO Connectée
- **Avant :** Liste basique de tickets sans distinction de statut ni cycle d'action clair.
- **Après :**
  - 5 Cartes KPI de supervision des ordres de travail (Total, En attente, Validés, Rejetés, Clôturés).
  - Fiches d'ordres d'intervention détaillées avec badges d'urgence colorés (URGENTE, HAUTE, MOYENNE, BASSE), équipement, diagnostic et actions recommandées.
  - **Mécanisme Human-in-the-Loop actif :** Boutons d'action `✅ Valider l'intervention`, `❌ Rejeter la proposition` et `🔒 Clôturer après travaux` modifiant en temps réel la base SQLite `data/gmao.db` et rafraîchissant dynamiquement l'interface.
  - Onglet historique affichant le registre complet des interventions antérieures.

---

## 3. VALIDATION VISUELLE IN-SITU ET CAPTURES D'ÉCRAN

Conformément à la règle impérative de validation visuelle, l'application a été exécutée sous Microsoft Edge (via le moteur d'automatisation Playwright) pour inspecter l'ensemble des 8 espaces et vérifier la réactivité des composants.

### Liste des Captures d'Écran Réalisées et Vérifiées

Toutes les captures d'écran haute résolution (1600 × 1050 px) ont été générées et sont stockées dans `reports/screenshots/` :

1. `reports/screenshots/page_01_dashboard.png` (284 562 octets) :  
   *Validation de la bannière Hero, des 6 cartes KPI, du graphique Donut Plotly et du diagramme radar de performance.*
2. `reports/screenshots/page_02_document_management.png` (290 075 octets) :  
   *Validation de la zone d'ingestion PDF, des curseurs de découpage et du tableau de bibliothèque avec badges.*
3. `reports/screenshots/page_03_ai_assistant.png` (289 684 octets) :  
   *Validation de la zone de chat industrielle, des 4 cartes de questions types et des sélecteurs de manuel.*
4. `reports/screenshots/page_03_ai_assistant_answered.png` (250 247 octets) :  
   *Validation de l'interactivité conversationnelle : réponse technique formulée, pilules de citations de pages, extraits originaux et schémas techniques haute résolution attachés.*
5. `reports/screenshots/page_04_multimodal_explorer.png` (299 816 octets) :  
   *Validation de l'inspecteur de fragments avec décomposition graphique des 3 scores et galerie des figures 300 DPI.*
6. `reports/screenshots/page_05_rag_analytics.png` (299 887 octets) :  
   *Validation des 5 cartes KPI analytiques, du graphique comparatif Plotly et du banc d'essai expérimental.*
7. `reports/screenshots/page_06_corpus_collector.png` (267 449 octets) :  
   *Validation de la console de recherche constructeur et des cartes de ressources.*
8. `reports/screenshots/page_07_ai_agents_center.png` (320 227 octets) :  
   *Validation de la grille des 6 agents, du diagramme de flux LangGraph et de la console d'exécution pas-à-pas.*
9. `reports/screenshots/page_08_maintenance_management.png` (312 449 octets) :  
   *Validation du tableau de bord GMAO avec les 5 KPI de statuts et les fiches d'ordres de travail.*
10. `reports/screenshots/page_08_maintenance_validated.png` (183 436 octets) :  
    *Validation de l'action Human-in-the-Loop : mise à jour instantanée du statut du ticket à `VALIDE` dans SQLite et affichage du badge turquoise.*

---

## 4. TESTS DE NON-RÉGRESSION BACKEND

- **Connexion Qdrant :** 268 chunks accessibles sans dérive de schéma.
- **Connexion SQLite GMAO :** Mise à jour atomique des statuts des tickets sans altération des enregistrements d'historique.
- **Moteur Hybride BM25 + FastEmbed :** Temps de réponse moyen de 23 ms préservé.
- **Agents LangGraph :** Exécution fluide des 6 agents avec respect strict du seuil de grounding.
- **API REST FastAPI :** Toujours opérationnelle sur le port 8000 avec ses 19 endpoints conformes.
