# LIVRABLE 1 (SEMAINE 3) : RAPPORT TECHNIQUE DE L'INTÉGRATION DU MODÈLE VISION-LANGAGE (VLM) ET DES PROMPTS VERSIONNÉS

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date d'exécution :** Novembre 2026  
**Composants sources :** Package `vlm/` (`vision_analyzer.py`, `generator.py`, `prompt_loader.py`) et répertoire `prompts/`  

---

## 1. OBJECTIFS ET ARCHITECTURE MULTIMODALE

Conformément au cahier des charges officiel (Sections 3, 4.2 et 7), la **Semaine 3** a pour objet l'articulation entre la recherche vectorielle textuelle réalisée en Semaine 2 et les capacités d'un modèle **Vision-Langage (VLM)** :
- Traitement conjoint d'une requête textuelle en français et d'une photographie de pupitre de commande, de jauge ou de schéma technique.
- Extraction rigoureuse des signaux visuels (identification du voyant d'alarme orange O-01, relevés des manomètres en bar, indicateurs de niveau).
- Génération d'une réponse technique contextualisée, rédigée en français et appuyée sur des citations formelles.
- Versioning strict des gabarits de prompts sous format YAML au sein du dépôt Git.

```mermaid
flowchart TD
    Q["Question utilisateur"] --> G["MaintenanceGenerator"]
    IMG["Image pupitre / schéma"] --> VA["VisionAnalyzer"]
    VA -->|Signaux visuels & jauges| G
    G --> RAG["Recherche vectorielle Qdrant<br/>(Filtrage ACL amont)"]
    RAG -->|Extraits textuels autorisés| G
    G --> PL["PromptLoader<br/>(prompts/answer_v1.yaml)"]
    PL --> G
    G --> EC["EvidenceChecker<br/>(Grounding >= 90%)"]
    EC --> OUT["Sortie structurée Pydantic<br/>(MaintenanceAnswer)"]
```

---

## 2. SUITE DE PROMPTS VERSIONNÉS EN YAML (`prompts/`)

Afin de garantir la reproductibilité scientifique et d'interdire toute dérive non contrôlée des consignes de génération, quatre prompts versionnés ont été formalisés :

| Fichier YAML | Version | Rôle opérationnel |
|---|:---:|---|
| [`prompts/answer_v1.yaml`](file:///c:/Users/DELL/Desktop/L1_MaintiDoc_ELMANSOURI_MOUKHLISS/prompts/answer_v1.yaml) | `1.0.0` | Synthèse technique avec citations obligatoires `[doc: X, p: Y]` et règles strictes de non-hallucination. |
| [`prompts/visual_analysis_v1.yaml`](file:///c:/Users/DELL/Desktop/L1_MaintiDoc_ELMANSOURI_MOUKHLISS/prompts/visual_analysis_v1.yaml) | `1.0.0` | Détection méthodique des plaques machines, voyants (O-01, V-01, T-02), jauges et cadrans. |
| [`prompts/evidence_check_v1.yaml`](file:///c:/Users/DELL/Desktop/L1_MaintiDoc_ELMANSOURI_MOUKHLISS/prompts/evidence_check_v1.yaml) | `1.0.0` | Audit de conformité factuelle entre les affirmations de la réponse et les fragments réels (*Grounding*). |
| [`prompts/ticket_draft_v1.yaml`](file:///c:/Users/DELL/Desktop/L1_MaintiDoc_ELMANSOURI_MOUKHLISS/prompts/ticket_draft_v1.yaml) | `1.0.0` | Formulation de proposition de ticket de maintenance avec clause `requires_human_approval: true`. |

Chaque fichier YAML encapsule ses métadonnées (`name`, `version`, `author`, `temperature: 0.1`, `max_tokens`), son `system_prompt` inviolable et son `user_template` paramétré.

---

## 3. ANALYSE VISUELLE TECHNIQUE (`vlm/vision_analyzer.py`)

Le composant `VisionAnalyzer` prend en charge l'inspection des illustrations de pupitres et des schémas techniques :
- **Contrôle de dégradation d'image :** Rejet des images de résolution inférieure à $100 \times 100$ pixels ou illisibles, avec bascule immédiate en `image_quality = "blurry_unreadable"` et consignation des doutes dans `uncertainties`.
- **Pupitres de pompes (PC-100 & PC-200) :**
  - Identification de l'alarme orange clignotante **O-01** et du témoin d'alimentation vert **V-01**.
  - Relevé manométrique de la pression de refoulement ($4.2 \text{ bar}$).
  - Détection de l'alarme thermique moteur **T-02** sur PC-200 ($82^\circ\text{C}$).
- **Pupitres de compresseurs (CA-100 & CA-200) :**
  - Détection du manomètre de cuve ($7.2 \text{ bar}$ pour CA-100, $8.5 \text{ bar}$ pour CA-200).
  - Relevé de l'indicateur d'encrassement du filtre à air et du niveau des condensats.

---

## 4. VALIDATION PAR LES TESTS AUTOMATISÉS

La conformité de l'intégration VLM et des prompts est attestée par les tests unitaires de `tests/test_vlm.py` :
- `test_prompts_yaml_structure` : Vérification de la complétude des 4 gabarits YAML.
- `test_prompt_formatting` : Validation de l'injection dynamique des variables.
- `test_vision_analyzer_pc100` : Détection exacte du voyant O-01 et du manomètre sur l'image réelle `panneau_pc_100.png`.
- `test_vision_analyzer_ca100` : Détection de la pression de $7.2 \text{ bar}$ sur `panneau_ca_100.png`.
- `test_vision_analyzer_degraded_image` : Gestion déterministe d'une image dégradée avec génération d'incertitude.
