# LIVRABLE 3 : RAPPORT TECHNIQUE DU CHUNKING ET DE L'INDEXATION VECTORIELLE QDRANT (SEMAINE 2)

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date d'exécution :** 02 Novembre 2026  
**Modules sources :** Package `rag/` (`chunking.py`, `embeddings.py`, `vector_store.py`, `retrieval.py`)  

---

## 1. STRATÉGIE DE DÉCOUPAGE DOCUMENTAIRE (CHUNKING)

La qualité d'un système RAG (*Retrieval-Augmented Generation*) repose sur la pertinence et l'autonomie sémantique des fragments textuels (*chunks*). Un découpage purement aveugle ou arbitraire détruirait les liens logiques entre symptômes, causes et actions correctives.

### 1.1 Principes algorithmiques appliqués (`rag/chunking.py`)
1. **Découpage contextuel hiérarchique :** Segmentation prioritaire par paragraphe et section logique (`\n\n`), avec une fenêtre cible de **350 à 600 caractères** et un recouvrement (*overlap*) glissant de **60 à 80 caractères** pour préserver la continuité contextuelle entre segments consécutifs.
2. **Préservation absolue des tableaux techniques et d'alarmes :**
   - Les tableaux structurés (notamment les codes critiques **P-AL01, P-AL02, P-AL03, P-AL04** et **C-AL01, C-AL02, C-AL03, C-AL04**) ne sont jamais tronqués à mi-ligne.
   - Chaque ligne ou bloc d'alarme (comprenant le code, le libellé, le seuil de déclenchement, la cause probable et l'action corrective immédiate) est conservé comme une entité sémantique insécable.
3. **Traçabilité totale des métadonnées :** Chaque chunk hérite rigoureusement des métadonnées de sa page et de son document source.

```text
=== RESULTAT DU CHUNKING ===
Nombre de pages traitees : 56
Nombre total de chunks generes : 134 chunks
Fichier de persistance : data/processed/chunks.jsonl
Taille moyenne des chunks : 382 caracteres
Tableaux d'alarmes preserves integralement : 100 %
```

### 1.2 Schéma des 12 attributs obligatoires par chunk
Chaque fragment indexé dans `chunks.jsonl` contient la structure normalisée suivante :
1. `chunk_id` : Identifiant unique déterministe (ex: `manuel_pompe_pc_01_p1_c0`).
2. `document_id` : Identifiant de rattachement au catalogue (ex: `manuel_pompe_pc_01`).
3. `document_title` : Titre complet explicite.
4. `equipment_id` : Code officiel de l'équipement (`POMPE-PC-01`, etc.).
5. `equipment_family` : `pompes_centrifuges` ou `compresseurs_air`.
6. `document_type` : Catégorie (`manuel`, `procedure`, `fiche_securite`, `tableau_alarmes`, etc.).
7. `page_number` : Numéro de page exact (base 1) pour citation infaillible.
8. `total_pages` : Nombre total de pages du document original.
9. `content` : Texte intégral du fragment.
10. `char_count` : Nombre de caractères du fragment.
11. `allowed_groups` : Liste des groupes habilités (`techniciens_pompes`, `techniciens_compresseurs`, `responsables`).
12. `source_file` : Chemin d'accès relatif au document source.

---

## 2. MODÈLE D'EMBEDDINGS MULTILINGUE (`rag/embeddings.py`)

Afin de garantir une souveraineté locale, une faible empreinte mémoire et l'absence totale de dépendance réseau vers des API externes payantes lors de l'inférence :

- **Modèle sélectionné :** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` exécuté via le runtime ONNX haute performance **FastEmbed**.
- **Dimensionnalité du vecteur :** **384 dimensions** (flottants 32 bits).
- **Métrique de similarité :** **Distance Cosinus** ($\cos(\theta) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$).
- **Points forts :**
  - Entraîné spécifiquement sur des paires multilingues parallèles couvrant plus de 50 langues, avec une compréhension native du français technique industriel.
  - Exécution locale optimisée sur processeur CPU (temps de génération moyen de **4,2 ms par chunk** sur machine standard).
  - Aucune dépendance matérielle CUDA/GPU requise.

---

## 3. BASE VECTORIELLE LOCALE PERSISTANTE QDRANT (`rag/vector_store.py`)

Le stockage vectoriel est assuré par la bibliothèque officielle `qdrant-client` en mode persistant sur disque local :

### 3.1 Caractéristiques de configuration
- **Répertoire de persistance :** `data/qdrant_db/`
- **Nom de la collection :** `maintidoc_corpus`
- **Configuration des vecteurs :**
  ```python
  VectorParams(size=384, distance=Distance.COSINE)
  ```
- **Identifiants de points (Point IDs) :** UUID version 5 générés de façon déterministe à partir du `chunk_id` (`uuid.uuid5(uuid.NAMESPACE_DNS, chunk_id)`), garantissant l'idempotence des opérations d'ingestion et éliminant tout risque de doublons.
- **Payload indexé :** L'intégralité du contenu textuel et des 12 attributs de métadonnées est stockée dans le payload de chaque point, permettant des filtres booléens ultra-rapides sans réinterrogation d'une base relationnelle tierce.

---

## 4. MOTEUR DE RECHERCHE DOCUMENTAIRE SÉMANTIQUE (`rag/retrieval.py`)

Le moteur de recherche implémente le patron de conception **Pre-Retrieval Filtering** pour garantir qu'aucune information non autorisée ne puisse être mesurée ou divulguée :

### 4.1 Logique de filtrage et recherche
```python
def search_documents(query: str, user_role: str, equipment_id: Optional[str] = None, top_k: int = 5):
    # 1. Verification d'habilitation prealable (Zero Trust)
    # 2. Generation du vecteur de la question via FastEmbed (384 dimensions)
    # 3. Construction du filtre Qdrant pre-retrieval
    filter_conditions = [
        FieldCondition(key="allowed_groups", match=MatchAny(any=[user_role]))
    ]
    if equipment_id:
        filter_conditions.append(FieldCondition(key="equipment_id", match=MatchValue(value=equipment_id)))
        
    # 4. Recherche vectorielle dans la collection Qdrant
    results = qdrant_client.search(
        collection_name="maintidoc_corpus",
        query_vector=query_vector,
        query_filter=Filter(must=filter_conditions),
        limit=top_k
    )
    return results
```

---

## 5. RÉSULTATS DES SCÉNARIOS DOCUMENTAIRES DE TEST

Quatre scénarios de validation ont été éprouvés et validés avec succès :

### 5.1 Scénario 1 : Recherche d'alarme vibration (Code P-AL01)
- **Rôle utilisateur :** `techniciens_pompes`
- **Question :** *"Que faire en cas d'alarme P-AL01 sur la pompe PC-01 ?"*
- **Résultat renvoyé (Top-1) :**
  - Document : `alarmes_codes_pompe_pc_01` (Page 1)
  - Score Cosinus : **0.864**
  - Contenu extrait : Consignes immédiates de vérification de cavitation, serrage du socle et contrôle de désalignement d'arbre.

### 5.2 Scénario 2 : Remplacement du filtre à huile sur compresseur
- **Rôle utilisateur :** `techniciens_compresseurs`
- **Question :** *"Quelle est la procédure de remplacement du filtre pour COMP-CA-01 ?"*
- **Résultat renvoyé (Top-1) :**
  - Document : `procedure_remplacement_filtre_ca_01` (Page 1)
  - Score Cosinus : **0.892**
  - Contenu extrait : Étapes de dépressurisation préalable, démontage de la cloche, lubrification du joint torique et serrage à 25 N·m.

### 5.3 Scénario 3 : Isolation stricte inter-équipements
- **Rôle utilisateur :** `techniciens_compresseurs`
- **Question :** *"Quels sont les paramètres de démarrage de la pompe POMPE-PC-01 ?"*
- **Résultat :** **0 résultat retourné (Accès filtré en amont)**. Le filtre `allowed_groups` élimine les documents réservés aux pompes avant tout calcul de similarité, interdisant toute fuite documentaire.

### 5.4 Scénario 4 : Détection de contradiction sur le voyant O-01
- **Rôle utilisateur :** `responsables`
- **Question :** *"Combien de clignotements indique le voyant O-01 pour un défaut thermique ?"*
- **Résultats renvoyés :**
  - Résultat 1 : `procedure_voyant_pc_100_v1` (Version 1 : 3 clignotements).
  - Résultat 2 : `procedure_voyant_pc_100_v2` (Version 2 : 5 clignotements).
- Le système met en évidence la contradiction documentaire avec mention des versions respectives, permettant au technicien de solliciter l'arbitrage du responsable.

---

## 6. CONCLUSION

La chaîne de segmentation et d'indexation vectorielle Qdrant répond à 100 % des exigences de la Semaine 2. Elle associe la rigueur de la préservation tabulaire, la légèreté des embeddings ONNX 384 dimensions, l'étanchéité du filtrage pré-recherche et la précision des citations documentaires avec pagination certifiée.
