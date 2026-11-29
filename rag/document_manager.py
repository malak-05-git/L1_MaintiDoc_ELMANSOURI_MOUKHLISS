"""
MAINTiDOC - Gestionnaire documentaire et Moteur RAG Multi-Documents Réels.
Gère l'ingestion de manuels PDF réels, le découpage sémantique cohérent,
l'extraction des figures/schémas, l'indexation vectorielle Qdrant et le registre.
"""

import os
import re
import json
import time
import hashlib
from typing import List, Dict, Any, Optional, Callable, Tuple
from datetime import datetime

import pymupdf
from PIL import Image

from rag.embeddings import get_text_embedder, EMBEDDING_DIM
from rag.vector_store import QdrantVectorStore

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
FIGURES_DIR = os.path.join(BASE_DIR, "data", "images", "figures")
REGISTRY_PATH = os.path.join(BASE_DIR, "data", "processed", "registry.json")
COLLECTION_NAME = "maintidoc_corpus"


def compute_sha256(filepath: str) -> str:
    """Calcule l'empreinte cryptographique SHA-256 d'un fichier."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


class DocumentManager:
    """Gestionnaire du cycle de vie des manuels techniques réels."""

    def __init__(self, raw_dir: str = RAW_DIR, registry_path: str = REGISTRY_PATH):
        self.raw_dir = raw_dir
        self.registry_path = registry_path
        self.figures_dir = FIGURES_DIR
        os.makedirs(self.raw_dir, exist_ok=True)
        os.makedirs(self.figures_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
        self.registry: Dict[str, Dict[str, Any]] = self._load_registry()
        self.embedder = get_text_embedder()
        self.vector_store = QdrantVectorStore()

    def _load_registry(self) -> Dict[str, Dict[str, Any]]:
        """Charge le registre des documents indexés."""
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_registry(self):
        """Sauvegarde l'état du registre sur disque."""
        with open(self.registry_path, "w", encoding="utf-8") as f:
            json.dump(self.registry, f, indent=2, ensure_ascii=False)

    def list_raw_files(self) -> List[Dict[str, Any]]:
        """Liste tous les fichiers PDF disponibles dans data/raw/."""
        files = []
        if not os.path.exists(self.raw_dir):
            return files

        for fname in os.listdir(self.raw_dir):
            if fname.lower().endswith(".pdf"):
                fpath = os.path.join(self.raw_dir, fname)
                size_mb = round(os.path.getsize(fpath) / (1024 * 1024), 2)
                doc_id = re.sub(r'[^a-zA-Z0-9_-]', '_', os.path.splitext(fname)[0]).lower()
                is_indexed = doc_id in self.registry and self.registry[doc_id].get("status") == "INDEXED"
                files.append({
                    "filename": fname,
                    "filepath": fpath,
                    "doc_id": doc_id,
                    "size_mb": size_mb,
                    "is_indexed": is_indexed,
                    "metadata": self.registry.get(doc_id, {})
                })
        return files

    def extract_document_pages(
        self,
        filepath: str,
        extract_figures: bool = True
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Extrait le texte page par page avec conservation stricte de la base 1,
        nettoyage typographique et extraction des figures techniques.
        """
        doc = pymupdf.open(filepath)
        filename = os.path.basename(filepath)
        doc_id = re.sub(r'[^a-zA-Z0-9_-]', '_', os.path.splitext(filename)[0]).lower()
        title = doc.metadata.get("title") or filename.replace("_", " ").replace(".pdf", "").title()

        pages = []
        figures = []

        for p_idx in range(len(doc)):
            page_num = p_idx + 1  # Base 1
            page = doc[p_idx]
            raw_text = page.get_text()

            # Nettoyage typographique
            cleaned = re.sub(r'\r\n', '\n', raw_text)
            cleaned = re.sub(r'[ \t]+', ' ', cleaned)
            cleaned = re.sub(r'\n{3,}', '\n\n', cleaned).strip()

            if cleaned:
                pages.append({
                    "page_number": page_num,
                    "text": cleaned,
                    "char_count": len(cleaned)
                })

            # Extraction des figures utiles
            if extract_figures:
                img_list = page.get_images(full=True)
                for img_i, img_info in enumerate(img_list):
                    xref = img_info[0]
                    try:
                        base_img = doc.extract_image(xref)
                        w = base_img.get("width", 0)
                        h = base_img.get("height", 0)
                        # Conserver uniquement les figures de taille significative (schémas, cotes)
                        if w >= 200 and h >= 150:
                            img_ext = base_img.get("ext", "png")
                            fig_fname = f"{doc_id}_p{page_num}_fig{img_i+1}.{img_ext}"
                            fig_path = os.path.join(self.figures_dir, fig_fname)
                            with open(fig_path, "wb") as f_img:
                                f_img.write(base_img["image"])

                            figures.append({
                                "figure_id": f"{doc_id}_p{page_num}_fig{img_i+1}",
                                "document_id": doc_id,
                                "page_number": page_num,
                                "width": w,
                                "height": h,
                                "format": img_ext,
                                "filepath": fig_path
                            })
                    except Exception:
                        pass

        doc.close()
        return pages, figures

    def chunk_document_pages(
        self,
        doc_id: str,
        doc_title: str,
        pages: List[Dict[str, Any]],
        equipment_family: str = "pompes_centrifuges",
        equipment_id: Optional[str] = None,
        chunk_size: int = 500,
        chunk_overlap: int = 80
    ) -> List[Dict[str, Any]]:
        """
        Découpage cohérent par paragraphe et blocs logiques,
        préservant les instructions techniques et les tableaux.
        """
        chunks = []
        chunk_counter = 0

        for p in pages:
            page_num = p["page_number"]
            text = p["text"]

            # Séparer par double retour chariot pour préserver les sections
            paragraphs = [para.strip() for para in text.split("\n\n") if para.strip()]
            current_chunk = ""

            for para in paragraphs:
                if len(current_chunk) + len(para) <= chunk_size:
                    current_chunk += ("\n\n" + para if current_chunk else para)
                else:
                    if current_chunk:
                        chunk_counter += 1
                        chunk_data = {
                            "chunk_id": f"{doc_id}_p{page_num}_c{chunk_counter}",
                            "document_id": doc_id,
                            "document_title": doc_title,
                            "page": page_num,
                            "page_number": page_num,
                            "equipment_family": equipment_family,
                            "famille_equipement": equipment_family,
                            "equipment_id": equipment_id or doc_id.upper(),
                            "content": current_chunk.strip(),
                            "contenu": current_chunk.strip(),
                            "char_count": len(current_chunk.strip()),
                            "allowed_groups": ["techniciens_pompes", "techniciens_compresseurs", "responsables"],
                            "groupe_acces": ["techniciens_pompes", "techniciens_compresseurs", "responsables"]
                        }
                        chunks.append(chunk_data)
                        # Gérer l'overlap
                        overlap_text = current_chunk[-chunk_overlap:] if len(current_chunk) > chunk_overlap else ""
                        current_chunk = overlap_text + ("\n\n" + para if overlap_text else para)
                    else:
                        # Paragraphe individuel plus long que chunk_size
                        chunk_counter += 1
                        chunk_data = {
                            "chunk_id": f"{doc_id}_p{page_num}_c{chunk_counter}",
                            "document_id": doc_id,
                            "document_title": doc_title,
                            "page": page_num,
                            "page_number": page_num,
                            "equipment_family": equipment_family,
                            "famille_equipement": equipment_family,
                            "equipment_id": equipment_id or doc_id.upper(),
                            "content": para[:chunk_size],
                            "contenu": para[:chunk_size],
                            "char_count": len(para[:chunk_size]),
                            "allowed_groups": ["techniciens_pompes", "techniciens_compresseurs", "responsables"],
                            "groupe_acces": ["techniciens_pompes", "techniciens_compresseurs", "responsables"]
                        }
                        chunks.append(chunk_data)
                        current_chunk = para[chunk_size - chunk_overlap:]

            if current_chunk.strip():
                chunk_counter += 1
                chunk_data = {
                    "chunk_id": f"{doc_id}_p{page_num}_c{chunk_counter}",
                    "document_id": doc_id,
                    "document_title": doc_title,
                    "page": page_num,
                    "page_number": page_num,
                    "equipment_family": equipment_family,
                    "famille_equipement": equipment_family,
                    "equipment_id": equipment_id or doc_id.upper(),
                    "content": current_chunk.strip(),
                    "contenu": current_chunk.strip(),
                    "char_count": len(current_chunk.strip()),
                    "allowed_groups": ["techniciens_pompes", "techniciens_compresseurs", "responsables"],
                    "groupe_acces": ["techniciens_pompes", "techniciens_compresseurs", "responsables"]
                }
                chunks.append(chunk_data)

        return chunks

    def index_document(
        self,
        filepath: str,
        equipment_family: str = "pompes_centrifuges",
        equipment_id: Optional[str] = None,
        chunk_size: int = 500,
        chunk_overlap: int = 80,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Exécute le pipeline d'ingestion complet d'un manuel PDF :
        Extraction -> Nettoyage -> Chunking -> Embeddings -> Indexation Qdrant -> Registre.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Fichier introuvable : {filepath}")

        filename = os.path.basename(filepath)
        doc_id = re.sub(r'[^a-zA-Z0-9_-]', '_', os.path.splitext(filename)[0]).lower()
        sha256 = compute_sha256(filepath)
        file_size = os.path.getsize(filepath)

        if progress_callback:
            progress_callback(0.1, f"Lecture du PDF {filename}...")

        # 1. Extraction PyMuPDF
        pages, figures = self.extract_document_pages(filepath, extract_figures=True)
        if not pages:
            raise ValueError(f"Aucun texte extractible dans le document : {filename}")

        doc_title = filename.replace("_", " ").replace(".pdf", "").title()
        if "summit" in doc_id:
            doc_title = "Manuel Pompes Centrifuges Summit 2196 / 2796"
            equipment_family = "pompes_centrifuges"
            equipment_id = "SUMMIT-2196"
        elif "twinbusch" in doc_id or "compresseur" in doc_id:
            doc_title = "Manuel Compresseur d'Air Twin Busch TWKL-200"
            equipment_family = "compresseurs_air"
            equipment_id = "TWINBUSCH-200"

        if progress_callback:
            progress_callback(0.3, f"{len(pages)} pages et {len(figures)} figures extraites. Découpage en cours...")

        # 2. Chunking
        chunks = self.chunk_document_pages(
            doc_id=doc_id,
            doc_title=doc_title,
            pages=pages,
            equipment_family=equipment_family,
            equipment_id=equipment_id,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        if progress_callback:
            progress_callback(0.5, f"{len(chunks)} fragments générés. Vectorisation FastEmbed (dim {EMBEDDING_DIM})...")

        # 3. Vectorisation & Stockage Qdrant
        indexed_count = self.vector_store.index_chunks(chunks, batch_size=32)

        if progress_callback:
            progress_callback(0.9, "Enregistrement dans le registre documentaire...")

        # 4. Mise à jour du registre
        doc_meta = {
            "doc_id": doc_id,
            "filename": filename,
            "title": doc_title,
            "filepath": filepath,
            "sha256": sha256,
            "file_size_bytes": file_size,
            "page_count": len(pages),
            "chunk_count": len(chunks),
            "figures_count": len(figures),
            "equipment_family": equipment_family,
            "equipment_id": equipment_id or doc_id.upper(),
            "status": "INDEXED",
            "indexed_at": datetime.now().isoformat()
        }

        self.registry[doc_id] = doc_meta
        self._save_registry()

        if progress_callback:
            progress_callback(1.0, f"Indexation réussie ! {len(chunks)} chunks persistés dans Qdrant.")

        return doc_meta

    def search(
        self,
        query: str,
        doc_id: Optional[str] = None,
        equipment_family: Optional[str] = None,
        user_role: str = "responsables",
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Recherche sémantique vectorielle avec filtrage par document ou équipement."""
        query_vector = self.embedder.embed_query(query)
        hits = self.vector_store.search(
            query_vector=query_vector,
            user_role=user_role,
            equipment_id=None,
            top_k=top_k * 2  # suréchantillonner pour filtrage ultérieur
        )

        filtered = []
        for h in hits:
            # Filtrer par document spécifique si demandé
            if doc_id and h.get("document_id") != doc_id:
                continue
            if equipment_family and h.get("famille_equipement") != equipment_family:
                continue
            filtered.append(h)
            if len(filtered) >= top_k:
                break

        return filtered
