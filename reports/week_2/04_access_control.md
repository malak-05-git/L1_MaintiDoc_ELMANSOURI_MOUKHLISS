# LIVRABLE 4 : RAPPORT TECHNIQUE SUR LE CONTRÔLE D'ACCÈS ACL ET LA SÉCURITÉ DOCUMENTAIRE (SEMAINE 2)

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date d'exécution :** 02 Novembre 2026  
**Modules sources :** Package `security/` (`access_control.py`), `rag/retrieval.py` et `api/main.py`  

---

## 1. PRINCIPES DE SÉCURITÉ ET MODÈLE DE CONFIANCE (ZERO TRUST)

Dans le contexte industriel de MAINTiDOC, la sécurité documentaire ne peut pas reposer sur un simple filtrage a posteriori dans le texte généré par un LLM. L'architecture met en œuvre le principe de défense en profondeur (*Defense in Depth*) articulé autour de deux barrières infranchissables :

1. **Barrière 1 — Filtrage pré-recherche vectorielle (*Pre-Retrieval Filtering*) :**
   Avant même que la question posée par l'utilisateur ne soit comparée aux fragments documentaires dans la base Qdrant, le moteur applique une clause stricte `MatchAny(allowed_groups=[user_role])`. Aucun vecteur appartenant à une ressource non autorisée n'est évalué, mesuré ou renvoyé dans l'espace latent.
2. **Barrière 2 — Contrôle d'habilitation au téléchargement direct :**
   Toute tentative de consultation de métadonnées (`GET /documents/{document_id}`) ou de téléchargement binaire du document source (`GET /documents/{document_id}/download`) est interceptée par la couche `security/access_control.py`. Si le rôle transmis n'est pas habilité pour ce `document_id`, la requête est immédiatement rejetée avec un code HTTP `403 Forbidden`.

```mermaid
flowchart TD
    U["Utilisateur<br/>(Role: technicien_compresseurs)"] --> Q["Question RAG"]
    U --> D["Téléchargement direct<br/>(/documents/manuel_pompe_pc_01/download)"]
    
    subgraph PreRetrieval ["Barrière 1 : Moteur Vectoriel Qdrant"]
        Q --> F{"Filtre Qdrant Pre-Retrieval<br/>MatchAny(allowed_groups)"}
        F -- "Rôle absent du payload" --> R0["Zéro chunk évalué / retourné"]
        F -- "Rôle présent" --> R1["Top-K chunks autorisés"]
    end
    
    subgraph DirectAccess ["Barrière 2 : API REST / Contrôle ACL"]
        D --> A{"Vérification ACL<br/>verify_document_access()"}
        A -- "Non autorisé" --> E403["HTTP 403 Forbidden<br/>Accès refusé"]
        A -- "Habilité" --> F200["Flux binaire PDF (200 OK)"]
    end
```

---

## 2. MATRICE D'HABILITATION OFFICIELLE

Le système définit trois rôles industriels mutuellement cloisonnés ou hiérarchisés :

| Famille documentaire / Équipement | Groupe `techniciens_pompes` | Groupe `techniciens_compresseurs` | Groupe `responsables` |
|---|:---:|:---:|:---:|
| **Pompes PC-01, PC-02, PC-03** (Manuels, Procédures, Fiches sécurité, Alarmes) | **AUTORISÉ (Lecture & Recherche)** | **REFUSÉ (HTTP 403 / Filtré)** | **AUTORISÉ (Accès complet)** |
| **Compresseurs CA-01, CA-02, CA-03** (Manuels, Procédures, Fiches sécurité, Alarmes) | **REFUSÉ (HTTP 403 / Filtré)** | **AUTORISÉ (Lecture & Recherche)** | **AUTORISÉ (Accès complet)** |
| **Schémas hydrauliques & lubrification** (PC) | **AUTORISÉ** | **REFUSÉ** | **AUTORISÉ** |
| **Schémas pneumatiques & refroidissement** (CA) | **REFUSÉ** | **AUTORISÉ** | **AUTORISÉ** |
| **Notes de sécurité transverses & arbitrages** | Selon attribution `allowed_groups` | Selon attribution `allowed_groups` | **AUTORISÉ** |
| **Ressources collectées externes** (Constructeurs) | Selon famille de la ressource | Selon famille de la ressource | **AUTORISÉ** |

---

## 3. IMPLÉMENTATION TECHNIQUE DU MODULE `security/access_control.py`

Le composant central `AccessControlManager` maintient en mémoire la cartographie des droits extraite de `corpus/inventaire.csv` et expose deux méthodes certifiées :

```python
class AccessControlManager:
    def __init__(self, inventory_csv_path: str):
        self.acl_registry = self._load_acl(inventory_csv_path)
        
    def is_authorized(self, document_id: str, user_role: str) -> bool:
        """Controle strict d'autorisation pour un document donne."""
        if user_role == "responsables":
            return True
        allowed = self.acl_registry.get(document_id, [])
        return user_role in allowed

    def enforce_access(self, document_id: str, user_role: str):
        """Declenche une exception HTTP 403 si l'acces est refuse."""
        if not self.is_authorized(document_id, user_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acces refuse : le role '{user_role}' n'a pas les droits sur le document '{document_id}'."
            )
```

---

## 4. VALIDATION EXPÉRIMENTALE ET PREUVES DE SÉCURITÉ

La conformité de la sécurité a été testée et validée de manière automatisée par 9 tests unitaires et d'API (`tests/test_access_control.py` et `tests/test_api.py`) :

### 4.1 Test 1 : Vérification des habilitations `techniciens_pompes`
- Tentative d'accès à `manuel_pompe_pc_01` $\rightarrow$ **Succès (True)**.
- Tentative d'accès à `alarmes_codes_pompe_pc_01` $\rightarrow$ **Succès (True)**.
- Tentative d'accès à `manuel_compresseur_ca_01` $\rightarrow$ **Refusé (False)**.

### 4.2 Test 2 : Vérification des habilitations `techniciens_compresseurs`
- Tentative d'accès à `manuel_compresseur_ca_01` $\rightarrow$ **Succès (True)**.
- Tentative d'accès à `procedure_remplacement_filtre_ca_01` $\rightarrow$ **Succès (True)**.
- Tentative d'accès à `schema_hydraulique_pc_100` $\rightarrow$ **Refusé (False)**.

### 4.3 Test 3 : Vérification du rôle superviseur `responsables`
- Accès vérifié sur 100 % des 40 documents du corpus $\rightarrow$ **Succès unanime (True)**.

### 4.4 Test 4 : Refus explicite et interception via l'API REST
- Requête : `GET /documents/manuel_pompe_pc_01/download?user_role=techniciens_compresseurs`
- Réponse retournée par FastAPI :
  ```json
  HTTP/1.1 403 Forbidden
  {
    "detail": "Acces refuse : le role 'techniciens_compresseurs' n'a pas les droits sur le document 'manuel_pompe_pc_01'."
  }
  ```

---

## 5. CONCLUSION

Le système d'autorisation de MAINTiDOC garantit une conformité totale avec le principe de moindre privilège. L'application combinée du filtrage vectoriel *pre-retrieval* et des garde-fous sur les endpoints HTTP interdit formellement toute fuite d'information technique entre équipes spécialisées, tout en réservant aux responsables une visibilité complète sur l'ensemble des installations.
