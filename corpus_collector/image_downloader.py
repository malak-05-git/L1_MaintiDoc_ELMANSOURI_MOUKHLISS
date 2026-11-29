"""
Telechargeur et verificateur d'images techniques pour corpus_collector.
Verifie :
- Format reel d'image (JPG, PNG, WEBP) via Pillow
- Rejet strict des images corrompues, tronquees ou des icones de basse resolution
- Dedoublonnage par empreinte SHA-256
- Dedoublonnage par similarite visuelle via Perceptual Difference Hash (dHash)
"""

import os
import io
import re
import time
from typing import Dict, Any, Optional, Tuple
import requests
from PIL import Image

from corpus_collector.config import (
    DOWNLOAD_TIMEOUT,
    MAX_DOWNLOAD_RETRIES,
    MIN_IMAGE_DIM,
    USER_AGENT
)
from corpus_collector.metadata_manager import MetadataManager

SUPPORTED_FORMATS = {"JPEG", "JPG", "PNG", "WEBP"}


def calculate_dhash(image: Image.Image, hash_size: int = 8) -> str:
    """
    Calcule le hachage perceptuel de difference (dHash 64 bits).
    Permet d'identifier des images identiques ou tres similaires
    meme apres recompression, redimensionnement ou changement de format.
    """
    # Redimensionnement a (hash_size + 1, hash_size) et passage en niveaux de gris
    resized = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = list(resized.getdata())
    
    # Comparaison des pixels adjacents ligne par ligne
    diff = []
    for row in range(hash_size):
        row_start = row * (hash_size + 1)
        for col in range(hash_size):
            p1 = pixels[row_start + col]
            p2 = pixels[row_start + col + 1]
            diff.append(p1 > p2)
            
    # Conversion du tableau booleen en chaine hexadecimale (16 caracteres)
    decimal_val = 0
    hex_str = []
    for idx, bit in enumerate(diff):
        if bit:
            decimal_val += 1 << (idx % 4)
        if (idx % 4) == 3:
            hex_str.append(f"{decimal_val:x}")
            decimal_val = 0
            
    return "".join(hex_str)


def hamming_distance(hash1: str, hash2: str) -> int:
    """Calcule la distance de Hamming entre deux dHashes hexadecimaux."""
    if not hash1 or not hash2 or len(hash1) != len(hash2):
        return 999
    val1 = int(hash1, 16)
    val2 = int(hash2, 16)
    return bin(val1 ^ val2).count("1")


class ImageDownloader:
    """Gestionnaire de telechargement et d'analyse de conformite visuelle."""

    def __init__(self, metadata_manager: Optional[MetadataManager] = None):
        self.meta_mgr = metadata_manager or MetadataManager()
        self.headers = {"User-Agent": USER_AGENT}
        self.min_width, self.min_height = MIN_IMAGE_DIM

    def download_image(
        self,
        url: str,
        destination_dir: str,
        custom_filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Telecharge, valide et analyse une image technique.

        Args:
            url: URL directe de l'image.
            destination_dir: Repertoire de destination.
            custom_filename: Nom de fichier suggere optionnel.

        Returns:
            Dictionnaire detaille de l'operation.
        """
        os.makedirs(destination_dir, exist_ok=True)
        result = {
            "status": "FAILED",
            "url": url,
            "filepath": None,
            "filename": None,
            "dimensions": None,
            "format": None,
            "file_size_bytes": 0,
            "sha256": None,
            "visual_hash": None,
            "http_code": 0,
            "error": None
        }

        # 1. Requete HTTP avec reessais
        response = None
        for attempt in range(1, MAX_DOWNLOAD_RETRIES + 1):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=DOWNLOAD_TIMEOUT,
                    allow_redirects=True
                )
                result["http_code"] = response.status_code
                if response.status_code == 200:
                    break
            except Exception as e:
                if attempt == MAX_DOWNLOAD_RETRIES:
                    result["error"] = f"Echec de connexion : {e}"
                    self.meta_mgr.log_download(url, status="HTTP_ERROR", file_type="image", message=result["error"])
                    return result
                time.sleep(1.5 * attempt)

        if not response or response.status_code != 200:
            result["error"] = f"Code HTTP invalide : {result['http_code']}"
            self.meta_mgr.log_download(url, status="HTTP_ERROR", file_type="image", http_code=result["http_code"], message=result["error"])
            return result

        raw_bytes = response.content
        result["file_size_bytes"] = len(raw_bytes)

        if len(raw_bytes) < 100:
            result["error"] = "Fichier image vide ou tronque."
            self.meta_mgr.log_download(url, status="CORRUPTED", file_type="image", message=result["error"])
            return result

        # 2. Verification de l'integrite de l'image via Pillow
        try:
            img = Image.open(io.BytesIO(raw_bytes))
            img.verify() # Verifie l'integrite sans decoder completement
            # Rouvrir apres verify car verify() invalide le flux
            img = Image.open(io.BytesIO(raw_bytes))
            w, h = img.size
            img_format = (img.format or "").upper()
            result["dimensions"] = f"{w}x{h}"
            result["format"] = img_format
        except Exception as e:
            result["error"] = f"Fichier non reconnu comme image valide ou corrompu : {e}"
            self.meta_mgr.log_download(url, status="CORRUPTED", file_type="image", message=result["error"])
            return result

        # 3. Verification du format et des dimensions minimales
        if img_format not in SUPPORTED_FORMATS:
            result["error"] = f"Format non supporte : {img_format}. Formats acceptes : {SUPPORTED_FORMATS}"
            self.meta_mgr.log_download(url, status="MIME_INVALID", file_type="image", message=result["error"])
            return result

        if w < self.min_width or h < self.min_height:
            result["error"] = f"Resolution trop faible ({w}x{h}). Minimum requis pour analyse technique : {self.min_width}x{self.min_height}."
            self.meta_mgr.log_download(url, status="LOW_RESOLUTION", file_type="image", message=result["error"])
            return result

        # 4. Calcul SHA-256 et dHash
        sha256 = self.meta_mgr.calculate_bytes_sha256(raw_bytes)
        visual_hash = calculate_dhash(img)
        result["sha256"] = sha256
        result["visual_hash"] = visual_hash

        # Verification des doublons exacts
        if sha256 in self.meta_mgr.get_existing_hashes():
            result["status"] = "DUPLICATE"
            result["error"] = f"Doublon binaire exact (SHA-256 : {sha256[:12]}...)"
            self.meta_mgr.log_download(url, status="DUPLICATE_SHA256", file_type="image", message=result["error"])
            return result

        # Verification des doublons visuels (distance Hamming <= 4 sur 64 bits)
        existing_vhashes = self.meta_mgr.get_existing_visual_hashes()
        for ex_vhash in existing_vhashes:
            if hamming_distance(visual_hash, ex_vhash) <= 4:
                result["status"] = "DUPLICATE_VISUAL"
                result["error"] = f"Doublon visuel quasi-identique detecte (dHash match : {ex_vhash})"
                self.meta_mgr.log_download(url, status="DUPLICATE_VISUAL", file_type="image", message=result["error"])
                return result

        # 5. Nommage et ecriture sur disque
        ext = f".{img_format.lower()}" if img_format != "JPEG" else ".jpg"
        if custom_filename:
            filename = custom_filename if custom_filename.lower().endswith(ext) else custom_filename + ext
        else:
            filename = self._extract_filename(url, ext)

        filename = re.sub(r'[^\w\-_\.]', '_', filename)
        target_path = os.path.join(destination_dir, filename)

        base_name, f_ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(target_path):
            filename = f"{base_name}_{counter}{f_ext}"
            target_path = os.path.join(destination_dir, filename)
            counter += 1

        try:
            with open(target_path, "wb") as f:
                f.write(raw_bytes)
            result["status"] = "SUCCESS"
            result["filepath"] = target_path
            result["filename"] = filename
            self.meta_mgr.log_download(url, status="SUCCESS", file_type="image", http_code=200, message=f"Image enregistree ({w}x{h}) : {filename}")
        except Exception as e:
            result["error"] = f"Erreur d'ecriture disque : {e}"
            self.meta_mgr.log_download(url, status="DISK_ERROR", file_type="image", message=result["error"])

        return result

    def _extract_filename(self, url: str, default_ext: str) -> str:
        path = url.split("?")[0].split("#")[0]
        name = os.path.basename(path)
        if name and "." in name:
            return name
        return f"image_{int(time.time())}{default_ext}"
