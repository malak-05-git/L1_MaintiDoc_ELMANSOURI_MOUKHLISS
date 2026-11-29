"""
Configuration centrale pour le module corpus_collector de MAINTiDOC.
Gere les chemins d'acces, la liste des fabricants cibles, les categories documentaires,
les seuils de validation et le chargement securise des cles API depuis .env.
"""

import os
from typing import Dict, List
from dotenv import load_dotenv

# Chargement du fichier .env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

CORPUS_ROOT = os.path.join(BASE_DIR, "corpus")
METADATA_DIR = os.path.join(CORPUS_ROOT, "metadata")
QUARANTINE_DIR = os.path.join(CORPUS_ROOT, "quarantine")
REPORTS_DIR = os.path.join(BASE_DIR, "reports", "corpus_collection")

# Structure arborescente officielle du corpus
EQUIPMENT_DIRS = {
    "pompes_centrifuges": os.path.join(CORPUS_ROOT, "pompes_centrifuges"),
    "compresseurs_air": os.path.join(CORPUS_ROOT, "compresseurs_air")
}

CATEGORY_SUBDIRS = [
    "manuals",
    "maintenance_procedures",
    "safety_sheets",
    "technical_diagrams",
    "alarm_tables",
    "control_panel_images",
    "troubleshooting"
]

# Fabricants privilegies
MANUFACTURERS = {
    "pompes_centrifuges": ["Grundfos", "KSB", "Sulzer", "Flowserve", "Xylem", "Wilo"],
    "compresseurs_air": ["Atlas Copco", "Ingersoll Rand", "Kaeser", "Sullair", "Gardner Denver", "CompAir"]
}

# Categories documentaires et termes de recherche
DOCUMENT_THEMES = {
    "pompes_centrifuges": [
        ("manuals", "centrifugal pump installation and maintenance manual"),
        ("troubleshooting", "centrifugal pump troubleshooting guide"),
        ("maintenance_procedures", "centrifugal pump maintenance procedures"),
        ("safety_sheets", "centrifugal pump safety instructions"),
        ("alarm_tables", "centrifugal pump alarm codes"),
        ("troubleshooting", "centrifugal pump vibration diagnosis"),
        ("maintenance_procedures", "centrifugal pump mechanical seal maintenance"),
        ("technical_diagrams", "centrifugal pump exploded view"),
        ("manuals", "centrifugal pump technical specifications")
    ],
    "compresseurs_air": [
        ("manuals", "air compressor installation and maintenance manual"),
        ("troubleshooting", "industrial air compressor troubleshooting"),
        ("maintenance_procedures", "screw compressor maintenance procedures"),
        ("safety_sheets", "air compressor safety instructions"),
        ("alarm_tables", "compressor alarm codes"),
        ("troubleshooting", "compressor pressure and temperature problems"),
        ("manuals", "air compressor technical specifications"),
        ("technical_diagrams", "compressor exploded view"),
        ("maintenance_procedures", "compressor preventive maintenance")
    ]
}

IMAGE_THEMES = {
    "pompes_centrifuges": [
        ("technical_diagrams", "centrifugal pump cross section technical diagram"),
        ("technical_diagrams", "centrifugal pump exploded view parts diagram"),
        ("technical_diagrams", "centrifugal pump impeller volute casing drawing"),
        ("maintenance_procedures", "centrifugal pump mechanical seal cross section"),
        ("maintenance_procedures", "pump bearing assembly technical diagram"),
        ("control_panel_images", "centrifugal pump control panel indicators gauges")
    ],
    "compresseurs_air": [
        ("technical_diagrams", "screw compressor working principle diagram"),
        ("technical_diagrams", "air compressor exploded view parts schematic"),
        ("technical_diagrams", "industrial compressor pneumatic circuit diagram"),
        ("control_panel_images", "air compressor control panel gauge display"),
        ("technical_diagrams", "air compressor filter separator schematic"),
        ("control_panel_images", "pressure gauge temperature indicator compressor")
    ]
}

# Parametres reseau
DOWNLOAD_TIMEOUT = int(os.environ.get("COLLECTOR_TIMEOUT", "25"))
MAX_DOWNLOAD_RETRIES = int(os.environ.get("COLLECTOR_RETRIES", "2"))
MAX_PDF_SIZE_MB = int(os.environ.get("MAX_PDF_SIZE_MB", "60"))
MIN_IMAGE_DIM = (300, 300)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36 MAINTiDOC-Academic-Collector/1.0"
)

# Cles API optionnelles
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID", "")
SERPAPI_API_KEY = os.environ.get("SERPAPI_API_KEY", "")


def init_corpus_directories():
    """Cree l'arborescence des dossiers si elle n'existe pas encore."""
    for eq, eq_dir in EQUIPMENT_DIRS.items():
        for cat in CATEGORY_SUBDIRS:
            os.makedirs(os.path.join(eq_dir, cat), exist_ok=True)
            
    os.makedirs(METADATA_DIR, exist_ok=True)
    os.makedirs(QUARANTINE_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
