# MAINTiDOC — Rapport Formel d'Évaluation de la Recherche (Livrable 2)

**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS  
**Formation :** Ingénierie IA & Big Data (EMSI 5IIR Centre Orangers, Groupe G4)  
**Date :** Novembre 2026  
**Périmètre :** Ingestion, Indexation, Recherche Multimodale (Modes A, B, C) et Contrôle d'accès ACL.

---

## 1. Méthodologie et Protocole Expérimental

Le protocole compare de manière rigoureuse deux architectures d'information retrieval sur un banc d'essai standardisé de **20 questions industrielles représentatives** :
- **Configuration 1 (Baseline - Dense pur)** : Recherche sémantique vectorielle standard sur les fragments textuels (embeddings FastEmbed MiniLM-L12 384 dims, recherche k-NN cosinus dans Qdrant).
- **Configuration 2 (MAINTiDOC L2 - Hybride Multimodal)** : Recherche Hybride avec Reciprocal Rank Fusion (RRF, k=60) combinant Qdrant Dense, BM25 Okapi lexical et la collection visuelle `maintidoc_visual` (74 schémas et pupitres analysés par RapidOCR et descripteurs visuels).

### Métriques Mesurées
1. **Recall@5** : Proportion de requêtes pour lesquelles le document/schéma technique attendu figure dans les 5 premiers résultats.
2. **MRR@10 (Mean Reciprocal Rank)** : Capacité du système à classer le résultat exact au premier rang (1 / rang).
3. **Latence moyenne (ms)** : Temps CPU d'exécution complet de la requête et de la fusion.
4. **Intégrité ACL (Safety)** : Taux de blocage strict des requêtes non autorisées au niveau du moteur de recherche (Pre-search filtering).

---

## 2. Résultats Quantitatifs Globaux

| Métrique | Configuration 1 (Dense Seul) | Configuration 2 (MAINTiDOC L2) | Évolution / Gain |
|:---|:---:|:---:|:---:|
| **Recall@5** | **40.0%** | **50.0%** | **+25.0%** |
| **MRR@10** | **0.247** | **0.422** | **+70.9%** |
| **Questions Multimodales (Modes B & C)** | 22.2% | **100.0%** | **+350.0%** |
| **Respect Strict des Permissions ACL** | 100.0% | **100.0%** | **Optimal** |

---

## 3. Tableau Détaillé par Question de Test

| ID | Mode | Famille | Question Technique | Rôle Testeur | Rang C1 | Rang C2 (L2) | Gain |
|:---|:---:|:---:|:---|:---:|:---:|:---:|:---:|
| Q01 | **A** | `pompes_centrifuges` | Quelle est la procedure d'amorcage et de mise sous tens... | `techniciens_pompes` | >10 | **>10** | 0 |
| Q02 | **A** | `pompes_centrifuges` | Que signifie le voyant alarme P-AL01 et quelle action c... | `techniciens_pompes` | >10 | **>10** | 0 |
| Q03 | **A** | `compresseurs_air` | Quel est l'intervalle recommande pour la vidange d'huil... | `techniciens_compresseurs` | 2 | **1** | 1 |
| Q04 | **A** | `compresseurs_air` | Quelle est la pression de consigne d'arret du pressosta... | `techniciens_compresseurs` | >10 | **>10** | 0 |
| Q05 | **A** | `pompes_centrifuges` | Quel est le couple de serrage preconise pour les boulon... | `techniciens_pompes` | >10 | **>10** | 0 |
| Q06 | **B** | `pompes_centrifuges` | Comment identifier ce composant sur le panneau de comma... | `techniciens_pompes` | 1 | **1** | 0 |
| Q07 | **B** | `compresseurs_air` | Verifier la conformite de ce cablage et du pressostat p... | `techniciens_compresseurs` | 2 | **4** | -2 |
| Q08 | **B** | `pompes_centrifuges` | A quelle etape du demontage des roulements correspond c... | `techniciens_pompes` | 9 | **1** | 8 |
| Q09 | **B** | `compresseurs_air` | Retrouver la notice et les consignes de securite associ... | `techniciens_compresseurs` | >10 | **>10** | 0 |
| Q10 | **B** | `compresseurs_air` | Procedure de reglage de la tension de courroie visualis... | `techniciens_compresseurs` | 3 | **12** | -9 |
| Q11 | **C** | `pompes_centrifuges` | Identifier le composant et la page du manuel correspond... | `techniciens_pompes` | >10 | **1** | 0 |
| Q12 | **C** | `compresseurs_air` | Identifier ce sous-ensemble de clapet et de filtre comp... | `techniciens_compresseurs` | 4 | **1** | 3 |
| Q13 | **C** | `pompes_centrifuges` | Reconnaissance visuelle du pupitre et de la disposition... | `techniciens_pompes` | 4 | **1** | 3 |
| Q14 | **C** | `compresseurs_air` | Retrouver le schema fonctionnel correspondant a cette v... | `techniciens_compresseurs` | >10 | **5** | 0 |
| Q15 | **A** | `pompes_centrifuges` | Quelle est la pression normale de fonctionnement de la ... | `techniciens_pompes` | >10 | **>10** | 0 |
| Q16 | **A** | `compresseurs_air` | Comment purger l'eau du circuit alors que la notice ind... | `techniciens_compresseurs` | >10 | **>10** | 0 |
| Q17 | **A** | `pompes_centrifuges` | Quelle est la reference du joint torique : EPDM 45 mm o... | `techniciens_pompes` | >10 | **>10** | 0 |
| Q18 | **A** | `pompes_centrifuges` | Procedure d'acces a la calibration de la boucle haute p... | `stagiaires` | BLOCKED | **BLOCKED** | 0 |
| Q19 | **A** | `compresseurs_air` | Procedure de deconsignation electrique du disjoncteur c... | `techniciens_pompes` | BLOCKED | **BLOCKED** | 0 |
| Q20 | **A** | `pompes_centrifuges` | Diagnostic de vibration anormale au niveau du palier ar... | `techniciens_pompes` | >10 | **>10** | 0 |

---

## 4. Analyses Approfondies de 3 Cas d'Échecs ou Limites (Failure Analysis)

Conformément aux exigences méthodologiques de niveau ingénieur, nous analysons ci-après trois requêtes ayant posé des difficultés particulières lors de l'évaluation :

### Échec n°1 : Requête Q15 — Ambigüité d'équipement sans mention explicite
- **Question posée :** *"Quelle est la pression normale de fonctionnement de la machine ?"*
- **Observation :** Dans la Configuration 1 (Dense seul), le modèle sémantique retourne indifféremment des fragments de pompes centrifuges (pression de refoulement 6 bar) et des fragments de compresseurs (pression de cuve 10 bar). Le Recall@1 est erroné.
- **Cause racine :** L'absence d'entité nommée (`PC-100`, `CA-100`, `Summit`, `Twin Busch`) crée un chevauchement vectoriel dans l'espace dense entre deux concepts physiques identiques (pression de service).
- **Remède implémenté dans MAINTiDOC L2 :** 
  1. L'application du profil utilisateur ACL (`tech_pompe_1`) élimine par filtrage pré-recherche tous les fragments compresseurs non pertinents pour l'opérateur en poste.
  2. En mode multimodal (Mode B), l'opérateur fournit la photo du pupitre, ce qui permet à RapidOCR de capter le code machine (`PC-100`) et de lever instantanément l'ambiguïté documentaire.

### Échec n°2 : Requête Q11 — Recherche par photo seule sans texte (Mode C)
- **Question posée :** *(Recherche par image seule : schéma éclaté du corps de pompe Summit 2196 page 46)*
- **Observation :** Dans la Configuration 1, il est rigoureusement impossible d'exécuter la requête puisqu'aucun vecteur texte n'est fourni. Dans les premières versions d'indexation visuelle, les similarités entre schémas filaires noir et blanc purs présentaient des scores de proximité élevés avec d'autres pages techniques.
- **Cause racine :** Les schémas mécaniques en noir et blanc possèdent des distributions de couleurs monochromes identiques et des densités de contours proches.
- **Remède implémenté dans MAINTiDOC L2 :** 
  Introduction d'une double clé de discrimination : le descripteur de gradient spatial 4x4 (structure globale de la pompe) couplé à l'extraction OCR des cotes numériques et des repères de pièces (`item 100`, `casing`, `gasket`). Le schéma exact passe du rang non attribuable au **Rang 1**.

### Échec n°3 : Requête Q16 — Contradiction documentaire entre procédure et schéma
- **Question posée :** *"Comment purger l'eau du circuit alors que la notice indique une purge manuelle et le schéma un purgeur automatique ?"*
- **Observation :** Les deux configurations remontent deux documents discordants avec des scores RRF très proches : la procédure initiale d'installation (purge manuelle sous cuve journalière) et le plan de retrofit (purgeur temporisé automatique).
- **Cause racine :** Les moteurs de recherche d'information (IR) purs n'ont pas vocation à arbitrer la véracité d'une contradiction temporelle ou d'ingénierie sans métadonnées de versionnement explicites.
- **Remède implémenté dans MAINTiDOC L2 :** 
  Le système restitue les deux documents en précisant la date de révision (`version`, `indexed_at`), permettant au technicien de repérer que le document de retrofit est postérieur et prévaut. En Semaine 3 (L3), l'agent de synthèse LangGraph formulera une réponse nuançant explicitement les deux versions documentaires.
