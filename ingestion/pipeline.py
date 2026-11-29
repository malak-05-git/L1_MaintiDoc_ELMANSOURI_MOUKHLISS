"""
Pipeline general d'ingestion documentaire MAINTiDOC (Semaine 2).
Coordonne le chargement de l'inventaire, l'extraction PDF, le traitement OCR des scans,
l'extraction des elements visuels et la structuration des donnees dans data/extracted/.
"""

import os
import csv
import json
import time
from typing import Dict, Any, List

from ingestion.extract_pdf import extract_pdf_pages
from ingestion.extract_ocr import run_ocr_on_pdf_page
from ingestion.extract_images import process_standalone_images, extract_embedded_pdf_images
from ingestion.validate_corpus import find_corpus_dir


def run_ingestion_pipeline(base_dir: str = None) -> Dict[str, Any]:
    """
    Execute la chaine complete d'ingestion documentaire.
    
    Returns:
        Bilan d'execution structure (comptages, temps d'execution, alertes).
    """
    start_time = time.time()
    if base_dir is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    corpus_dir = find_corpus_dir(base_dir)
    inventaire_csv = os.path.join(corpus_dir, "inventaire.csv")
    
    extracted_dir = os.path.join(base_dir, "data", "extracted")
    images_dir = os.path.join(base_dir, "data", "images")
    ocr_rendered_dir = os.path.join(extracted_dir, "ocr_rendered")
    
    os.makedirs(extracted_dir, exist_ok=True)
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(ocr_rendered_dir, exist_ok=True)
    
    summary = {
        "status": "success",
        "start_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(start_time)),
        "corpus_dir": corpus_dir,
        "total_documents_manifest": 0,
        "documents_processed": 0,
        "total_pages_extracted": 0,
        "ocr_documents_processed": 0,
        "visual_elements_cataloged": 0,
        "errors": [],
        "warnings": [],
        "duration_seconds": 0.0
    }
    
    # 1. Lecture de l'inventaire
    with open(inventaire_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        inventory_rows = list(reader)
        summary["total_documents_manifest"] = len(inventory_rows)
        
    extracted_pages: List[Dict[str, Any]] = []
    visual_catalog: List[Dict[str, Any]] = []
    
    # 2. Traitement des images autonomes (illustrations PNG)
    standalone_visuals = process_standalone_images(corpus_dir, images_dir, inventory_rows)
    visual_catalog.extend(standalone_visuals)
    
    # 3. Parours des documents de l'inventaire
    for row in inventory_rows:
        doc_id = row.get("document_id", "")
        rel_path = row.get("fichier", "")
        file_path = os.path.join(corpus_dir, rel_path)
        fmt = row.get("format", "").upper()
        
        if not os.path.exists(file_path):
            summary["errors"].append(f"Fichier absent : {file_path} (ID: {doc_id})")
            continue
            
        summary["documents_processed"] += 1
        
        # Cas 1 : Document PDF
        if fmt == "PDF":
            try:
                pages = extract_pdf_pages(file_path, doc_id, row)
                for p in pages:
                    # Verification si scan image-only
                    if p["is_scanned_candidate"]:
                        summary["ocr_documents_processed"] += 1
                        ocr_res = run_ocr_on_pdf_page(file_path, p["page"], ocr_rendered_dir)
                        p["ocr_status"] = ocr_res["status"]
                        p["ocr_warning"] = ocr_res["warning"]
                        p["rendered_image_path"] = ocr_res["rendered_image_path"]
                        if ocr_res["ocr_text"]:
                            p["text"] = ocr_res["ocr_text"]
                            p["char_count"] = len(p["text"])
                            p["extraction_method"] = "tesseract_ocr"
                        else:
                            p["extraction_method"] = "scan_image_only_no_text"
                            
                    extracted_pages.append(p)
                    summary["total_pages_extracted"] += 1
                    
                # Extraction des images et rendus de schemas
                pdf_visuals = extract_embedded_pdf_images(file_path, doc_id, images_dir, row)
                visual_catalog.extend(pdf_visuals)
                
            except Exception as e:
                summary["errors"].append(f"Erreur extraction PDF {doc_id} : {e}")
                
        # Cas 2 : Historiques JSON
        elif fmt == "JSON":
            try:
                with open(file_path, "r", encoding="utf-8") as jf:
                    data = json.load(jf)
                    
                # Formater le JSON en texte lisible pour la recherche
                lines = [
                    f"HISTORIQUE DES INTERVENTIONS : {doc_id}",
                    f"Equipement : {data.get('equipement_id')} | Famille : {data.get('famille_equipement')}",
                    f"Statut actuel : {data.get('statut_actuel')} | Derniere maintenance : {data.get('derniere_maintenance')}"
                ]
                for ev in data.get("interventions", []):
                    code_alm = f" [Alarme: {ev['code_alarme']}]" if ev.get("code_alarme") else ""
                    lines.append(f"- Date {ev['date']} | Technicien: {ev['technicien']} | Type: {ev['type']}{code_alm} : {ev['description']}")
                    
                text_content = "\n".join(lines)
                record = {
                    "document_id": doc_id,
                    "page": 1,
                    "total_pages": 1,
                    "text": text_content,
                    "char_count": len(text_content),
                    "is_empty": False,
                    "is_scanned_candidate": False,
                    "images_count": 0,
                    "source_path": file_path,
                    "famille_equipement": row.get("famille_equipement", ""),
                    "equipement_id": row.get("equipement_id", ""),
                    "type_document": row.get("type_document", ""),
                    "version": row.get("version", ""),
                    "groupe_acces": row.get("groupe_acces", "").split(",") if row.get("groupe_acces") else [],
                    "extraction_method": "json_structured"
                }
                extracted_pages.append(record)
                summary["total_pages_extracted"] += 1
            except Exception as e:
                summary["errors"].append(f"Erreur extraction JSON {doc_id} : {e}")
                
        # Cas 3 : Image autonome PNG
        elif fmt == "PNG":
            record = {
                "document_id": doc_id,
                "page": 1,
                "total_pages": 1,
                "text": f"ILLUSTRATION TECHNIQUE : {row.get('titre')}\nEquipement : {row.get('equipement_id')} ({row.get('famille_equipement')})\nRemarques : {row.get('remarques')}",
                "char_count": 100,
                "is_empty": False,
                "is_scanned_candidate": False,
                "images_count": 1,
                "source_path": file_path,
                "famille_equipement": row.get("famille_equipement", ""),
                "equipement_id": row.get("equipement_id", ""),
                "type_document": row.get("type_document", ""),
                "version": row.get("version", ""),
                "groupe_acces": row.get("groupe_acces", "").split(",") if row.get("groupe_acces") else [],
                "extraction_method": "image_descriptor"
            }
            extracted_pages.append(record)
            summary["total_pages_extracted"] += 1

    summary["visual_elements_cataloged"] = len(visual_catalog)
    summary["duration_seconds"] = round(time.time() - start_time, 2)
    
    # 4. Sauvegarde des artefacts d'extraction
    pages_json_path = os.path.join(extracted_dir, "extracted_pages.json")
    with open(pages_json_path, "w", encoding="utf-8") as f:
        json.dump(extracted_pages, f, indent=2, ensure_ascii=False)
        
    visuals_json_path = os.path.join(extracted_dir, "visual_elements.json")
    with open(visuals_json_path, "w", encoding="utf-8") as f:
        json.dump(visual_catalog, f, indent=2, ensure_ascii=False)
        
    summary_path = os.path.join(extracted_dir, "ingestion_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        
    return summary


if __name__ == "__main__":
    print("=== LANCEMENT DU PIPELINE D'INGESTION DOCUMENTAIRE MAINTiDOC ===")
    summary = run_ingestion_pipeline()
    print(f"Statut : {summary['status']}")
    print(f"Documents traites : {summary['documents_processed']} / {summary['total_documents_manifest']}")
    print(f"Pages extraites : {summary['total_pages_extracted']}")
    print(f"Documents scannes traites par OCR : {summary['ocr_documents_processed']}")
    print(f"Elements visuels catalogues : {summary['visual_elements_cataloged']}")
    print(f"Duree d'execution : {summary['duration_seconds']} s")
    if summary["errors"]:
        print(f"Erreurs ({len(summary['errors'])}) :", summary["errors"])
    else:
        print("[SUCCES] Ingestion realisee sans aucune erreur !")
