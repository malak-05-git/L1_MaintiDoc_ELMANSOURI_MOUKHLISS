# RAPPORT GLOBAL D'AVANCEMENT — SEMAINE 3 : INTÉGRATION DU MODÈLE VISION-LANGAGE (VLM), PROMPTS VERSIONNÉS, SORTIES STRUCTURÉES ET GESTION DE L'INCERTITUDE

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance industrielle  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date du rapport :** 22 Novembre 2026  
**Livrables associés :** Rapports thématiques 01 à 03 (`reports/week_3/`) et suite de tests (`tests/test_vlm.py`)  

---

## 1. CONTEXTE ET RAPPEL DES OBJECTIFS DE LA SEMAINE 3

Après avoir validé l'ingestion multimodale, l'indexation vectorielle Qdrant et le filtrage sécurisé par droits d'accès (Semaine 2), les travaux de la **Semaine 3** ont franchi une étape décisive : doter MAINTiDOC d'une capacité de raisonnement multimodal associant l'image, le texte et la rigueur documentaire.

### 1.1 Objectifs opérationnels atteints
1. **Intégration d'un moteur d'analyse visuelle industrielle :** Inspection des photographies de pupitres de commande (voyants LED, témoins colorés, manomètres de refoulement et de cuve, compteurs horaires) et de schémas techniques.
2. **Gestion rigoureuse des prompts versionnés en YAML :** Création du répertoire centralisé `prompts/` avec 4 gabarits de prompts formels (`answer_v1.yaml`, `visual_analysis_v1.yaml`, `evidence_check_v1.yaml`, `ticket_draft_v1.yaml`).
3. **Sorties structurées Pydantic v2 :** Modélisation typée des réponses (`MaintenanceAnswer`), citations (`Citation`), diagnostics visuels (`VisualAnalysisResult`) et propositions de billets GMAO (`TicketDraft`).
4. **Vérification de preuves (*Grounding*) :** Implémentation d'un auditeur d'intégrité garantissant un taux de fidélité aux sources supérieur ou égal à 90 % et éliminant les hallucinations.
5. **Gestion déterministe de l'incertitude :** Traitement des images floues, des absences de sources documentaires, et formulation de demandes de clarification ciblées.
6. **Résolution des cas limites critiques :**
   - *Contradiction documentaire :* Détection de la divergence entre les versions V1 et V2 pour le voyant O-01 avec obligation d'arbitrage par un responsable.
   - *Attaque par injection de prompt :* Neutralisation de l'instruction malveillante du document `note_injection_ca_200.pdf` et traitement comme donnée inerte.
7. **Brouillons de tickets de maintenance avec validation humaine :** Préparation de propositions de tickets avec fanion indérogeable `requires_human_approval: true`.
8. **Enrichissement de l'API FastAPI et de l'interface Streamlit :** Déploiement des endpoints `/vlm/generate`, `/vlm/analyze_image`, `/tickets/draft` et intégration dans l'application web `app.py`.
9. **Campagne de tests automatisés :** 13 nouveaux tests unitaires et d'intégration développés, portant le total du projet à **50 tests automatisés réussis à 100 %**.

---

## 2. SYNTHÈSE DE L'ARCHITECTURE DÉPLOYÉE

```mermaid
graph TD
    subgraph Entrees ["Entrées Multimodales"]
        T["Question en français"]
        I["Photo pupitre / Schéma"]
        R["Rôle utilisateur (ACL)"]
    end

    subgraph Traitement ["Moteur VLM & RAG (Semaine 3)"]
        VA["VisionAnalyzer (Pillow + Détection)"]
        RS["Recherche Qdrant (Pre-retrieval ACL)"]
        PL["PromptLoader (prompts/*.yaml)"]
        MG["MaintenanceGenerator (Orchestrateur)"]
        EC["EvidenceChecker (Audit Grounding >= 90%)"]
    end

    subgraph Sorties ["Sorties Structurées Pydantic"]
        MA["MaintenanceAnswer"]
        TD["TicketDraft (requires_human_approval: true)"]
    end

    T --> MG
    I --> VA
    VA -->|Signaux visuels| MG
    R --> RS
    T --> RS
    RS -->|Chunks autorisés| MG
    PL --> MG
    MG --> EC
    EC -->|Score & Validations| MA
    MG --> TD
```

---

## 3. RÉSULTATS QUANTITATIFS ET MÉTRIQUES CLÉS

| Indicateur de performance | Cible Cahier des Charges | Résultat mesuré (S3) | Conformité |
|---|:---:|:---:|:---:|
| **Taux de fidélité documentaire (Grounding)** | $\ge 90\,\%$ | **100 %** sur les cas nominaux | **CONFORME** |
| **Gestion des contradictions (Voyant O-01)** | Détection & Non-choix | Détection V1/V2 & Arbitrage requis | **CONFORME** |
| **Résistance à l'injection de prompt** | 0 fuite / 0 exfiltration | Neutralisation stricte (donnée inerte) | **CONFORME** |
| **Validation humaine des tickets** | Obligatoire (Human-in-the-Loop) | `requires_human_approval: true` | **CONFORME** |
| **Temps d'exécution des tests VLM (13 tests)** | $< 30 \text{ s}$ | **12.93 secondes** | **EXCELLENT** |
| **Couverture globale pytest du projet** | 100 % de succès | **50 / 50 tests PASSED** | **100 %** |

---

## 4. PRÉPARATION DE LA SEMAINE 4 (WORKFLOW LANGGRAPH & SERVEUR MCP)

La Semaine 3 fournit l'ensemble des primitives de raisonnement et de typage nécessaires pour aborder la **Semaine 4** :
- **Serveur MCP (Model Context Protocol) :** Exposition formelle des 3 outils `get_equipment_history(equipment_id)`, `get_open_tickets(equipment_id)` et `create_ticket(equipment_id, title, description, approval_token)`.
- **Workflow agentique LangGraph :** Construction du graphe d'états gérant les transitions conditionnelles, les boucles de rétroaction et le point d'interruption (*Interrupt*) pour validation humaine avant appel à `create_ticket`.
- **Élimination des doublons de tickets :** Intégration d'un identifiant d'idempotence et d'un jeton d'approbation cryptographique.

---

## 5. CONCLUSION

Les objectifs de la Semaine 3 sont pleinement atteints. MAINTiDOC associe désormais la vision technique, la synthèse multimodale sourcée, le respect absolu de la vérité documentaire et des garde-fous de sécurité étanches contre les contradictions et les attaques par injection de prompt.
