"""
Module officiel de contrôle des accès (ACL) MAINTiDOC (Livrable 2).
Implémente la gestion des groupes et utilisateurs depuis config/utilisateurs.yaml :
1. techniciens_pompes : accès pompes_centrifuges uniquement.
2. techniciens_compresseurs : accès compresseurs_air uniquement.
3. responsables : accès complet aux deux familles.
4. stagiaires : accès bloqué par défaut.

Applique un contrôle d'accès pré-recherche (avant toute vectorisation/retrieval)
et un contrôle d'accès strict à l'ouverture directe d'un document, d'une page ou d'une image.
"""

import os
from typing import Dict, Any, Union, List, Optional, Tuple
import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "utilisateurs.yaml")

VALID_ROLES = {"techniciens_pompes", "techniciens_compresseurs", "responsables", "stagiaires"}

ACL_MATRIX = {
    "techniciens_pompes": {
        "pompes_centrifuges": True,
        "compresseurs_air": False
    },
    "techniciens_compresseurs": {
        "pompes_centrifuges": False,
        "compresseurs_air": True
    },
    "responsables": {
        "pompes_centrifuges": True,
        "compresseurs_air": True
    },
    "stagiaires": {
        "pompes_centrifuges": False,
        "compresseurs_air": False
    }
}

# Chargement dynamique des utilisateurs et groupes
_USERS_CACHE: Dict[str, Dict[str, Any]] = {}
_GROUPS_CACHE: Dict[str, Dict[str, Any]] = {}


def load_security_config() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Charge ou recharge la configuration des utilisateurs et groupes depuis config/utilisateurs.yaml."""
    global _USERS_CACHE, _GROUPS_CACHE
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
                _GROUPS_CACHE = data.get("groupes", {})
                raw_users = data.get("utilisateurs", [])
                _USERS_CACHE = {}
                for u in raw_users:
                    _USERS_CACHE[u["id"]] = u
                    _USERS_CACHE[u["username"]] = u
        except Exception as e:
            print(f"[ACL] Erreur chargement config/utilisateurs.yaml: {e}")
    return _USERS_CACHE, _GROUPS_CACHE


# Initialisation au chargement
try:
    from typing import Tuple
    load_security_config()
except Exception:
    pass


def resolve_user_role(user_identifier: str) -> str:
    """
    Résout l'identifiant (id, username, token ou nom de rôle direct) vers le rôle canonique.
    """
    ident = (user_identifier or "").strip().lower()
    if ident in VALID_ROLES:
        return ident

    # Alias fréquents (ex: format énoncé professeur tech_pompes, stagiaire)
    role_aliases = {
        "tech_pompes": "techniciens_pompes",
        "tech_pompe": "techniciens_pompes",
        "technicien_pompes": "techniciens_pompes",
        "technicien_pompe": "techniciens_pompes",
        "tech_compresseurs": "techniciens_compresseurs",
        "tech_compresseur": "techniciens_compresseurs",
        "tech_comp": "techniciens_compresseurs",
        "technicien_compresseurs": "techniciens_compresseurs",
        "stagiaire": "stagiaires",
        "responsable": "responsables",
        "superviseur": "responsables"
    }
    if ident in role_aliases:
        return role_aliases[ident]

    if not _USERS_CACHE:
        load_security_config()

    if ident in _USERS_CACHE:
        return _USERS_CACHE[ident].get("groupe", "stagiaires")

    # Recherche par token
    for u in _USERS_CACHE.values():
        if u.get("token") == ident:
            return u.get("groupe", "stagiaires")

    return ident if ident in VALID_ROLES else "inconnu"


def get_user_details(user_identifier: str) -> Optional[Dict[str, Any]]:
    """Retourne les métadonnées complètes d'un profil utilisateur."""
    if not _USERS_CACHE:
        load_security_config()
    return _USERS_CACHE.get(user_identifier)


def get_authorized_families(user_identifier: str) -> List[str]:
    """Retourne la liste des familles d'équipements autorisées pour l'utilisateur."""
    role = resolve_user_role(user_identifier)
    if role == "responsables":
        return ["pompes_centrifuges", "compresseurs_air"]
    elif role == "techniciens_pompes":
        return ["pompes_centrifuges"]
    elif role == "techniciens_compresseurs":
        return ["compresseurs_air"]
    return []


class AccessDecision:
    """Décision explicite et auditable de contrôle d'accès."""
    def __init__(self, allowed: bool, reason: str, user_role: str, document_id: Optional[str] = None):
        self.allowed = allowed
        self.reason = reason
        self.user_role = user_role
        self.document_id = document_id

    def __bool__(self):
        return self.allowed

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed": self.allowed,
            "user_role": self.user_role,
            "document_id": self.document_id,
            "reason": self.reason
        }

    def __repr__(self):
        status = "AUTORISE" if self.allowed else "REFUSE"
        return f"<AccessDecision status={status} role={self.user_role} doc={self.document_id} reason='{self.reason}'>"


def check_document_access(user_role: str, document_metadata: Dict[str, Any]) -> AccessDecision:
    """
    Vérifie les autorisations d'un utilisateur sur un document donné.
    Compatible rôles ('techniciens_pompes') ou identifiants ('tech_pompe_1', 'salma_pompes').
    """
    role = resolve_user_role(user_role)
    doc_id = document_metadata.get("document_id", "inconnu")

    if role not in VALID_ROLES or role == "stagiaires":
        return AccessDecision(
            allowed=False,
            reason=f"Rôle ou groupe utilisateur non autorisé (invalide ou restreint) : '{user_role}'. Accès refusé (refuse).",
            user_role=role,
            document_id=doc_id
        )

    # 1. Vérification de la famille d'équipement via ACL_MATRIX (règle industrielle stricte)
    famille = document_metadata.get("famille_equipement", "").strip().lower()
    if not famille:
        eq_id = document_metadata.get("equipement_id", "").upper()
        if "POMPE" in eq_id or "PC" in eq_id:
            famille = "pompes_centrifuges"
        elif "COMP" in eq_id or "CA" in eq_id:
            famille = "compresseurs_air"
        elif "summit" in doc_id.lower():
            famille = "pompes_centrifuges"
        elif "twinbusch" in doc_id.lower():
            famille = "compresseurs_air"

    if role != "responsables":
        if famille and famille in ACL_MATRIX.get(role, {}):
            if not ACL_MATRIX[role][famille]:
                return AccessDecision(
                    allowed=False,
                    reason=f"Accès refusé (refuse) : Cloisonnement ACL strict : le rôle '{role}' n'a pas droit d'accès à la famille '{famille}'.",
                    user_role=role,
                    document_id=doc_id
                )

    # 2. Vérification par la liste explicite groupe_acces si fournie
    declared_groups = document_metadata.get("groupe_acces", [])
    if isinstance(declared_groups, str):
        declared_groups = [g.strip() for g in declared_groups.split(",") if g.strip()]

    if declared_groups:
        if role in declared_groups or role == "responsables":
            return AccessDecision(
                allowed=True,
                reason=f"Rôle '{role}' autorisé (autorise) pour {doc_id}.",
                user_role=role,
                document_id=doc_id
            )
        else:
            return AccessDecision(
                allowed=False,
                reason=f"Accès refusé (refuse) : le rôle '{role}' ne figure pas dans les groupes autorisés {declared_groups}.",
                user_role=role,
                document_id=doc_id
            )

    if famille in ACL_MATRIX.get(role, {}):
        is_allowed = ACL_MATRIX[role][famille]
        if is_allowed:
            return AccessDecision(
                allowed=True,
                reason=f"Rôle '{role}' autorisé (autorise) pour la famille '{famille}'.",
                user_role=role,
                document_id=doc_id
            )
        else:
            return AccessDecision(
                allowed=False,
                reason=f"Accès refusé (refuse) : Cloisonnement ACL strict : le rôle '{role}' n'a pas droit d'accès à la famille '{famille}'.",
                user_role=role,
                document_id=doc_id
            )

    # Par défaut : refus de sécurité (moindre privilège)
    return AccessDecision(
        allowed=False,
        reason=f"Famille ou métadonnées non déterminées pour {doc_id}. Refus par défaut (refuse).",
        user_role=role,
        document_id=doc_id
    )


def check_direct_open_access(user_role: str, document_id: str, inventory_lookup: Dict[str, Dict[str, Any]]) -> AccessDecision:
    """
    Vérifie si l'utilisateur est autorisé à ouvrir ou télécharger directement un document via URL.
    Empêche tout contournement d'URL directe.
    """
    if document_id not in inventory_lookup:
        # Fallback pour documents réels
        if "summit" in document_id.lower():
            return check_document_access(user_role, {"document_id": document_id, "famille_equipement": "pompes_centrifuges"})
        elif "twinbusch" in document_id.lower():
            return check_document_access(user_role, {"document_id": document_id, "famille_equipement": "compresseurs_air"})
        return AccessDecision(
            allowed=False,
            reason=f"Document introuvable : '{document_id}'.",
            user_role=user_role,
            document_id=document_id
        )
    meta = inventory_lookup[document_id]
    return check_document_access(user_role, meta)


def check_page_access(user_role: str, document_id: str, page_number: int, inventory_lookup: Optional[Dict[str, Any]] = None) -> AccessDecision:
    """
    Vérifie qu'un utilisateur a l'habilitation nécessaire pour consulter une page précise d'un manuel.
    """
    lookup = inventory_lookup or {}
    return check_direct_open_access(user_role, document_id, lookup)


def check_image_access(user_role: str, image_filename: str) -> AccessDecision:
    """
    Vérifie l'habilitation pour visualiser une figure technique ou une photo de panneau.
    """
    role = resolve_user_role(user_role)
    img_lower = image_filename.lower()

    # Déterminer la famille de l'image
    if any(k in img_lower for k in ["pompe", "pc_100", "pc_200", "pc-100", "summit", "hydraulique", "lubrification_pc"]):
        img_family = "pompes_centrifuges"
    elif any(k in img_lower for k in ["comp", "ca_100", "ca_200", "ca-100", "twinbusch", "pneumatique", "refroidissement_ca"]):
        img_family = "compresseurs_air"
    else:
        img_family = "inconnu"

    if role == "responsables":
        return AccessDecision(True, "Superviseur autorisé pour toutes les images.", role, image_filename)

    if img_family in ACL_MATRIX.get(role, {}) and ACL_MATRIX[role][img_family]:
        return AccessDecision(True, f"Image autorisée pour le rôle {role} (famille {img_family}).", role, image_filename)

    return AccessDecision(
        False,
        f"Accès refusé à l'image '{image_filename}' : le groupe '{role}' n'est pas habilité pour la famille '{img_family}'.",
        role,
        image_filename
    )
