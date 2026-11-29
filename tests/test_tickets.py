"""
Tests unitaires pour le cycle de vie des Tickets de Maintenance (Human-in-the-Loop).
"""

import pytest
from maintenance import (
    get_ticket_manager,
    TicketStatus,
    MaintenancePriority,
    MaintenanceType,
    MaintenanceTicketSchema
)


def test_1_create_ticket_proposal_pydantic():
    tm = get_ticket_manager()
    ticket = tm.create_proposal(
        equipment_id="POMPE-SUMMIT-2196",
        title="Fuite de garniture mécanique",
        description="Fuite observée de 5 gouttes par minute au niveau du presse-étoupe",
        priority=MaintenancePriority.HAUTE,
        maintenance_type=MaintenanceType.CORRECTIVE,
        source_document="Manuel Summit 2196 (Page 38)"
    )
    assert ticket.ticket_id.startswith("TICK-")
    assert ticket.status == TicketStatus.EN_ATTENTE_VALIDATION
    assert ticket.requires_human_validation is True
    assert len(ticket.recommended_actions) >= 3


def test_2_ticket_human_approval():
    tm = get_ticket_manager()
    ticket = tm.create_proposal(
        equipment_id="COMP-TWINBUSCH-200",
        title="Vérification soupape sécurité",
        description="Test périodique",
        priority=MaintenancePriority.MOYENNE
    )
    # Validation par le superviseur
    success = tm.validate_ticket(
        ticket_id=ticket.ticket_id,
        validated_by="Ingénieur Chef d'Atelier",
        comment="Intervention approuvée pour l'arrêt technique"
    )
    assert success is True

    # Vérification en base
    tickets = tm.list_tickets(status=TicketStatus.VALIDE.value)
    validated_ids = [t["ticket_id"] for t in tickets]
    assert ticket.ticket_id in validated_ids


def test_3_ticket_human_rejection():
    tm = get_ticket_manager()
    ticket = tm.create_proposal(
        equipment_id="POMPE-SUMMIT-2196",
        title="Remplacement anticipé du rotor",
        description="Proposition sans justification vibratoire",
        priority=MaintenancePriority.BASSE
    )
    success = tm.reject_ticket(
        ticket_id=ticket.ticket_id,
        rejected_by="Superviseur",
        comment="Refusé : mesures vibratoires conformes"
    )
    assert success is True

    rejected = tm.list_tickets(status=TicketStatus.REJETE.value)
    assert ticket.ticket_id in [t["ticket_id"] for t in rejected]
