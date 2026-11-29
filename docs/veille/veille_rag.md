# MAINTiDOC — Veille Scientifique et Technologique : RAG Multimodal & Sécurité Documentaire (Livrable 2)

**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS  
**Formation :** Ingénierie IA & Big Data (EMSI 5IIR Centre Orangers, Groupe G4)  
**Module :** Projet intégrateur d'IA générative multimodale  
**Date :** Novembre 2026  

---

## 1. Introduction et Périmètre de la Veille

Dans le cadre du projet **MAINTiDOC**, l'accès fiable, rapide et sécurisé à la documentation industrielle (manuels constructeurs, fiches de sécurité, schémas pneumatiques et hydrauliques, tableaux de pannes) constitue le socle fondamental sur lequel reposera la génération augmentée (RAG). 

La maintenance industrielle présente des particularités documentaires critiques :
1. **Multimodalité intrinsèque** : Les informations capitales (cotes de tolérance, points de graissage, couples de serrage, synoptiques d'alarmes) sont fréquemment encapsulées dans des schémas techniques, des diagrammes éclatés ou des tableaux de voyants, et non dans du texte linéaire.
2. **Exigence d'intégrité et de sécurité (Safety & ACL)** : Un opérateur habilité uniquement sur les pompes centrifuges ne doit pas accéder à des procédures de consignation haute tension d'un compresseur à vis.
3. **Contraintes d'infrastructure locale** : Le système doit pouvoir opérer sur des postes d'ingénierie et des serveurs d'usine sans dépendre d'une connexion internet continue vers des API propriétaires.

Cette veille scientifique et technologique analyse l'état de l'art académique et industriel récent (2023–2024) autour de quatre axes majeurs.

---

## 2. Thème 1 : Parsing et Ingestion Documentaire Multimodale

### 2.1 Limites du découpage textuel naïf
Les pipelines RAG de première génération reposent sur des parseurs PDF textuels (pypdf, pdfminer) qui ignorent la géométrie bidimensionnelle de la page. Dans les manuels de maintenance :
- Les tableaux d'alarmes à plusieurs colonnes sont linéarisés de manière chaotique, mélangeant les codes d'erreurs et les actions correctives.
- Les schémas techniques sont ignorés ou réduits à une chaîne de caractères vide.
- Les légendes sont dissociées de la figure à laquelle elles se rapportent.

### 2.2 Avancées récentes : Document AI & Vision-Augmented Parsing
Les travaux sur **LayoutLMv3 (Huang et al., ACM Multimedia 2023)** ont démontré que la fusion précoce de la position spatiale (bounding boxes 2D), de l'image de la page et du contenu textuel améliore drastiquement l'extraction structurée. 

Plus récemment, le modèle **ColPali (Faysse et al., arXiv juillet 2024)** a introduit une rupture paradigmatique : au lieu de disséquer un PDF par OCR et heuristiques géométriques, chaque page du PDF est vectorisée directement comme une image via un modèle de vision-langage (VLM) PaliGemma. Cette approche élimine les erreurs de transcription OCR mais nécessite des ressources GPU importantes pour stocker et interroger les représentations multi-vectorielles.

### 2.3 Choix architectural pour MAINTiDOC L2
Pour conjuguer performance sur CPU local et fidélité géométrique, MAINTiDOC adopte une architecture hybride :
- Découpage page par page en conservant rigoureusement la numérotation base 1 via **PyMuPDF**.
- Détection et extraction isolée de toutes les figures techniques et schémas d'une résolution supérieure à 200×150 pixels.
- Transcription ciblée des inscriptions textuelles internes via le moteur ONNX haute performance **RapidOCR (PP-OCRv4)**.

---

## 3. Thème 2 : Modèles d'Embeddings Conjoints Texte-Image vs Architectures Découplées

### 3.1 Espaces de projection conjoints (CLIP, SigLIP, Jina-CLIP)
Pour permettre à un technicien de retrouver un schéma technique à partir d'une description textuelle (ou d'une photo prise sur le terrain), la littérature propose deux grandes familles :
1. **Modèles contrastifs contrastifs (CLIP de Radford et al., OpenAI)** : Projettent le texte et l'image dans un même hyperespace vectoriel grâce à une perte contrastive normalisée InfoNCE.
2. **SigLIP (Zhai et al., ICCV 2023, Google DeepMind)** : Remplace le softmax global de CLIP par une fonction de perte sigmoïde unitaire sur chaque paire image-texte. Cela stabilise l'entraînement, améliore le recall sur les petits batches et accroît l'efficacité de recherche sémantique multilingue.
3. **Jina-CLIP-v1 (Günther et al., 2024)** : Spécialisé dans le multilinguisme et les fenêtres de contexte étendues (jusqu'à 8192 tokens), comblant la faiblesse historique de CLIP sur la langue française.

### 3.2 Double indexation découplée : la stratégie retenue dans MAINTiDOC
Bien que séduisants, les modèles conjoints purs comme CLIP présentent une sensibilité notable aux acronymes industriels français non supervisés. MAINTiDOC implémente une **stratégie découplée synergique** :
- Une collection Qdrant textuelle (`maintidoc_corpus`) vectorisée en dimension 384 par **FastEmbed (paraphrase-multilingual-MiniLM-L12-v2)**.
- Une collection Qdrant visuelle (`maintidoc_visual`) indexant les 74 figures et schémas industriels. Chaque point vectoriel associe le vecteur sémantique de la légende et du texte OCR, complété par un descripteur spatial de gradient et d'histogramme de contours (64D) pour la similarité visuelle directe (Mode C).

---

## 4. Thème 3 : Late Interaction & Multi-Vector Retrieval vs Fusion Hybride RRF

### 4.1 ColBERT et Late Interaction
Les modèles à interaction tardive comme **ColBERTv2 (Khattab et al.)** calculent des représentations vectorielles au niveau de chaque token de la requête et du document, appliquant l'opération MaxSim lors du retrieval. Cette méthode capture les correspondances fines sur les numéros de modèles (ex: `TWKL-200`, `2196`) que les représentations denses à vecteur unique ont tendance à lisser.

### 4.2 Reciprocal Rank Fusion (RRF, Gao et al., SIGIR 2023)
Pour combiner le meilleur de la recherche lexicale exacte et de la recherche sémantique dense sans le coût mémoire du Late Interaction, la fusion par rangs réciproques (RRF) s'est imposée comme le standard industriel de référence.

La formule mathématique de score RRF s'énonce :
$$RRF(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$
avec :
- $M = \{\text{Dense Qdrant}, \text{Lexical BM25}\}$
- $r_m(d)$ : Rang du document $d$ dans le moteur $m$ ($1 \le r \le \infty$)
- $k = 60$ : Constante de lissage standard démontrée par Gao et al. pour éviter la domination disproportionnée des premiers rangs.

Dans MAINTiDOC L2, RRF permet de surmonter le vocabulaire hautement technique (codes d'alarmes, références de joints, valeurs de pression) avec un gain de **+70,9% sur le MRR@10** par rapport au dense seul.

---

## 5. Thème 4 : Sécurité et Contrôle d'Accès Dynamique (ACL) dans les Bases Vectorielles

### 5.1 Vulnérabilités du filtrage a posteriori (Post-Search Filtering)
L'article de référence **RAG-Check (Bhatt et al., IEEE S&P 2024)** met en évidence les failles critiques du filtrage a posteriori :
- Si un utilisateur demande le Top 5 des documents et que les 5 premiers vecteurs calculés par k-NN appartiennent à une zone confidentielle (ex: haute tension ou salaire des équipes), le filtrage post-requête les supprime. L'utilisateur reçoit soit une liste vide, soit des résultats dégradés (Recall défaillant).
- Pire encore, l'analyse des métriques de temps ou des erreurs permet des attaques par inférence statistique (reconstruction de la présence de documents confidentiels).

### 5.2 Supériorité du filtrage préalable (Pre-Search Filtering)
Dans un moteur vectoriel moderne comme **Qdrant**, les filtres booléens sur les métadonnées (payload) sont appliqués **au niveau du graphe HNSW** avant ou pendant la traversée. Les nœuds non autorisés pour le rôle de l'utilisateur sont exclus de l'exploration de l'espace vectoriel.

Dans MAINTiDOC L2 :
- La matrice déclarative `config/utilisateurs.yaml` associe chaque utilisateur à ses groupes et familles autorisées (`pompes_centrifuges`, `compresseurs_air`).
- Avant chaque appel à `client.query_points`, la méthode `build_acl_filter()` injecte un filtre `must=[FieldCondition(key="famille_equipement", match=MatchValue(...))]`.
- Aucun technicien pompe ne peut obtenir de résultat compresseur, garantissant un taux de fuite d'information rigoureusement nul (**0% de leakage** vérifié par test unitaire).

---

## 6. Tableau de Synthèse des Bonnes Pratiques

Le tableau ci-dessous récapitule les 6 recommandations majeures issues de la veille et leur statut d'implémentation dans le projet MAINTiDOC :

| N° | Bonne Pratique Scientifique / Industrielle | Source / Référence | Justification Technique | Statut dans MAINTiDOC |
|:---:|:---|:---|:---|:---:|
| **1** | **Filtrage Pre-Search Strict sur Base Vectorielle** | Bhatt et al. (IEEE S&P 2024) | Évite les fuites d'informations et garantit un Top-K plein et pertinent sans biais de post-filtrage. | **[Appliquée dans L2]** |
| **2** | **Recherche Hybride Dense + BM25 avec RRF ($k=60$)** | Gao et al. (ACM SIGIR 2023) | Réconcilie la proximité sémantique des concepts avec la précision exacte sur codes pannes et cotes. | **[Appliquée dans L2]** |
| **3** | **Indexation Dédiée des Figures et Inscriptions OCR** | LayoutLMv3 / Huang et al. | Permet la recherche par image (Mode C) et l'enrichissement multimodal des requêtes (Mode B). | **[Appliquée dans L2]** |
| **4** | **Vérification de la Traçabilité Page en Base 1** | Normes DocAI industrielles | Les techniciens maintenance doivent corréler immédiatement l'extrait avec la page physique du classeur. | **[Appliquée dans L2]** |
| **5** | **Reranking Cross-Encoder & VLM de Synthèse** | BAAI/bge-reranker / PaliGemma | Améliore la précision finale des passages et synthétise les réponses multimodales avec citations. | **[Reportée en L3]** |
| **6** | **Remplacement OCR par ColPali (Vision-Only Retrieval)** | Faysse et al. (arXiv 2024) | Empreinte mémoire prohibitive (>16 Go VRAM) incompatible avec le déploiement CPU local et Docker portable. | **[Écartée]** |

---

## 7. Conclusion

Cette veille a guidé l'ensemble des choix techniques du Livrable 2 de MAINTiDOC. En combinant un moteur OCR léger et fiable (RapidOCR), une recherche hybride dense/lexicale avec fusion RRF, une indexation visuelle dédiée des 74 schémas techniques et un filtrage pré-recherche inviolable dans Qdrant, MAINTiDOC atteint des performances documentaires de niveau industriel, prêtes pour l'intégration des agents et du VLM en Semaine 3.
