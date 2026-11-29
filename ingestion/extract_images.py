"""
Module d'extraction et de preparation des elements visuels (images, schemas, panneaux).
Prepare les metadonnees pour l'integration ulterieure du modele VLM (Semaine 3).
Conserve : document_id, page, element_id, equipment_id, famille_equipement, chemin_image, type_contenu_visuel.
Distingue scrupuleusement illustrations synthetiques, schemas et scans de documents.
"""

import os
import shutil
import fitz  # PyMuPDF
from PIL import Image
from typing import List, Dict, Any


def process_standalone_images(corpus_dir: str, target_dir: str, inventory_rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Traite et catalogue les images PNG autonomes (ex: illustrations de panneaux)."""
    visual_records = []
    os.makedirs(target_dir, exist_ok=True)
    
    for row in inventory_rows:
        if row.get("format", "").upper() == "PNG":
            rel_path = row.get("fichier", "")
            src_path = os.path.join(corpus_dir, rel_path)
            if not os.path.exists(src_path):
                continue
                
            dest_filename = os.path.basename(rel_path)
            dest_path = os.path.join(target_dir, dest_filename)
            shutil.copy2(src_path, dest_path)
            
            # Recuperation des dimensions
            with Image.open(dest_path) as im:
                w, h = im.size
                mode = im.mode
                
            doc_id = row.get("document_id", "")
            element_id = f"fig_{doc_id}"
            
            record = {
                "document_id": doc_id,
                "page": 1,
                "element_id": element_id,
                "equipment_id": row.get("equipement_id", ""),
                "famille_equipement": row.get("famille_equipement", ""),
                "chemin_image": os.path.relpath(dest_path, os.path.dirname(os.path.dirname(target_dir))).replace("\\", "/"),
                "absolute_path": dest_path,
                "type_contenu_visuel": "illustration_panneau_synthetique",
                "titre": row.get("titre", ""),
                "dimensions": f"{w}x{h}",
                "format": "PNG",
                "remarques": "Illustration synthetique de pupitre de commande (ne pas confondre avec photo reelle)."
            }
            visual_records.append(record)
            
    return visual_records


def extract_embedded_pdf_images(pdf_path: str, doc_id: str, target_dir: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    Extrait les images integrees dans un fichier PDF.
    Si le PDF est un schema vectoriel sans image bitmap, extrait un apercu rendu du schema.
    """
    metadata = metadata or {}
    visual_records = []
    os.makedirs(target_dir, exist_ok=True)
    
    doc = fitz.open(pdf_path)
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    is_schema = "schema" in doc_id.lower() or metadata.get("type_document") == "schema_vectoriel"
    
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        page_num = page_idx + 1
        image_list = page.get_images(full=True)
        
        # 1. Images bitmaps integrees
        for img_idx, img_info in enumerate(image_list):
            xref = img_info[0]
            base_img = doc.extract_image(xref)
            img_bytes = base_img["image"]
            img_ext = base_img["ext"]
            
            element_id = f"img_{base_name}_p{page_num}_{img_idx+1}"
            out_filename = f"{element_id}.{img_ext}"
            out_path = os.path.join(target_dir, out_filename)
            
            with open(out_path, "wb") as f:
                f.write(img_bytes)
                
            rec = {
                "document_id": doc_id,
                "page": page_num,
                "element_id": element_id,
                "equipment_id": metadata.get("equipement_id", ""),
                "famille_equipement": metadata.get("famille_equipement", ""),
                "chemin_image": os.path.relpath(out_path, os.path.dirname(os.path.dirname(target_dir))).replace("\\", "/"),
                "absolute_path": out_path,
                "type_contenu_visuel": "image_extraite_pdf_scan" if "securite_energies" in doc_id or "procedure_condensats" in doc_id else "image_extraite_pdf",
                "titre": f"Image extraite {doc_id} Page {page_num}",
                "dimensions": f"{base_img.get('width', 0)}x{base_img.get('height', 0)}",
                "format": img_ext.upper(),
                "remarques": "Image raster incorporee dans le flux PDF."
            }
            visual_records.append(rec)
            
        # 2. Si c'est un schema vectoriel sans bitmap, generer le rendu visuel vectoriel (150 DPI)
        if is_schema and len(image_list) == 0:
            pix = page.get_pixmap(dpi=150)
            element_id = f"schema_rendu_{base_name}_p{page_num}"
            out_filename = f"{element_id}.png"
            out_path = os.path.join(target_dir, out_filename)
            pix.save(out_path)
            
            rec = {
                "document_id": doc_id,
                "page": page_num,
                "element_id": element_id,
                "equipment_id": metadata.get("equipement_id", ""),
                "famille_equipement": metadata.get("famille_equipement", ""),
                "chemin_image": os.path.relpath(out_path, os.path.dirname(os.path.dirname(target_dir))).replace("\\", "/"),
                "absolute_path": out_path,
                "type_contenu_visuel": "schema_vectoriel_rendu",
                "titre": f"Rendu schema vectoriel {doc_id}",
                "dimensions": f"{pix.width}x{pix.height}",
                "format": "PNG",
                "remarques": "Schema vectoriel rendu en image haute definition pour analyse VLM."
            }
            visual_records.append(rec)
            
    doc.close()
    return visual_records


if __name__ == "__main__":
    print("Module d'extraction d'images pret.")
