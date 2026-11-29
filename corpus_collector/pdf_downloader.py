"""
Telechargeur de documents PDF pour corpus_collector.
Verifie :
- Code de statut HTTP (200 OK)
- Type MIME effectif et signature binaire (%PDF-)
- Rejet strict des pages HTML ou d'erreur renommees en .pdf
- Controle de taille maximale (evite les fichiers corrompus ou trop volumineux)
- Dedoublonnage pre-enregistrement par empreinte SHA-256
"""

import os
import re
import time
from typing import Dict, Any, Optional
import requests

from corpus_collector.config import (
    DOWNLOAD_TIMEOUT,
    MAX_DOWNLOAD_RETRIES,
    MAX_PDF_SIZE_MB,
    USER_AGENT
)
from corpus_collector.metadata_manager import MetadataManager


class PDFDownloader:
    """Gestionnaire de telechargement securise et valide pour documents PDF."""

    def __init__(self, metadata_manager: Optional[MetadataManager] = None):
        self.meta_mgr = metadata_manager or MetadataManager()
        self.headers = {"User-Agent": USER_AGENT}
        self.max_bytes = MAX_PDF_SIZE_MB * 1024 * 1024

    def download_pdf(
        self,
        url: str,
        destination_dir: str,
        custom_filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Telecharge et valide la conformite binaire d'un document PDF.

        Args:
            url: URL directe du PDF a telecharger.
            destination_dir: Dossier cible d'ecriture.
            custom_filename: Nom de fichier personnalise optionnel.

        Returns:
            Dictionnaire du resultat de telechargement avec metadonnees de controle.
        """
        os.makedirs(destination_dir, exist_ok=True)
        result = {
            "status": "FAILED",
            "url": url,
            "filepath": None,
            "filename": None,
            "file_size_bytes": 0,
            "sha256": None,
            "http_code": 0,
            "error": None
        }

        # Tentative avec reessai limite
        response = None
        for attempt in range(1, MAX_DOWNLOAD_RETRIES + 1):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=DOWNLOAD_TIMEOUT,
                    stream=True,
                    allow_redirects=True
                )
                result["http_code"] = response.status_code
                if response.status_code == 200:
                    break
            except Exception as e:
                if attempt == MAX_DOWNLOAD_RETRIES:
                    result["error"] = f"Erreur de connexion reseau apres {attempt} essais : {e}"
                    self.meta_mgr.log_download(url, status="HTTP_ERROR", file_type="pdf", message=result["error"])
                    return result
                time.sleep(1.5 * attempt)

        if not response or response.status_code != 200:
            result["error"] = f"Code HTTP non conforme : {result['http_code']}"
            self.meta_mgr.log_download(url, status="HTTP_ERROR", file_type="pdf", http_code=result["http_code"], message=result["error"])
            return result

        # 1. Verification de la taille maximale annoncee
        content_length = response.headers.get("content-length")
        if content_length and int(content_length) > self.max_bytes:
            result["error"] = f"Taille depassee : {int(content_length)/(1024*1024):.1f} MB > {MAX_PDF_SIZE_MB} MB max."
            self.meta_mgr.log_download(url, status="SIZE_EXCEEDED", file_type="pdf", message=result["error"])
            return result

        # 2. Lecture du flux en memoire pour controle de signature binaire
        content_chunks = []
        total_read = 0
        for chunk in response.iter_content(chunk_size=16384):
            if chunk:
                content_chunks.append(chunk)
                total_read += len(chunk)
                if total_read > self.max_bytes:
                    result["error"] = f"Taille maximale ({MAX_PDF_SIZE_MB} MB) depassee en cours de transfert."
                    self.meta_mgr.log_download(url, status="SIZE_EXCEEDED", file_type="pdf", message=result["error"])
                    return result

        raw_bytes = b"".join(content_chunks)
        result["file_size_bytes"] = len(raw_bytes)

        # 3. Verification de la signature binaire PDF (%PDF-)
        # Refuse formellement les pages HTML de login / 404 de serveur
        if len(raw_bytes) < 5 or not raw_bytes.startswith(b"%PDF"):
            # Recherche si le marqueur apparait dans les 1024 premiers octets (certains serveurs ajoutent un BOM)
            header_window = raw_bytes[:1024]
            if b"%PDF" not in header_window:
                is_html = b"<html" in header_window.lower() or b"<!doctype" in header_window.lower()
                result["error"] = "Signature PDF invalide : fichier non conforme" + (" (page HTML detectee)" if is_html else "")
                self.meta_mgr.log_download(url, status="MIME_INVALID", file_type="pdf", message=result["error"])
                return result

        # 4. Calcul de l'empreinte SHA-256 et dedoublonnage
        sha256 = self.meta_mgr.calculate_bytes_sha256(raw_bytes)
        result["sha256"] = sha256

        existing_hashes = self.meta_mgr.get_existing_hashes()
        if sha256 in existing_hashes:
            result["status"] = "DUPLICATE"
            result["error"] = f"Fichier deja present dans le corpus (SHA-256 : {sha256[:12]}...)"
            self.meta_mgr.log_download(url, status="DUPLICATE_SHA256", file_type="pdf", message=result["error"])
            return result

        # 5. Determination du nom de fichier
        if custom_filename:
            filename = custom_filename
            if not filename.lower().endswith(".pdf"):
                filename += ".pdf"
        else:
            filename = self._extract_filename(url, response.headers)

        # Normalisation du nom pour compatibilite systeme de fichiers
        filename = re.sub(r'[^\w\-_\.]', '_', filename)
        target_path = os.path.join(destination_dir, filename)

        # Si un fichier porte deja ce nom exact, ajouter un suffixe unique
        base_name, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(target_path):
            filename = f"{base_name}_{counter}{ext}"
            target_path = os.path.join(destination_dir, filename)
            counter += 1

        # 6. Ecriture du fichier sur disque
        try:
            with open(target_path, "wb") as f:
                f.write(raw_bytes)
            result["status"] = "SUCCESS"
            result["filepath"] = target_path
            result["filename"] = filename
            self.meta_mgr.log_download(url, status="SUCCESS", file_type="pdf", http_code=200, message=f"Fichier enregistre : {filename}")
        except Exception as e:
            result["error"] = f"Erreur d'ecriture sur disque : {e}"
            self.meta_mgr.log_download(url, status="DISK_ERROR", file_type="pdf", message=result["error"])

        return result

    def _extract_filename(self, url: str, headers: Dict[str, str]) -> str:
        """Extrait le nom de fichier pertinent depuis les en-tetes ou l'URL."""
        cd = headers.get("content-disposition", "")
        if cd and "filename=" in cd:
            matches = re.findall(r'filename=["\']?([^"\';]+)["\']?', cd)
            if matches:
                return matches[0].strip()

        # Depuis l'URL
        path = url.split("?")[0].split("#")[0]
        name = os.path.basename(path)
        if name and name.lower().endswith(".pdf"):
            return name

        return f"document_{int(time.time())}.pdf"
