"""
Gestionnaire de metadonnees et de journalisation pour corpus_collector.
Synchronise en continu le catalogue sous formats CSV et JSON,
enregistre les logs de telechargement et assure l'integrite SHA-256.
"""

import os
import csv
import json
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd

from corpus_collector.config import METADATA_DIR

CATALOG_CSV_PATH = os.path.join(METADATA_DIR, "corpus_catalog.csv")
CATALOG_JSON_PATH = os.path.join(METADATA_DIR, "corpus_catalog.json")
LOG_CSV_PATH = os.path.join(METADATA_DIR, "download_log.csv")

CATALOG_FIELDS = [
    "document_id",
    "filename",
    "equipment_type",
    "category",
    "manufacturer",
    "title",
    "source_url",
    "download_url",
    "file_type",
    "file_size_bytes",
    "language",
    "license",
    "download_date",
    "validation_status",
    "sha256",
    "visual_hash",
    "destination_path",
    "relevance_score",
    "notes"
]

LOG_FIELDS = [
    "timestamp",
    "url",
    "status",
    "file_type",
    "http_code",
    "message"
]


class MetadataManager:
    """Gestionnaire de persistance du catalogue et des logs de collecte."""

    def __init__(self):
        os.makedirs(METADATA_DIR, exist_ok=True)
        self._init_files()

    def _init_files(self):
        if not os.path.exists(CATALOG_CSV_PATH):
            with open(CATALOG_CSV_PATH, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CATALOG_FIELDS)
                writer.writeheader()

        if not os.path.exists(CATALOG_JSON_PATH):
            with open(CATALOG_JSON_PATH, "w", encoding="utf-8") as f:
                json.dump([], f, indent=2, ensure_ascii=False)

        if not os.path.exists(LOG_CSV_PATH):
            with open(LOG_CSV_PATH, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
                writer.writeheader()

    def load_catalog(self) -> List[Dict[str, Any]]:
        """Charge le catalogue depuis le JSON (source de verite)."""
        if os.path.exists(CATALOG_JSON_PATH):
            try:
                with open(CATALOG_JSON_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def get_existing_hashes(self) -> set:
        """Retourne l'ensemble des SHA-256 deja enregistres pour eviter les doublons."""
        catalog = self.load_catalog()
        return {item["sha256"] for item in catalog if "sha256" in item and item["sha256"]}

    def get_existing_visual_hashes(self) -> set:
        """Retourne les hash visuels pour detecter les doublons d'images."""
        catalog = self.load_catalog()
        return {item["visual_hash"] for item in catalog if item.get("visual_hash")}

    def add_entry(self, entry: Dict[str, Any]) -> bool:
        """
        Ajoute une ressource validee au catalogue (CSV + JSON).
        Garantit l'absence de doublon par SHA-256.
        """
        catalog = self.load_catalog()
        existing_hashes = {it.get("sha256") for it in catalog}

        if entry.get("sha256") in existing_hashes:
            self.log_download(
                url=entry.get("download_url", ""),
                status="DUPLICATE_SHA256",
                file_type=entry.get("file_type", ""),
                message=f"Doublon exact detecte pour SHA-256 : {entry.get('sha256')}"
            )
            return False

        # Valeurs par defaut
        for field in CATALOG_FIELDS:
            if field not in entry:
                entry[field] = ""

        catalog.append(entry)

        # Sauvegarde JSON
        with open(CATALOG_JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(catalog, f, indent=2, ensure_ascii=False)

        # Sauvegarde CSV via pandas pour coherence et robustesse
        df = pd.DataFrame(catalog)
        # Reordonner selon CATALOG_FIELDS
        for c in CATALOG_FIELDS:
            if c not in df.columns:
                df[c] = ""
        df = df[CATALOG_FIELDS]
        df.to_csv(CATALOG_CSV_PATH, index=False, encoding="utf-8")

        return True

    def update_entry_status(self, document_id: str, new_status: str, notes: str = ""):
        """Met a jour le statut de validation d'un document existant."""
        catalog = self.load_catalog()
        updated = False
        for it in catalog:
            if it.get("document_id") == document_id:
                it["validation_status"] = new_status
                if notes:
                    it["notes"] = f"{it.get('notes', '')} | {notes}".strip(" |")
                updated = True
                break

        if updated:
            with open(CATALOG_JSON_PATH, "w", encoding="utf-8") as f:
                json.dump(catalog, f, indent=2, ensure_ascii=False)
            df = pd.DataFrame(catalog)
            df.to_csv(CATALOG_CSV_PATH, index=False, encoding="utf-8")

    def log_download(self, url: str, status: str, file_type: str = "", http_code: int = 0, message: str = ""):
        """Enregistre une ligne d'evenement dans download_log.csv."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "url": url,
            "status": status,
            "file_type": file_type,
            "http_code": http_code,
            "message": message
        }
        with open(LOG_CSV_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            writer.writerow(log_entry)

    @staticmethod
    def calculate_file_sha256(filepath: str) -> str:
        """Calcule l'empreinte SHA-256 d'un fichier."""
        sha = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha.update(chunk)
        return sha.hexdigest()

    @staticmethod
    def calculate_bytes_sha256(data: bytes) -> str:
        """Calcule le SHA-256 d'un flux d'octets."""
        return hashlib.sha256(data).hexdigest()
