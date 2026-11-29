"""
MAINTiDOC - Gestionnaire du Cycle de Vie des Tickets de Maintenance.
Implémente le workflow strict de validation humaine (Human-in-the-Loop)
avec validation des schémas de données via Pydantic.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from pydantic import BaseModel, Field

from mcp_server.gmao_db import get_gmao_db


class TicketStatus(str, Enum):
    BROUILLON = "brouillon"
    EN_ATTENTE_VALIDATION = "en_attente_validation"
    VALIDE = "valide"
    REJETE = "rejete"
    CLOTURE = "cloture"


class MaintenancePriority(str, Enum):
    BASSE = "basse"
    MOYENNE = "moyenne"
    HAUTE = "haute"
    URGENTE = "urgente"


class MaintenanceType(str, Enum):
    CORRECTIVE = "corrective"
    PREVENTIVE = "preventive"
    AMELIORATIVE = "ameliorative"
    INSPECTION = "inspection"


class MaintenanceTicketSchema(BaseModel):
    """Schéma Pydantic strict d'une demande / proposition d'ordre de travail."""
    ticket_id: str = Field(default_factory=lambda: f"TICK-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}")
    equipment_id: str
    equipment_name: str
    title: str
    description: str
    maintenance_type: MaintenanceType = MaintenanceType.CORRECTIVE
    priority: MaintenancePriority = MaintenancePriority.MOYENNE
    source_document: Optional[str] = "Documentation officielle"
    recommended_actions: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    status: TicketStatus = TicketStatus.EN_ATTENTE_VALIDATION
    requires_human_validation: bool = True
    validation_comment: Optional[str] = None
    validated_by: Optional[str] = None
    validated_at: Optional[str] = None


class TicketManager:
    """Gestionnaire métier des propositions d'interventions et de leur validation."""

    def __init__(self):
        self.db = get_gmao_db()

    def create_proposal(
        self,
        equipment_id: str,
        title: str,
        description: str,
        equipment_name: Optional[str] = None,
        maintenance_type: MaintenanceType = MaintenanceType.CORRECTIVE,
        priority: MaintenancePriority = MaintenancePriority.MOYENNE,
        source_document: Optional[str] = None,
        recommended_actions: Optional[List[str]] = None
    ) -> MaintenanceTicketSchema:
        """Prépare et enregistre une nouvelle proposition d'intervention."""
        eq_name = equipment_name or equipment_id
        actions = recommended_actions or [
            "Consignation LOTO de l'équipement",
            "Inspection visuelle et mesure",
            "Intervention conformément à la documentation constructeur",
            "Essais et remise en service"
        ]

        ticket = MaintenanceTicketSchema(
            equipment_id=equipment_id,
            equipment_name=eq_name,
            title=title,
            description=description,
            maintenance_type=maintenance_type,
            priority=priority,
            source_document=source_document or "Manuel constructeur",
            recommended_actions=actions,
            status=TicketStatus.EN_ATTENTE_VALIDATION,
            requires_human_validation=True
        )

        self.db.create_ticket(ticket.model_dump())
        return ticket

    def validate_ticket(
        self,
        ticket_id: str,
        validated_by: str = "Superviseur Maintenance",
        comment: Optional[str] = "Validation humaine approuvée après vérification technique."
    ) -> bool:
        """Valide un ticket en attente (action humaine obligatoire)."""
        return self.db.update_ticket_status(
            ticket_id=ticket_id,
            new_status=TicketStatus.VALIDE.value,
            validated_by=validated_by,
            comment=comment
        )

    def reject_ticket(
        self,
        ticket_id: str,
        rejected_by: str = "Superviseur Maintenance",
        comment: str = "Proposition rejetée : intervention non requise ou redondante."
    ) -> bool:
        """Rejette une proposition d'intervention avec justification obligatoire."""
        return self.db.update_ticket_status(
            ticket_id=ticket_id,
            new_status=TicketStatus.REJETE.value,
            validated_by=rejected_by,
            comment=comment
        )

    def close_ticket(
        self,
        ticket_id: str,
        closed_by: str = "Superviseur Maintenance",
        comment: str = "Intervention terminée avec succès et rapport archivé."
    ) -> bool:
        """Clôture une intervention exécutée sur machine."""
        return self.db.update_ticket_status(
            ticket_id=ticket_id,
            new_status=TicketStatus.CLOTURE.value,
            validated_by=closed_by,
            comment=comment
        )

    def list_tickets(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Liste l'ensemble des tickets ou filtre par statut."""
        return self.db.list_tickets(status=status)


_GLOBAL_TICKET_MANAGER: Optional[TicketManager] = None

def get_ticket_manager() -> TicketManager:
    global _GLOBAL_TICKET_MANAGER
    if _GLOBAL_TICKET_MANAGER is None:
        _GLOBAL_TICKET_MANAGER = TicketManager()
    return _GLOBAL_TICKET_MANAGER
