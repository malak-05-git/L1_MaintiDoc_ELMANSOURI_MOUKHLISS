"""
MAINTiDOC - Base de Données GMAO SQLite (Données de démonstration industrielle).
Simule le système de Gestion de la Maintenance Assistée par Ordinateur (GMAO / Maximo / SAP PM).
Gère l'historique des interventions antérieures et la persistance des tickets d'interventions.

NOTE DE TRANSPARENCE PÉDAGOGIQUE :
Cette base SQLite constitue un environnement de simulation industrielle pour le projet académique MAINTiDOC.
Elle ne remplace pas une instance SAP PM industrielle réelle.
"""

import os
import sqlite3
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "gmao.db"
)


class GMAODatabase:
    """Gestionnaire de la base de données relationnelle GMAO SQLite."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_tables()
        self._seed_sample_data()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_tables(self):
        """Initialise les tables de l'historique et des tickets de maintenance."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Table 1 : Historique des interventions passées
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS intervention_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    intervention_id TEXT UNIQUE NOT NULL,
                    equipment_id TEXT NOT NULL,
                    equipment_name TEXT NOT NULL,
                    date_intervention TEXT NOT NULL,
                    technicien TEXT NOT NULL,
                    type_intervention TEXT NOT NULL,
                    symptome TEXT NOT NULL,
                    action_realisee TEXT NOT NULL,
                    pieces_remplacees TEXT,
                    duree_heures REAL NOT NULL,
                    cout_estime_eur REAL,
                    source_document_page TEXT
                )
            """)

            # Table 2 : Tickets de maintenance (Ordres de travail en cours)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS maintenance_tickets (
                    ticket_id TEXT PRIMARY KEY,
                    equipment_id TEXT NOT NULL,
                    equipment_name TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    maintenance_type TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    source_document TEXT,
                    recommended_actions TEXT,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    requires_human_validation INTEGER NOT NULL DEFAULT 1,
                    validation_comment TEXT,
                    validated_by TEXT,
                    validated_at TEXT
                )
            """)
            conn.commit()

    def _seed_sample_data(self):
        """Insère des données d'historique représentatives si la table est vide."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as cnt FROM intervention_history")
            if cursor.fetchone()["cnt"] == 0:
                sample_history = [
                    (
                        "INT-2026-001", "POMPE-SUMMIT-2196", "Pompe Centrifuge Summit 2196",
                        "2026-03-12", "T. Mansouri", "Préventive",
                        "Contrôle semestriel de lubrification",
                        "Vidange du carter de paliers, remplacement huile ISO VG 68 (Tableau 4 manuel). Contrôle alignement.",
                        "Huile ISO VG 68 (2.5 L), Joint torique carter",
                        2.5, 180.0, "Manuel Summit 2196, Page 15"
                    ),
                    (
                        "INT-2026-002", "POMPE-SUMMIT-2196", "Pompe Centrifuge Summit 2196",
                        "2026-07-25", "M. Moukhliss", "Corrective",
                        "Fuite au niveau de la boîte à garniture mécanique",
                        "Remplacement de la garniture mécanique monobloc. Serrage au couple spécifié de 45 N.m.",
                        "Garniture mécanique PTFE/SiC réf GM-2196-45",
                        4.0, 620.0, "Manuel Summit 2196, Page 38"
                    ),
                    (
                        "INT-2026-003", "COMP-TWINBUSCH-200", "Compresseur Twin Busch TWKL-200",
                        "2026-05-18", "T. Mansouri", "Préventive",
                        "Entretien 500 heures",
                        "Nettoyage des cartouches filtrantes d'air d'aspiration, purge intégrale des condensats de la cuve 200L.",
                        "Cartouche filtre à air FA-TB-200",
                        1.5, 95.0, "Manuel Twin Busch TWKL-200, Page 11"
                    ),
                    (
                        "INT-2026-004", "COMP-TWINBUSCH-200", "Compresseur Twin Busch TWKL-200",
                        "2026-09-02", "A. Alami", "Corrective",
                        "Baisse de pression et temps de montée en pression anormal",
                        "Remplacement du clapet anti-retour et réglage du pressostat à 10 bar max.",
                        "Clapet anti-retour 1/2 pouce, Membrane pressostat",
                        3.0, 310.0, "Manuel Twin Busch TWKL-200, Page 8"
                    ),
                    (
                        "INT-2026-005", "POMPE-PC-01", "Pompe Centrifuge PC-01",
                        "2026-10-14", "M. Moukhliss", "Préventive",
                        "Inspection thermographique et analyse vibratoire",
                        "Vérification des paliers roulements. Température normale à 58°C, vibrations conformes ISO 10816.",
                        "Aucune pièce requise",
                        1.0, 75.0, "Fiche technique PC-01, Page 2"
                    )
                ]

                cursor.executemany("""
                    INSERT INTO intervention_history (
                        intervention_id, equipment_id, equipment_name, date_intervention,
                        technicien, type_intervention, symptome, action_realisee,
                        pieces_remplacees, duree_heures, cout_estime_eur, source_document_page
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, sample_history)

            # Insérer un ticket de démonstration si vide
            cursor.execute("SELECT COUNT(*) as cnt FROM maintenance_tickets")
            if cursor.fetchone()["cnt"] == 0:
                cursor.execute("""
                    INSERT INTO maintenance_tickets (
                        ticket_id, equipment_id, equipment_name, title, description,
                        maintenance_type, priority, source_document, recommended_actions,
                        created_at, status, requires_human_validation
                    ) VALUES (
                        'TICK-20261120-DEMO',
                        'COMP-TWINBUSCH-200',
                        'Compresseur d''Air Twin Busch TWKL-200',
                        'Contrôle préventif de la soupape de sûreté 10 bar',
                        'Vérification trimestrielle de déclenchement de la soupape de sécurité du réservoir.',
                        'preventive',
                        'moyenne',
                        'Manuel Twin Busch TWKL-200 (Page 7)',
                        '["Consignation compresseur","Test de décharge manuelle","Contrôle manométrique de coupure pressostat"]',
                        '2026-11-20T10:00:00',
                        'en_attente_validation',
                        1
                    )
                """)
            conn.commit()

    def get_equipment_history(self, equipment_id: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Consulte l'historique des interventions passées pour un équipement."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if equipment_id:
                cursor.execute("""
                    SELECT * FROM intervention_history
                    WHERE equipment_id LIKE ? OR equipment_name LIKE ?
                    ORDER BY date_intervention DESC LIMIT ?
                """, (f"%{equipment_id}%", f"%{equipment_id}%", limit))
            else:
                cursor.execute("SELECT * FROM intervention_history ORDER BY date_intervention DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

    def create_ticket(self, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enregistre un nouveau ticket de maintenance (par défaut en attente de validation)."""
        import json
        actions = ticket_data.get("recommended_actions", [])
        if isinstance(actions, list):
            actions_json = json.dumps(actions, ensure_ascii=False)
        else:
            actions_json = str(actions)

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO maintenance_tickets (
                    ticket_id, equipment_id, equipment_name, title, description,
                    maintenance_type, priority, source_document, recommended_actions,
                    created_at, status, requires_human_validation, validation_comment,
                    validated_by, validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticket_data["ticket_id"],
                ticket_data.get("equipment_id", "EQ-GEN"),
                ticket_data.get("equipment_name", "Équipement"),
                ticket_data.get("title", "Demande d'intervention"),
                ticket_data.get("description", ""),
                ticket_data.get("maintenance_type", "corrective"),
                ticket_data.get("priority", "moyenne"),
                ticket_data.get("source_document", "Documentation technique"),
                actions_json,
                ticket_data.get("created_at", datetime.now().isoformat()),
                ticket_data.get("status", "en_attente_validation"),
                1 if ticket_data.get("requires_human_validation", True) else 0,
                ticket_data.get("validation_comment"),
                ticket_data.get("validated_by"),
                ticket_data.get("validated_at")
            ))
            conn.commit()
        return ticket_data

    def list_tickets(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Liste les tickets de maintenance existants avec décodage des actions recommandées."""
        import json
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if status:
                cursor.execute("SELECT * FROM maintenance_tickets WHERE status = ? ORDER BY created_at DESC", (status,))
            else:
                cursor.execute("SELECT * FROM maintenance_tickets ORDER BY created_at DESC")
            rows = cursor.fetchall()
            results = []
            for r in rows:
                item = dict(r)
                try:
                    item["recommended_actions"] = json.loads(item["recommended_actions"])
                except Exception:
                    pass
                results.append(item)
            return results

    def update_ticket_status(
        self,
        ticket_id: str,
        new_status: str,
        validated_by: str = "Superviseur Maintenance",
        comment: Optional[str] = None
    ) -> bool:
        """Met à jour le statut d'un ticket (validation humaine : valide, rejete, cloture)."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE maintenance_tickets
                SET status = ?, validated_by = ?, validated_at = ?, validation_comment = ?
                WHERE ticket_id = ?
            """, (new_status, validated_by, datetime.now().isoformat(), comment, ticket_id))
            conn.commit()
            return cursor.rowcount > 0


# Singleton pour la base GMAO
_GLOBAL_GMAO_DB: Optional[GMAODatabase] = None

def get_gmao_db() -> GMAODatabase:
    global _GLOBAL_GMAO_DB
    if _GLOBAL_GMAO_DB is None:
        _GLOBAL_GMAO_DB = GMAODatabase()
    return _GLOBAL_GMAO_DB
