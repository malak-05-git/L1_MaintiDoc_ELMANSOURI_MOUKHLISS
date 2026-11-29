"""
Module d'extraction native de texte et metadonnees PDF avec PyMuPDF (fitz).
Conserve strictement document_id, page (base 1), tableaux et detecte les pages vides/scannees.
"""

import os
import fitz  # PyMuPDF
from typing import List, Dict, Any


def extract_pdf_pages(pdf_path: str, document_id: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    Extrait le texte de chaque page d'un fichier PDF avec conservation des metadonnees.
    
    Args:
        pdf_path: Chemin absolu ou relatif vers le fichier PDF.
        document_id: Identifiant unique et immuable du document.
        metadata: Dictionnaire optionnel issu de inventaire.csv.
        
    Returns:
        Liste de dictionnaires contenant pour chaque page le texte et les indicateurs.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Fichier PDF introuvable : {pdf_path}")
        
    metadata = metadata or {}
    results = []
    
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    
    for page_idx in range(total_pages):
        page = doc[page_idx]
        page_num = page_idx + 1
        raw_text = page.get_text("text").strip()
        
        # Detection des images incorporees dans la page
        image_list = page.get_images(full=True)
        images_count = len(image_list)
        
        # Detection des pages scannées ou sans texte exploitable
        is_empty = len(raw_text) == 0
        is_scanned_candidate = len(raw_text) < 30 and (images_count > 0 or is_empty)
        
        page_record = {
            "document_id": document_id,
            "page": page_num,
            "total_pages": total_pages,
            "text": raw_text,
            "char_count": len(raw_text),
            "is_empty": is_empty,
            "is_scanned_candidate": is_scanned_candidate,
            "images_count": images_count,
            "source_path": pdf_path,
            "famille_equipement": metadata.get("famille_equipement", ""),
            "equipement_id": metadata.get("equipement_id", ""),
            "type_document": metadata.get("type_document", ""),
            "version": metadata.get("version", ""),
            "groupe_acces": metadata.get("groupe_acces", "").split(",") if metadata.get("groupe_acces") else [],
            "extraction_method": "pymupdf_native"
        }
        results.append(page_record)
        
    doc.close()
    return results


if __name__ == "__main__":
    import sys
    test_file = sys.argv[1] if len(sys.argv) > 1 else "corpus/documents/manuel_pompe_pc_01.pdf"
    if os.path.exists(test_file):
        pages = extract_pdf_pages(test_file, "test_doc")
        print(f"Extrait {len(pages)} pages de {test_file}:")
        for p in pages:
            print(f"- Page {p['page']} : {p['char_count']} chars, Scanned: {p['is_scanned_candidate']}")
    else:
        print(f"Fichier de test non trouve : {test_file}")
