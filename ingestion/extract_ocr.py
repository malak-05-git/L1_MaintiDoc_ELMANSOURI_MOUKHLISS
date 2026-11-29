"""
Module d'OCR pour les documents scannes ou images raster sans couche texte native.
Convertit les pages PDF en images haute resolution (300 DPI), applique un pretraitement,
tente l'OCR local via Tesseract / pytesseract, conserve la page d'origine et signale
les extractions faibles ou vides sans inventer de texte.
"""

import os
import shutil
import fitz  # PyMuPDF
from PIL import Image, ImageOps, ImageFilter
from typing import Dict, Any, Optional

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False


def detect_tesseract_binary() -> Optional[str]:
    """Recherche l'executable tesseract dans le PATH et les emplacements Windows standards."""
    custom_path = os.environ.get("TESSERACT_CMD")
    if custom_path and os.path.exists(custom_path):
        return custom_path
        
    shutil_path = shutil.which("tesseract")
    if shutil_path:
        return shutil_path
        
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Users\DELL\AppData\Local\Programs\Tesseract-OCR\tesseract.exe",
        r"C:\Users\DELL\AppData\Local\Tesseract-OCR\tesseract.exe"
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def preprocess_image_for_ocr(image: Image.Image) -> Image.Image:
    """Pretraitement de l'image : passage en niveaux de gris, contraste et netteté."""
    gray = ImageOps.grayscale(image)
    # Augmentation du contraste
    contrast = ImageOps.autocontrast(gray, cutoff=2)
    # Filtre de leger renforcement des contours
    sharpened = contrast.filter(ImageFilter.SHARPEN)
    return sharpened


def run_ocr_on_pdf_page(pdf_path: str, page_num: int, output_img_dir: str = None) -> Dict[str, Any]:
    """
    Rend une page PDF en image 300 DPI et execute l'OCR local si Tesseract est disponible.
    
    Args:
        pdf_path: Chemin vers le PDF scanne.
        page_num: Numero de page (base 1).
        output_img_dir: Repertoire de sauvegarde de l'image numerisee.
        
    Returns:
        Dictionnaire contenant le statut, le texte extrait, et le chemin de l'image.
    """
    tesseract_bin = detect_tesseract_binary()
    if tesseract_bin and PYTESSERACT_AVAILABLE:
        pytesseract.pytesseract.tesseract_cmd = tesseract_bin

    doc = fitz.open(pdf_path)
    page_idx = page_num - 1
    if page_idx < 0 or page_idx >= len(doc):
        doc.close()
        raise IndexError(f"Page {page_num} hors limites pour {pdf_path} ({len(doc)} pages)")
        
    page = doc[page_idx]
    # Rendu 300 DPI pour fidelite OCR
    pix = page.get_pixmap(dpi=300)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()

    # Sauvegarde de l'image de la page scannée
    img_save_path = None
    if output_img_dir:
        os.makedirs(output_img_dir, exist_ok=True)
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        img_save_path = os.path.join(output_img_dir, f"{base_name}_page_{page_num}_scan.png")
        img.save(img_save_path, "PNG")

    preprocessed_img = preprocess_image_for_ocr(img)

    result = {
        "pdf_path": pdf_path,
        "page": page_num,
        "rendered_image_path": img_save_path,
        "ocr_text": "",
        "char_count": 0,
        "status": "pending",
        "tesseract_detected": tesseract_bin is not None,
        "tesseract_path": tesseract_bin,
        "confidence": 0.0,
        "warning": None
    }

    if not PYTESSERACT_AVAILABLE:
        result["status"] = "error_missing_pytesseract"
        result["warning"] = "Module python pytesseract non installe."
        return result

    if not tesseract_bin:
        result["status"] = "tesseract_binary_not_found"
        result["warning"] = (
            "Binaire OCR tesseract.exe introuvable sur le systeme hote. "
            "Page scannée rendue en image raster 300 DPI pour conservation de la preuve visuelle. "
            "Aucun texte invente conformement aux exigences de rigueur."
        )
        return result

    try:
        # Essayer en francais avec repli anglais
        text = pytesseract.image_to_string(preprocessed_img, lang="fra")
        if not text.strip():
            text = pytesseract.image_to_string(preprocessed_img, lang="eng")
            
        result["ocr_text"] = text.strip()
        result["char_count"] = len(result["ocr_text"])
        result["status"] = "success" if result["char_count"] > 20 else "weak_extraction"
        if result["status"] == "weak_extraction":
            result["warning"] = "Extraction OCR faible (< 20 caracteres extraits)."
    except Exception as e:
        result["status"] = "ocr_execution_error"
        result["warning"] = f"Erreur lors de l'appel tesseract : {e}"

    return result


if __name__ == "__main__":
    import sys
    test_pdf = sys.argv[1] if len(sys.argv) > 1 else "corpus/documents/securite_energies_pc_100.pdf"
    if os.path.exists(test_pdf):
        print(f"Test OCR sur : {test_pdf}")
        res = run_ocr_on_pdf_page(test_pdf, 1, "data/extracted/ocr_rendered")
        print("Resultat OCR :", res["status"])
        print("Tesseract detecte :", res["tesseract_detected"])
        print("Avertissement :", res["warning"])
        if res["ocr_text"]:
            print("Extrait OCR :", res["ocr_text"][:200])
    else:
        print(f"Fichier introuvable : {test_pdf}")
