# GUIDE D'UTILISATION ET SCÉNARIO DE DÉMONSTRATION — MAINTiDOC

**Projet :** MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI 5IIR — Groupe G4, Centre Orangers)  
**Date :** Novembre 2026  

---

## 1. Démarrage Rapide

### 1.1 Lancer l'Application Web Streamlit (Plateforme Principale)
Dans votre terminal PowerShell ou Bash :
```powershell
streamlit run app.py
```
> Ouvrez votre navigateur sur `http://localhost:8501`.

### 1.2 Lancer le Serveur API REST (FastAPI)
Dans un second terminal :
```powershell
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```
> Documentation Swagger interactive accessible sur `http://127.0.0.1:8000/docs`.

### 1.3 Exécuter l'Intégralité des Tests Unitaires & d'Intégration
```powershell
python -m pytest tests/ -v
```
> **Résultat certifié : 77 passed in ~34 s (100% de réussite)**

---

## 2. Navigation dans les 8 Espaces de Travail

1. **📊 1. Dashboard & Supervision :**
   Consultez en direct les compteurs réels du système : 42 documents, 268 fragments indexés dans Qdrant, 68 figures extraites, état des services (Qdrant, BM25, LangGraph, MCP, GMAO) et répartition graphique du corpus.

2. **📁 2. Gestion Documentaire :**
   Glissez-déposez n'importe quel manuel PDF industriel. Suivez la barre de progression réelle (PyMuPDF -> Découpage 750 car. -> FastEmbed 384d -> Qdrant). Consultez le tableau récapitulatif des métadonnées constructeurs.

3. **💬 3. Assistant RAG & Citations :**
   Le cœur opérationnel du dialogue technique.
   - Choisissez un manuel spécifique ou activez la recherche transverse multi-manuels.
   - Cliquez sur une suggestion rapide ou saisissez votre question.
   - Obtenez une réponse technique sourcée avec citations de pages `[Manuel, Page X]` et affichage automatique des schémas associés à la page citée.

4. **🔬 4. Explorateur Multimodal :**
   Inspectez en détail les fragments et visualisez la fusion de scores (Dense vs BM25 vs RRF). Parcourez la galerie haute résolution des 68 figures techniques extraites des manuels avec zoom interactif.

5. **📈 5. Évaluation & Métriques :**
   Consultez le banc d'essai expérimental mesuré sur 20 requêtes industrielles (Recall@5 = 86.7%, MRR@10 = 0.833, 100% de réponses sourcées, 0% hallucination). Cliquez sur le bouton pour réexécuter le protocole en direct.

6. **📥 6. Collecteur de Corpus :**
   Recherchez et filtrez des manuels constructeurs certifiés (Grundfos, KSB, Twin Busch, Atlas Copco).

7. **🤖 7. Centre Agentique LangGraph :**
   Visualisez la topologie du graphe multi-agents. Saisissez une question pour observer en temps réel la séquence d'exécution des 6 agents spécialisés (Router -> Retrieval -> Vision -> Technical Expert -> Maintenance -> Validation) avec calcul des latences nœud par nœud.

8. **📋 8. Interventions GMAO & Tickets :**
   Consultez le registre des interventions passées issu de la base SQLite GMAO. Visualisez les tickets en attente de validation et agissez en tant que Superviseur grâce aux boutons **Valider l'intervention** ou **Rejeter la proposition** (*Human-in-the-Loop*).

---

## 3. Scénario de Démonstration Officiel pour le Jury d'Ingénieurs

Voici le fil conducteur recommandé pour une présentation technique de 10 à 15 minutes devant le jury :

### Étape 1 : Présentation du Dashboard (Espace 1)
- Montrez la haute fidélité du tableau de bord (thème sombre ardoise et bleu nuit).
- Soulignez que tous les chiffres proviennent de la base de données réelle (268 points dans Qdrant, 68 figures).

### Étape 2 : Démonstration du RAG Hybride & Citations de Pages (Espace 3)
- Cliquez sur la suggestion : *"Quelles sont les huiles de lubrification recommandées dans le Tableau 4 ?"*
- Montrez la citation exacte : `[Manuel Pompes Centrifuges Summit 2196, Page 15]`.
- Montrez la précision de la recherche hybride qui retrouve immédiatement le Tableau 4 avec un score de 1.0.

### Étape 3 : Démonstration Multimodale & Localisation Visuelle (Espace 3 ou 7)
- Posez la question : *"Où se trouve la vis de purge du compresseur ?"*
- Montrez que le système extrait la réponse textuelle ET affiche automatiquement le schéma technique haute résolution de la cuve et du robinet de purge (`manuel_compresseur_twinbusch_p11_fig1.jpeg`).

### Étape 4 : Démonstration de la Comparaison Multi-Documents (Espace 3)
- Posez la question : *"Compare les consignes de maintenance de la pompe Summit et du compresseur Twin Busch"*.
- Montrez la synthèse comparative structurée en tableau avec citations distinctes pour chaque équipement et absence garantie d'extrapolation.

### Étape 5 : Démonstration de l'Abstention Justifiée (Anti-Hallucination) (Espace 3 ou 7)
- Posez la question piège : *"Quelle est la consommation d'un réacteur Boeing 777 ?"*
- Montrez que le système détecte immédiatement l'équipement hors domaine, refuse d'extrapoler et affiche un message d'abstention explicite (0 % d'hallucination).

### Étape 6 : Démonstration de l'Orchestration LangGraph (Espace 7)
- Exécutez une demande de ticket dans le Centre Agentique : *"Créer un ticket pour fuite d'huile sur la pompe Summit"*.
- Montrez le cheminement des agents : `RouterAgent -> RetrievalAgent -> MaintenanceAgent -> TechnicalExpertAgent -> ValidationAgent`.

### Étape 7 : Démonstration Human-in-the-Loop GMAO (Espace 8)
- Basculez sur l'Espace 8 : le ticket préparé apparaît avec le statut `EN_ATTENTE_VALIDATION`.
- Cliquez sur le bouton vert **✅ Valider l'intervention** : le ticket passe instantanément à l'état `VALIDE` avec horodatage et signature du superviseur.
