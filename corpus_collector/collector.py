"""
Coordonnateur principal de la collecte documentaire MAINTiDOC (corpus_collector).
Orchestre :
Recherche -> Selection -> Telechargement -> Validation -> Dedoublonnage -> Catalogage.
Fournit une API Python directe et une interface CLI complete.
"""

import os
import argparse
import time
from typing import Dict, Any, List, Optional

from corpus_collector.config import (
    EQUIPMENT_DIRS,
    CATEGORY_SUBDIRS,
    BASE_DIR,
    init_corpus_directories
)
from corpus_collector.search_engine import SearchEngine
from corpus_collector.pdf_downloader import PDFDownloader
from corpus_collector.image_downloader import ImageDownloader
from corpus_collector.corpus_validator import CorpusValidator
from corpus_collector.metadata_manager import MetadataManager


class CorpusCollector:
    """Orchestrateur complet de collecte et validation documentaire."""

    def __init__(self):
        init_corpus_directories()
        self.metadata_mgr = MetadataManager()
        self.search_engine = SearchEngine()
        self.pdf_downloader = PDFDownloader(self.metadata_mgr)
        self.image_downloader = ImageDownloader(self.metadata_mgr)
        self.validator = CorpusValidator()

    def search(
        self,
        equipment_type: str = "all",
        resource_type: str = "all",
        category: Optional[str] = None,
        query: Optional[str] = None,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """Recherche des ressources sans les telecharger."""
        return self.search_engine.search_resources(
            equipment_type=equipment_type,
            resource_type=resource_type,
            category=category,
            custom_query=query,
            max_results=max_results
        )

    def process_and_download(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Telecharge, valide et catalogue une ressource unique.
        """
        eq_type = item.get("equipment_type", "pompe_centrifuge")
        norm_eq = "pompes_centrifuges" if "pompe" in eq_type.lower() else "compresseurs_air"
        category = item.get("category", "manuals")
        if category not in CATEGORY_SUBDIRS:
            category = "manuals"

        target_dir = os.path.join(EQUIPMENT_DIRS[norm_eq], category)
        file_type = item.get("file_type", "pdf").lower()
        url = item.get("download_url", "")

        out_record = {
            "title": item.get("title", ""),
            "download_url": url,
            "status": "FAILED",
            "file_type": file_type,
            "quarantined": False,
            "cataloged": False,
            "error": None
        }

        # 1. Telechargement selon type
        if file_type == "pdf":
            dl_res = self.pdf_downloader.download_pdf(url, target_dir)
        elif file_type == "image":
            dl_res = self.image_downloader.download_image(url, target_dir)
        else:
            out_record["error"] = f"Type de fichier non gere : {file_type}"
            return out_record

        if dl_res["status"] != "SUCCESS":
            out_record["error"] = dl_res.get("error")
            out_record["status"] = dl_res["status"]
            return out_record

        filepath = dl_res["filepath"]
        filename = dl_res["filename"]
        sha256 = dl_res["sha256"]

        # 2. Validation technique approfondie
        if file_type == "pdf":
            val_res = self.validator.validate_pdf(filepath, expected_equipment=norm_eq)
        else:
            val_res = self.validator.validate_image(filepath, expected_equipment=norm_eq)

        if val_res.get("quarantined"):
            out_record["status"] = "QUARANTINED"
            out_record["quarantined"] = True
            out_record["error"] = f"Mis en quarantaine : {val_res.get('quarantine_reason')}"
            val_status = "quarantined"
            final_path = val_res.get("filepath", filepath)
        else:
            out_record["status"] = "VALIDATED"
            val_status = "validated"
            final_path = filepath

        # 3. Generation ID unique et enregistrement metadonnees
        doc_prefix = "PUMP" if "pompe" in norm_eq else "COMP"
        type_prefix = "DOC" if file_type == "pdf" else "IMG"
        doc_id = f"{doc_prefix}_{type_prefix}_{sha256[:8].upper()}"

        rel_dest = os.path.relpath(final_path, BASE_DIR).replace("\\", "/")

        meta_entry = {
            "document_id": doc_id,
            "filename": filename,
            "equipment_type": norm_eq,
            "category": category,
            "manufacturer": item.get("manufacturer", "Non spécifié"),
            "title": item.get("title", filename),
            "source_url": item.get("source_url", url),
            "download_url": url,
            "file_type": file_type,
            "file_size_bytes": dl_res.get("file_size_bytes", 0),
            "language": item.get("language", "en"),
            "license": item.get("license", "à vérifier"),
            "download_date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "validation_status": val_status,
            "sha256": sha256,
            "visual_hash": dl_res.get("visual_hash", ""),
            "destination_path": rel_dest,
            "relevance_score": val_res.get("relevance_score", 1.0),
            "notes": f"Collecte automatique | Quarantaine: {val_res.get('quarantine_reason', 'non')}"
        }

        added = self.metadata_mgr.add_entry(meta_entry)
        out_record["cataloged"] = added
        out_record["document_id"] = doc_id
        out_record["destination_path"] = rel_dest

        return out_record

    def run_batch_collection(
        self,
        equipment_type: str = "all",
        resource_type: str = "all",
        category: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 5
    ) -> Dict[str, Any]:
        """
        Execute une session complete : recherche puis telechargement controle.
        """
        start = time.time()
        print(f"=== RECHERCHE DE RESSOURCES ({equipment_type} | {resource_type} | max {limit}) ===")
        found_items = self.search(
            equipment_type=equipment_type,
            resource_type=resource_type,
            category=category,
            query=query,
            max_results=limit
        )

        print(f"-> {len(found_items)} ressources candidates identifiees.")
        summary = {
            "total_found": len(found_items),
            "downloaded": 0,
            "validated": 0,
            "quarantined": 0,
            "duplicates": 0,
            "failed": 0,
            "results": []
        }

        for idx, it in enumerate(found_items, 1):
            print(f"[{idx}/{len(found_items)}] Telechargement : {it['title'][:60]}...")
            proc = self.process_and_download(it)
            summary["results"].append(proc)

            status = proc["status"]
            if status in ["VALIDATED", "SUCCESS"]:
                summary["downloaded"] += 1
                summary["validated"] += 1
            elif status == "QUARANTINED":
                summary["downloaded"] += 1
                summary["quarantined"] += 1
            elif status in ["DUPLICATE", "DUPLICATE_SHA256", "DUPLICATE_VISUAL"]:
                summary["duplicates"] += 1
            else:
                summary["failed"] += 1

        summary["duration_seconds"] = round(time.time() - start, 2)
        return summary


def main():
    parser = argparse.ArgumentParser(description="Collecteur automatique de ressources MAINTiDOC")
    parser.add_argument("--equipment", choices=["pompes_centrifuges", "compresseurs_air", "all"], default="all")
    parser.add_argument("--type", choices=["pdf", "image", "all"], default="all")
    parser.add_argument("--category", choices=CATEGORY_SUBDIRS, default=None)
    parser.add_argument("--query", type=str, default=None, help="Mots-cles additionnels")
    parser.add_argument("--limit", type=int, default=5, help="Nombre maximal de fichiers a collecter")

    args = parser.parse_args()
    collector = CorpusCollector()
    summary = collector.run_batch_collection(
        equipment_type=args.equipment,
        resource_type=args.type,
        category=args.category,
        query=args.query,
        limit=args.limit
    )

    print("\n=== BILAN DE LA COLLECTE ===")
    print(f"Trouves     : {summary['total_found']}")
    print(f"Telecharges : {summary['downloaded']}")
    print(f"Valides     : {summary['validated']}")
    print(f"Quarantaine : {summary['quarantined']}")
    print(f"Doublons    : {summary['duplicates']}")
    print(f"Echecs      : {summary['failed']}")
    print(f"Duree       : {summary['duration_seconds']} s")


if __name__ == "__main__":
    main()
