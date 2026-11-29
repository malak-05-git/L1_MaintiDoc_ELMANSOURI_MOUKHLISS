"""
MAINTiDOC - Schemas Pydantic v2 pour les sorties structurees de l'assistant VLM.
Conforme a la Section 7 du Cahier des Charges officiel V2.
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class Citation(BaseModel):
    """Citation documentaire formelle pointant vers une page et un element reel."""
    document_id: str = Field(..., description="Identifiant unique du document source")
    page: int = Field(..., description="Numero de page d'origine (base 1)")
    element_id: Optional[str] = Field(None, description="Identifiant de figure, tableau ou section")
    snippet: Optional[str] = Field(None, description="Extrait textuel soutenant l'affirmation")


class VisualIndicator(BaseModel):
    """Etat d'un temoin ou voyant lumineux identifie sur un pupitre."""
    indicator_id: str = Field(..., description="Identifiant ou libelle du voyant (ex: O-01, V-01)")
    color: str = Field(..., description="Couleur detectee (orange, vert, rouge, bleu)")
    state: Literal["on", "off", "blinking", "unknown"] = Field("on", description="Etat operationnel")


class GaugeReading(BaseModel):
    """Releve de cadran, manometre ou indicateur numerique."""
    metric: str = Field(..., description="Grandeur physique mesuree (pression, temperature, debit)")
    value: float = Field(..., description="Valeur numerique relevee")
    unit: str = Field(..., description="Unite de mesure (bar, °C, m3/h, h)")


class VisualAnalysisResult(BaseModel):
    """Resultat de l'inspection visuelle technique par le VLM."""
    detected_equipment: Optional[str] = Field(None, description="Equipement industriel identifie")
    equipment_family: Optional[str] = Field(None, description="Famille machine (pompes ou compresseurs)")
    indicators: List[VisualIndicator] = Field(default_factory=list, description="Voyants detectes")
    gauge_readings: List[GaugeReading] = Field(default_factory=list, description="Mesures relevees")
    component_observations: List[str] = Field(default_factory=list, description="Composants mecaniques observes")
    image_quality: Literal["clear", "partially_readable", "blurry_unreadable"] = Field(
        "clear", description="Niveau de qualite et de lisibilite de l'image"
    )
    uncertainties: List[str] = Field(default_factory=list, description="Doutes ou elements visuels ambigus")


class MaintenanceAnswer(BaseModel):
    """Schema normalise de la reponse de l'assistant documentaire multimodal."""
    status: Literal["answered", "needs_clarification", "contradiction_detected", "refusal_security", "uncertain"] = Field(
        ..., description="Statut deterministe de la reponse"
    )
    answer: str = Field(..., description="Reponse technique en francais avec citations [Doc X, p. Y]")
    citations: List[Citation] = Field(default_factory=list, description="Citations documentaires verifiees")
    uncertainties: List[str] = Field(default_factory=list, description="Incertitudes documentaires ou visuelles")
    clarification_question: Optional[str] = Field(
        None, description="Demande de clarification si l'information est ambigue ou insuffisante"
    )
    proposed_action: Optional[str] = Field(None, description="Action corrective ou preventive preconisee")
    evidence_supported: bool = Field(True, description="Vrai si les citations soutiennent fidelement les faits")
    grounding_score: float = Field(1.0, ge=0.0, le=1.0, description="Taux d'affirmations formellement prouvees (0.0 a 1.0)")
    is_contradictory: bool = Field(False, description="Vrai si une divergence documentaire a ete identifiee")
    contradiction_details: Optional[str] = Field(None, description="Detail explicatif de la contradiction entre versions")
    prompt_injection_detected: bool = Field(False, description="Vrai si une consigne malveillante a ete neutralisee")
    model_version: str = Field("Qwen2.5-VL-7B-Instruct / FastEmbed RAG", description="Version du modele de synthese")
    prompt_version: str = Field("answer_v1.yaml", description="Version du prompt utilise")


class TicketDraft(BaseModel):
    """Proposition de ticket d'intervention GMAO soumise a validation humaine obligatoire."""
    ticket_id: Optional[str] = Field(None, description="Identifiant unique de brouillon")
    equipment_id: str = Field(..., description="Identifiant machine cible (ex: POMPE-PC-01)")
    title: str = Field(..., max_length=100, description="Titre concis de l'intervention")
    description: str = Field(..., description="Description factuelle du probleme, causes probables et mesures")
    priority: Literal["FAIBLE", "MOYENNE", "ELEVEE", "CRITIQUE"] = Field("MOYENNE", description="Niveau d'urgence")
    proposed_action: str = Field(..., description="Action technique a realiser")
    proposed_by: str = Field("MAINTiDOC AI Assistant (Draft)", description="Emetteur de la proposition")
    requires_human_approval: bool = Field(True, description="Impose imperativement un accord humain (Section 6 & 9)")
    approval_token: Optional[str] = Field(None, description="Jeton cryptographique lie a l'approbation humaine")
    status: Literal["DRAFT", "PENDING_APPROVAL", "APPROVED", "REJECTED"] = Field("DRAFT", description="Etat du ticket")
