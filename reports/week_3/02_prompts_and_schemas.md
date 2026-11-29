# LIVRABLE 2 (SEMAINE 3) : RAPPORT TECHNIQUE DES SCHÉMAS PYDANTIC ET SORTIES STRUCTURÉES

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date d'exécution :** Novembre 2026  
**Composants sources :** Module `vlm/schemas.py` et contrôleurs FastAPI `api/main.py`  

---

## 1. MODÉLISATION DES SORTIES STRICTES (PYDANTIC V2)

Conformément à la Section 7 du Cahier des Charges, les réponses fournies par MAINTiDOC ne sont jamais des blocs de texte libres non contraints. Elles sont rigoureusement sérialisées sous forme d'objets typés Pydantic v2 assurant l'interopérabilité avec les systèmes d'information industriels (GMAO) et les futurs workflows LangGraph (Semaine 4).

### 1.1 Schéma officiel `MaintenanceAnswer`

```python
class MaintenanceAnswer(BaseModel):
    status: Literal["answered", "needs_clarification", "contradiction_detected", "refusal_security", "uncertain"]
    answer: str
    citations: List[Citation]
    uncertainties: List[str]
    clarification_question: Optional[str] = None
    proposed_action: Optional[str] = None
    evidence_supported: bool = True
    grounding_score: float = Field(1.0, ge=0.0, le=1.0)
    is_contradictory: bool = False
    contradiction_details: Optional[str] = None
    prompt_injection_detected: bool = False
    model_version: str = "Qwen2.5-VL-7B-Instruct / FastEmbed RAG"
    prompt_version: str = "answer_v1.yaml"
```

### 1.2 Schéma des citations certifiées `Citation`

```python
class Citation(BaseModel):
    document_id: str
    page: int
    element_id: Optional[str] = None
    snippet: Optional[str] = None
```

Toute citation doit obligatoirement désigner un document effectivement récupéré lors de la passe RAG et faire référence à la numérotation physique en base 1.

---

## 2. MODÉLISATION DU BILLET D'INTERVENTION GMAO (`TicketDraft`)

Afin de préparer l'intégration des outils MCP en Semaine 4 sans enfreindre la règle de sécurité interdisant toute création autonome :

```python
class TicketDraft(BaseModel):
    ticket_id: Optional[str] = None
    equipment_id: str
    title: str = Field(..., max_length=100)
    description: str
    priority: Literal["FAIBLE", "MOYENNE", "ELEVEE", "CRITIQUE"]
    proposed_action: str
    proposed_by: str = "MAINTiDOC AI Assistant (Draft)"
    requires_human_approval: bool = True
    approval_token: Optional[str] = None
    status: Literal["DRAFT", "PENDING_APPROVAL", "APPROVED", "REJECTED"] = "DRAFT"
```

> [!IMPORTANT]
> Le fanion `requires_human_approval` est figé à `True` par défaut. Aucune écriture effective ne peut intervenir sans accord explicite et horodaté d'un technicien habilité ou d'un responsable.

---

## 3. VALIDATION EXPÉRIMENTALE VIA L'API REST

Trois nouveaux endpoints conformes aux schémas ont été déployés et testés dans [`api/main.py`](file:///c:/Users/DELL/Desktop/L1_MaintiDoc_ELMANSOURI_MOUKHLISS/api/main.py) :
1. `POST /vlm/generate` : Prend en entrée `VLMGenerateRequest` et produit une `MaintenanceAnswer` certifiée.
2. `POST /vlm/analyze_image` : Prend en entrée `VLMAnalyzeImageRequest` et restitue le `VisualAnalysisResult`.
3. `POST /tickets/draft` : Produit un `TicketDraft` sécurisé avec `requires_human_approval: true`.
