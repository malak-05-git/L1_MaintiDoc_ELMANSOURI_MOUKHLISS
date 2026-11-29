"""
MAINTiDOC - Serveur d'Outils Normalisé Model Context Protocol (MCP).
Expose 7 outils standards indépendants pour l'assistance agentique et les systèmes externes,
avec respect strict des permissions d'accès (ACL) et contrôle Human-in-the-Loop pour l'écriture.

NOTE :
Ce serveur MCP utilise le protocole d'outils typés pour permettre à des agents autonomes
ou à des clients compatibles (Claude Desktop, VS Code, LangGraph) d'interroger MAINTiDOC.
"""

import os
import json
from typing import Dict, Any, List, Optional
import pymupdf

from rag.hybrid_search import get_hybrid_retriever
from rag.document_manager import DocumentManager
from mcp_server.gmao_db import get_gmao_db

REGISTRY_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "processed", "registry.json"
)


class MCPToolProvider:
    """Fournisseur d'outils MCP pour MAINTiDOC."""

    def __init__(self):
        self.hybrid_retriever = get_hybrid_retriever()
        self.doc_manager = DocumentManager()
        self.gmao_db = get_gmao_db()

    def get_tools_manifest(self) -> List[Dict[str, Any]]:
        """Retourne la liste des spécifications d'outils au format JSON-Schema MCP standard."""
        return [
            {
                "name": "search_documents",
                "description": "Effectue une recherche documentaire hybride (Qdrant + BM25) dans les manuels industriels avec filtrage ACL.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Question ou termes de recherche technique en français"},
                        "user_role": {"type": "string", "enum": ["techniciens_pompes", "techniciens_compresseurs", "responsables"], "default": "responsables"},
                        "doc_id": {"type": "string", "description": "Identifiant facultatif d'un manuel spécifique"},
                        "top_k": {"type": "integer", "default": 4}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "get_document_metadata",
                "description": "Récupère les métadonnées officielles d'un manuel constructeur (pages, figures, hash sha256).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "doc_id": {"type": "string", "description": "Identifiant du document (ex: manuel_pompe_summit_2196)"}
                    },
                    "required": ["doc_id"]
                }
            },
            {
                "name": "get_document_page",
                "description": "Extrait le texte intégral certifié d'une page précise d'un manuel PDF.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "doc_id": {"type": "string", "description": "Identifiant du document"},
                        "page_number": {"type": "integer", "description": "Numéro de page exact (1-based)"}
                    },
                    "required": ["doc_id", "page_number"]
                }
            },
            {
                "name": "search_maintenance_history",
                "description": "Consulte l'historique des interventions passées dans la base GMAO pour un équipement.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "equipment_id": {"type": "string", "description": "Identifiant de l'équipement (ex: POMPE-SUMMIT-2196, COMP-TWINBUSCH-200)"},
                        "limit": {"type": "integer", "default": 5}
                    }
                }
            },
            {
                "name": "get_equipment_information",
                "description": "Retourne la fiche signalétique et le statut documentaire d'un équipement supervisé.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "equipment_id": {"type": "string", "description": "Identifiant de l'équipement"}
                    },
                    "required": ["equipment_id"]
                }
            },
            {
                "name": "create_maintenance_ticket",
                "description": "Prépare une proposition de ticket d'intervention. RÈGLE : Le ticket est créé avec statut 'en_attente_validation' et requiert une approbation humaine.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticket_data": {
                            "type": "object",
                            "description": "Détails structurés de l'intervention (titre, description, priorité, équipement)"
                        }
                    },
                    "required": ["ticket_data"]
                }
            },
            {
                "name": "list_maintenance_tickets",
                "description": "Liste les tickets d'intervention enregistrés avec filtrage optionnel par statut.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "enum": ["brouillon", "en_attente_validation", "valide", "rejete", "cloture"]}
                    }
                }
            }
        ]

    # --- Implémentations des Outils ---

    def search_documents(
        self,
        query: str,
        user_role: str = "responsables",
        doc_id: Optional[str] = None,
        top_k: int = 4
    ) -> List[Dict[str, Any]]:
        """Recherche documentaire hybride avec contrôle d'accès."""
        results = self.hybrid_retriever.hybrid_search(
            query=query,
            user_role=user_role,
            doc_id=doc_id,
            top_k=top_k
        )
        return [
            {
                "chunk_id": r.get("chunk_id"),
                "document_id": r.get("document_id"),
                "document_title": r.get("document_title"),
                "page": r.get("page"),
                "score": r.get("score_hybride", r.get("score_similarite", 0.0)),
                "snippet": (r.get("contenu") or "")[:250]
            }
            for r in results
        ]

    def get_document_metadata(self, doc_id: str) -> Dict[str, Any]:
        """Retourne les métadonnées officielles d'un manuel."""
        registry = self.doc_manager.registry
        meta = registry.get(doc_id.lower())
        if meta:
            return meta
        return {"error": f"Document introuvable : '{doc_id}' dans le registre officiel."}

    def get_document_page(self, doc_id: str, page_number: int) -> Dict[str, Any]:
        """Extrait le texte brut d'une page spécifique du manuel PDF."""
        registry = self.doc_manager.registry
        meta = registry.get(doc_id.lower())
        if not meta or "filepath" not in meta:
            return {"error": f"Manuel '{doc_id}' non localisé sur disque."}

        filepath = meta["filepath"]
        if not os.path.exists(filepath):
            return {"error": f"Fichier PDF manquant à l'emplacement : {filepath}"}

        try:
            doc = pymupdf.open(filepath)
            if page_number < 1 or page_number > len(doc):
                doc.close()
                return {"error": f"Numéro de page {page_number} invalide (plage 1 à {len(doc)})."}

            page_text = doc[page_number - 1].get_text("text").strip()
            doc.close()
            return {
                "doc_id": doc_id,
                "doc_title": meta.get("title", doc_id),
                "page_number": page_number,
                "text": page_text,
                "char_count": len(page_text)
            }
        except Exception as e:
            return {"error": f"Erreur lors de la lecture PyMuPDF : {e}"}

    def search_maintenance_history(self, equipment_id: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Interroge la base GMAO SQLite."""
        return self.gmao_db.get_equipment_history(equipment_id=equipment_id, limit=limit)

    def get_equipment_information(self, equipment_id: str) -> Dict[str, Any]:
        """Retourne la fiche signalétique technique d'un équipement."""
        eq_id = equipment_id.upper()
        if "SUMMIT" in eq_id or "2196" in eq_id or "PC" in eq_id:
            return {
                "equipment_id": "POMPE-SUMMIT-2196",
                "designation": "Pompe Centrifuge Horizontale à Process Chimique",
                "constructeur": "Summit Pump Inc.",
                "serie": "2196 / 2796",
                "norme": "ANSI B73.1",
                "manuel_associe": "manuel_pompe_summit_2196.pdf",
                "pages_manuels": 57,
                "figures_disponibles": 24,
                "lubrifiant_recommande": "Huile minérale ou synthétique ISO VG 68 (Tableau 4, p. 15)",
                "statut_supervision": "En service nominal"
            }
        elif "TWIN" in eq_id or "BUSCH" in eq_id or "CA" in eq_id or "200" in eq_id:
            return {
                "equipment_id": "COMP-TWINBUSCH-200",
                "designation": "Compresseur d'Air Stationnaire à Piston Bi-cylindre",
                "constructeur": "Twin Busch Germany",
                "modele": "TWKL-200-10/2",
                "capacite_cuve": "200 Litres",
                "pression_max": "10 bar",
                "manuel_associe": "manuel_compresseur_twinbusch.pdf",
                "pages_manuels": 15,
                "figures_disponibles": 44,
                "consigne_purge": "Purge quotidienne des condensats sous cuve (p. 11)",
                "statut_supervision": "En service nominal"
            }
        else:
            return {
                "equipment_id": equipment_id,
                "designation": "Équipement industriel général",
                "manuel_associe": "Documents synthétiques corpus",
                "statut_supervision": "Supervision générique"
            }

    def create_maintenance_ticket(self, ticket_data: Dict[str, Any], user_role: str = "responsables") -> Dict[str, Any]:
        """Crée une proposition de ticket de maintenance soumise à validation humaine."""
        # Sécurité : un agent ne peut pas créer un ticket directement validé
        ticket_data["status"] = "en_attente_validation"
        ticket_data["requires_human_validation"] = True
        saved = self.gmao_db.create_ticket(ticket_data)
        return {
            "success": True,
            "message": "Ticket enregistré avec succès en statut 'en_attente_validation'. Validation humaine requise.",
            "ticket": saved
        }

    def list_maintenance_tickets(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Liste les tickets existants."""
        return self.gmao_db.list_tickets(status=status)


_GLOBAL_MCP_PROVIDER: Optional[MCPToolProvider] = None

def get_mcp_provider() -> MCPToolProvider:
    global _GLOBAL_MCP_PROVIDER
    if _GLOBAL_MCP_PROVIDER is None:
        _GLOBAL_MCP_PROVIDER = MCPToolProvider()
    return _GLOBAL_MCP_PROVIDER
