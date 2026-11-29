"""
Module de validation et filtrage de qualite pour corpus_collector.
Verifie :
- La signature binaire reelle (%PDF-) pour refuser le HTML renomme
- L'integrite technique (ouverture PyMuPDF, decryptage, pagination)
- La presence de texte extractible et la detection de documents scannes (besoin OCR avec verification d'images)
- La resolution et la qualite des images (format, dimensions)
- La pertinence technique par rapport au domaine (pompes / compresseurs)
- L'isolation stricte des fichiers non conformes dans corpus/quarantine/
"""

import os
import shutil
from typing import Dict, Any, List, Tuple
import fitz  # PyMuPDF
from PIL import Image

from corpus_collector.config import QUARANTINE_DIR

PUMP_KEYWORDS = {
    "pump", "pompe", "centrifugal", "centrifuge", "impeller", "volute",
    "casing", "mechanical seal", "garniture", "bearing", "palier",
    "vibration", "suction", "discharge", "refoulement", "aspiration",
    "flow", "debit", "head", "npsh", "grundfos", "ksb", "sulzer"
}

COMPRESSOR_KEYWORDS = {
    "compressor", "compresseur", "screw", "vis", "rotary", "rotatif",
    "pressure", "pression", "temperature", "discharge", "air",
    "separator", "separateur", "condensate", "condensats", "filter",
    "filtre", "purge", "oil", "huile", "bar", "psi", "atlas copco",
    "kaeser", "ingersoll"
}


class CorpusValidator:
    """Verificateur de qualite et d'admissibilite documentaire."""

    def __init__(self, quarantine_dir: str = QUARANTINE_DIR):
        self.quarantine_dir = quarantine_dir
        os.makedirs(self.quarantine_dir, exist_ok=True)

    def validate_pdf(
        self,
        filepath: str,
        expected_equipment: str = "all"
    ) -> Dict[str, Any]:
        """
        Valide en profondeur un document PDF telecharge.
        """
        report = {
            "valid": False,
            "filepath": filepath,
            "page_count": 0,
            "total_chars": 0,
            "is_scanned": False,
            "relevance_score": 0.0,
            "quarantined": False,
            "quarantine_reason": None,
            "error": None
        }

        if not os.path.exists(filepath):
            report["error"] = "Fichier introuvable sur le disque."
            return report

        # 1. Verification de la signature binaire PDF reelle
        try:
            with open(filepath, "rb") as f:
                header = f.read(1024)
            if b"%PDF" not in header:
                report["error"] = "Signature binaire PDF (%PDF-) absente du fichier."
                return self._quarantine(filepath, report, "PDF_INVALID_MAGIC_HEADER_DISGUISED_HTML")
        except Exception as e:
            report["error"] = f"Erreur de lecture binaire : {e}"
            return self._quarantine(filepath, report, "FILE_READ_ERROR")

        # 2. Ouverture avec PyMuPDF
        try:
            doc = fitz.open(filepath)
            report["page_count"] = len(doc)
            if report["page_count"] == 0:
                report["error"] = "Le document PDF ne contient aucune page."
                return self._quarantine(filepath, report, "PDF_EMPTY_NO_PAGES")
        except Exception as e:
            report["error"] = f"Echec de decodage PyMuPDF (PDF corrompu) : {e}"
            return self._quarantine(filepath, report, "PDF_CORRUPTED_CANNOT_OPEN")

        # 3. Analyse du texte et verification des images
        extracted_text = []
        has_embedded_images = False
        for p in doc:
            extracted_text.append(p.get_text())
            if len(p.get_images()) > 0:
                has_embedded_images = True
        doc.close()

        full_text = " ".join(extracted_text)
        report["total_chars"] = len(full_text.strip())

        # Detection scan : tres peu de texte ET contient de vraies images raster
        if report["total_chars"] < 40:
            if has_embedded_images:
                report["is_scanned"] = True
            else:
                report["error"] = "Document vide sans texte ni elements visuels."
                return self._quarantine(filepath, report, "PDF_EMPTY_NO_CONTENT")

        # 4. Verification de la pertinence thematique (mots-cles)
        tokens = set(full_text.lower().split())
        matched_pump = len(tokens.intersection(PUMP_KEYWORDS))
        matched_comp = len(tokens.intersection(COMPRESSOR_KEYWORDS))

        if "pompe" in expected_equipment.lower():
            score = matched_pump
        elif "compresseur" in expected_equipment.lower():
            score = matched_comp
        else:
            score = max(matched_pump, matched_comp)

        report["relevance_score"] = float(score)

        # Si le PDF n'est pas un scan et a zero mot-cle technique
        if not report["is_scanned"] and score == 0:
            return self._quarantine(filepath, report, "OFF_TOPIC_NO_INDUSTRIAL_KEYWORDS")

        report["valid"] = True
        return report

    def validate_image(
        self,
        filepath: str,
        expected_equipment: str = "all"
    ) -> Dict[str, Any]:
        """
        Valide l'integrite et la qualite d'une image technique.
        """
        report = {
            "valid": False,
            "filepath": filepath,
            "dimensions": None,
            "format": None,
            "quarantined": False,
            "quarantine_reason": None,
            "error": None
        }

        if not os.path.exists(filepath):
            report["error"] = "Fichier introuvable."
            return report

        try:
            with Image.open(filepath) as img:
                w, h = img.size
                report["dimensions"] = f"{w}x{h}"
                report["format"] = img.format

                # Rejet si dimensions trop reduites (ex: miniatures, icones)
                if w < 250 or h < 250:
                    return self._quarantine(filepath, report, f"IMAGE_DIMENSION_TOO_SMALL_{w}x{h}")

                # Ratio anormalement etire (ex: banniere de publicite)
                ratio = max(w, h) / min(w, h)
                if ratio > 6.0:
                    return self._quarantine(filepath, report, f"IMAGE_ASPECT_RATIO_ABNORMAL_{ratio:.1f}")

        except Exception as e:
            report["error"] = f"Image illisible ou tronquee : {e}"
            return self._quarantine(filepath, report, "IMAGE_CORRUPTED")

        report["valid"] = True
        return report

    def _quarantine(self, filepath: str, report: Dict[str, Any], reason: str) -> Dict[str, Any]:
        """Deplace un fichier inacceptable dans le dossier de quarantaine."""
        report["quarantined"] = True
        report["quarantine_reason"] = reason
        try:
            filename = os.path.basename(filepath)
            dest = os.path.join(self.quarantine_dir, filename)
            # Eviter collision en quarantaine
            base, ext = os.path.splitext(filename)
            c = 1
            while os.path.exists(dest):
                dest = os.path.join(self.quarantine_dir, f"{base}_q{c}{ext}")
                c += 1
            shutil.move(filepath, dest)
            report["filepath"] = dest
        except Exception as e:
            report["error"] = f"Erreur lors du deplacement en quarantaine : {e}"
        return report
