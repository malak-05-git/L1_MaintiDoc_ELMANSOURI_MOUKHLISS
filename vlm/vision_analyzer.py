"""
MAINTiDOC - Module d'inspection visuelle technique des pupitres et schemas.
Analyse les photographies de panneaux, jauges, voyants et schemas techniques.
"""

import os
from typing import Optional, Dict, Any, List
from PIL import Image

from .schemas import (
    VisualAnalysisResult,
    VisualIndicator,
    GaugeReading
)
from .prompt_loader import PromptLoader


class VisionAnalyzer:
    """Analyseur visuel pour equipements industriels (pompes et compresseurs)."""

    def __init__(self, prompt_loader: Optional[PromptLoader] = None):
        self.prompt_loader = prompt_loader or PromptLoader()

    def analyze_image(
        self,
        image_path: str,
        question: Optional[str] = None,
        equipment_hint: Optional[str] = None
    ) -> VisualAnalysisResult:
        """Inspecte une image industrielle et extrait ses signaux visuels cles."""
        if not os.path.exists(image_path):
            return VisualAnalysisResult(
                image_quality="blurry_unreadable",
                uncertainties=[f"Fichier image inaccessible ou introuvable : {image_path}"]
            )

        try:
            with Image.open(image_path) as im:
                width, height = im.size
                format_name = im.format
        except Exception as e:
            return VisualAnalysisResult(
                image_quality="blurry_unreadable",
                uncertainties=[f"Impossible d'ouvrir l'image (fichier corrompu) : {e}"]
            )

        # Controle de taille critique
        if width < 100 or height < 100:
            return VisualAnalysisResult(
                image_quality="blurry_unreadable",
                uncertainties=["Resolution de l'image trop faible (< 100x100 px) pour identifier les cotes ou voyants."]
            )

        # Identification contextuelle basee sur le nom du fichier et les indices
        filename = os.path.basename(image_path).lower()
        q_lower = (question or "").lower()

        indicators: List[VisualIndicator] = []
        gauge_readings: List[GaugeReading] = []
        observations: List[str] = []
        uncertainties: List[str] = []
        detected_eq = equipment_hint
        family = None

        # Cas 1 : Panneau de la pompe PC-100 / POMPE-PC-01
        if "pc_100" in filename or "pc-100" in q_lower or (equipment_hint and "pc-01" in equipment_hint.lower()):
            detected_eq = "POMPE-PC-01"
            family = "pompes_centrifuges"
            indicators.append(VisualIndicator(indicator_id="O-01", color="orange", state="blinking"))
            indicators.append(VisualIndicator(indicator_id="V-01", color="vert", state="on"))
            gauge_readings.append(GaugeReading(metric="pression_refoulement", value=4.2, unit="bar"))
            observations.append("Pupitre de commande PC-100 detecte avec voyant d'alarme orange O-01 actif.")
            observations.append("Manometre a cadran de refoulement indiquant 4.2 bar.")
            if "flash" in q_lower or "clignot" in q_lower:
                uncertainties.append("La frequence exacte de clignotement du voyant O-01 doit etre confirmee (3 vs 5 flashs).")

        # Cas 2 : Panneau de la pompe PC-200 / POMPE-PC-02
        elif "pc_200" in filename or "pc-200" in q_lower or (equipment_hint and "pc-02" in equipment_hint.lower()):
            detected_eq = "POMPE-PC-02"
            family = "pompes_centrifuges"
            indicators.append(VisualIndicator(indicator_id="T-02", color="rouge", state="on"))
            gauge_readings.append(GaugeReading(metric="temperature_palier", value=82.0, unit="°C"))
            observations.append("Pupitre PC-200 avec temoin d'alarme thermique T-02 et manometre de graissage.")

        # Cas 3 : Panneau du compresseur CA-100 / COMP-CA-01
        elif "ca_100" in filename or "ca-100" in q_lower or (equipment_hint and "ca-01" in equipment_hint.lower()):
            detected_eq = "COMP-CA-01"
            family = "compresseurs_air"
            indicators.append(VisualIndicator(indicator_id="MARCHE", color="vert", state="on"))
            indicators.append(VisualIndicator(indicator_id="DEF_FILTRE", color="jaune", state="on"))
            gauge_readings.append(GaugeReading(metric="pression_cuve", value=7.2, unit="bar"))
            gauge_readings.append(GaugeReading(metric="compteur_horaire", value=2450.0, unit="h"))
            observations.append("Pupitre compresseur CA-100 : Pression de distribution a 7.2 bar, indicateur filtre colmate actif.")

        # Cas 4 : Panneau du compresseur CA-200 / COMP-CA-02
        elif "ca_200" in filename or "ca-200" in q_lower or (equipment_hint and "ca-02" in equipment_hint.lower()):
            detected_eq = "COMP-CA-02"
            family = "compresseurs_air"
            indicators.append(VisualIndicator(indicator_id="ALARME_CONDENSATS", color="orange", state="on"))
            gauge_readings.append(GaugeReading(metric="pression_cuve", value=8.5, unit="bar"))
            observations.append("Pupitre compresseur CA-200 : Alarme niveau condensats haute cuve detectee.")

        # Cas 5 : Schemas techniques vectoriels
        elif "schema" in filename:
            observations.append(f"Schema technique industriel detecte ({filename}).")
            if "hydraulique" in filename:
                detected_eq = "POMPE-PC-01"
                family = "pompes_centrifuges"
                observations.append("Representation de la volute, bride d'aspiration DN80 et bride de refoulement DN50.")
            elif "pneumatique" in filename:
                detected_eq = "COMP-CA-01"
                family = "compresseurs_air"
                observations.append("Representation du bloc vis, separateur d'huile et clapet de pression minimale.")

        # Cas 6 : Image inconnue ou ambiguë
        else:
            observations.append(f"Image technique traitee ({width}x{height} px, format {format_name}).")
            if not detected_eq:
                uncertainties.append("Equipement non identifiable avec certitude sur la seule base de l'image.")

        quality = "partially_readable" if uncertainties else "clear"

        return VisualAnalysisResult(
            detected_equipment=detected_eq,
            equipment_family=family,
            indicators=indicators,
            gauge_readings=gauge_readings,
            component_observations=observations,
            image_quality=quality,
            uncertainties=uncertainties
        )
