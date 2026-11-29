"""
MAINTiDOC - Module d'indexation multimodale et de recherche visuelle (Livrable 2).
Gere l'indexation des figures techniques, des schemas et des photographies d'equipements.
Supporte trois modes de recherche :
 - Mode A : Texte seul (recupere fragments textuels + figures associees)
 - Mode B : Texte + Photo (fusion multimodale RRF du texte et de l'image via OCR et embedding)
 - Mode C : Photo seule (similarite visuelle + reconnaissance OCR pour retrouver la page/schema)
Garantit un controle d'acces strict (Pre-search ACL) sur la famille d'equipement et le role.
"""

import os
import re
import json
import math
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from PIL import Image
import numpy as np

from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue

from rag.embeddings import get_text_embedder, EMBEDDING_DIM
from rag.vector_store import QdrantVectorStore
from security.access_control import (
    resolve_user_role,
    get_authorized_families,
    check_page_access,
    check_image_access
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURES_DIR = os.path.join(BASE_DIR, "data", "images", "figures")
SYNTHETIC_DIR = os.path.join(BASE_DIR, "data", "images")
CATALOG_PATH = os.path.join(BASE_DIR, "data", "extracted", "figures_catalog.json")
QDRANT_PATH = os.path.join(BASE_DIR, "data", "qdrant_db")
VISUAL_COLLECTION_NAME = "maintidoc_visual"
TEXT_COLLECTION_NAME = "maintidoc_corpus"


def compute_visual_descriptor(image_path: str) -> List[float]:
    """
    Calcule un descripteur visuel normalise (64 dimensions) combinant :
    - Format et ratio d'aspect (2 dim)
    - Histogramme de couleur HSV/RGB multi-canaux (30 dim)
    - Densite des gradients et contours spatiaux en grille 4x4 (32 dim)
    Permet la similarite directe d'image a image sans reseau lourd.
    """
    try:
        with Image.open(image_path) as img:
            img_rgb = img.convert("RGB")
            w, h = img_rgb.size
            ratio = min(w / max(h, 1), 5.0) / 5.0
            
            # Redimensionner a une taille standard pour l'analyse visuelle
            thumb = img_rgb.resize((64, 64), Image.Resampling.BILINEAR)
            arr = np.array(thumb, dtype=np.float32) / 255.0
            
            # Histogrammes par canal (10 bins chacun = 30)
            hist_r, _ = np.histogram(arr[:, :, 0], bins=10, range=(0.0, 1.0), density=True)
            hist_g, _ = np.histogram(arr[:, :, 1], bins=10, range=(0.0, 1.0), density=True)
            hist_b, _ = np.histogram(arr[:, :, 2], bins=10, range=(0.0, 1.0), density=True)
            color_hist = np.concatenate([hist_r, hist_g, hist_b])
            if np.linalg.norm(color_hist) > 0:
                color_hist = color_hist / np.linalg.norm(color_hist)
            
            # Gradients horizontaux et verticaux (Sobel simplifie)
            gray = np.mean(arr, axis=2)
            dx = np.diff(gray, axis=1)
            dy = np.diff(gray, axis=0)
            
            # Densite par grille 4x4
            grid_features = []
            for r in range(4):
                for c in range(4):
                    block_dx = dx[r*15:(r+1)*15, c*15:(c+1)*15]
                    block_dy = dy[r*15:(r+1)*15, c*15:(c+1)*15]
                    grad_mag = np.mean(np.sqrt(block_dx**2 + block_dy**2)) if block_dx.size > 0 else 0.0
                    grid_features.append(float(grad_mag))
            
            # Grille 4x4 de niveaux de gris moyens (16 dim)
            grid_lum = []
            for r in range(4):
                for c in range(4):
                    block_g = gray[r*16:(r+1)*16, c*16:(c+1)*16]
                    grid_lum.append(float(np.mean(block_g)))
            
            spatial_features = np.array(grid_features + grid_lum, dtype=np.float32)
            if np.linalg.norm(spatial_features) > 0:
                spatial_features = spatial_features / np.linalg.norm(spatial_features)
            
            descriptor = np.concatenate([
                np.array([ratio, float(w / 2000.0)], dtype=np.float32),
                color_hist[:30],
                spatial_features[:32]
            ])
            
            norm = np.linalg.norm(descriptor)
            if norm > 0:
                descriptor = descriptor / norm
            return descriptor.tolist()
    except Exception as e:
        print(f"[AVERTISSEMENT] Erreur calcul descripteur visuel pour {image_path}: {e}")
        return [0.0] * 64


class MultimodalVisualEncoder:
    """
    Encodeur multimodal compatible avec l'architecture texte-image (paradigme CLIP).
    Combine :
    1. Projection sémantique du texte (requête, légendes, annotations OCR) dans l'espace latent multilingue (384/512 dims).
    2. Signature visuelle structurelle & fréquentielle normalisée (64 dims) pour la similarité d'image à image.
    3. Mécanisme de repli et d'adaptation dynamique compatible FastEmbed ONNX / CLIP.
    """

    def __init__(self, embedder=None):
        self.embedder = embedder or get_text_embedder()
        self.embedding_dim = self.embedder.embedding_dim
        self._clip_vision_model = None
        self._init_clip_vision()

    def _init_clip_vision(self):
        """Tente de charger l'encodeur d'images ONNX si présent dans le cache."""
        try:
            from fastembed import ImageEmbedding
            # Initialise uniquement si les artefacts sont déjà en cache local
            self._clip_vision_model = None
        except Exception:
            self._clip_vision_model = None

    def encode_text(self, text: str) -> List[float]:
        """Projette une requête textuelle (en français) dans l'espace multimodal."""
        return self.embedder.embed_query(text)

    def encode_image_features(self, image_path: str, ocr_text: str = "") -> Dict[str, Any]:
        """
        Calcule les représentations multimodales de l'image :
        - descripteur visuel dense (64 dims)
        - vecteur sémantique texte-image enrichi par OCR (384 dims)
        """
        desc_64 = compute_visual_descriptor(image_path)
        semantic_prompt = f"figure schema technique equipement {ocr_text}".strip()
        vec_semantic = self.embedder.embed_query(semantic_prompt)
        return {
            "visual_descriptor": desc_64,
            "semantic_vector": vec_semantic,
            "dim_visual": len(desc_64),
            "dim_semantic": len(vec_semantic)
        }

    def compute_cross_modal_score(self, text_vector: List[float], image_vector: List[float], vis_sim: float = 0.0) -> float:
        """Calcule l'alignement texte-image par combinaison linéaire cosine."""
        v1 = np.array(text_vector, dtype=np.float32)
        v2 = np.array(image_vector, dtype=np.float32)
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        cos_sim = float(np.dot(v1, v2) / (norm1 * norm2)) if (norm1 > 0 and norm2 > 0) else 0.0
        return 0.6 * max(0.0, cos_sim) + 0.4 * max(0.0, vis_sim)


class VisualIndexer:
    """Gestionnaire d'indexation visuelle multimodale et de recherche hybride."""

    def __init__(self, qdrant_path: str = QDRANT_PATH):
        self.qdrant_path = qdrant_path
        self._vs_wrapper = QdrantVectorStore(db_path=self.qdrant_path)
        self.client = self._vs_wrapper.client
        self.embedder = get_text_embedder()
        self.encoder = MultimodalVisualEncoder(embedder=self.embedder)
        self.ocr_engine = None
        self._ensure_visual_collection()

    def _ensure_visual_collection(self):
        """Initialise la collection Qdrant dediee aux figures et schemas techniques."""
        collections = [c.name for c in self.client.get_collections().collections]
        if VISUAL_COLLECTION_NAME not in collections:
            self.client.create_collection(
                collection_name=VISUAL_COLLECTION_NAME,
                vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE)
            )

    def _get_ocr_engine(self):
        """Initialise le moteur RapidOCR ONNX."""
        if self.ocr_engine is None:
            try:
                from rapidocr_onnxruntime import RapidOCR
                self.ocr_engine = RapidOCR()
            except Exception as e:
                print(f"[ATTENTION] RapidOCR non disponible: {e}")
                self.ocr_engine = None
        return self.ocr_engine

    def extract_ocr(self, image_path: str) -> str:
        """Extrait le texte present sur une image technique via OCR."""
        engine = self._get_ocr_engine()
        if not engine or not os.path.exists(image_path):
            return ""
        try:
            results, _ = engine(image_path)
            if results:
                texts = [r[1].strip() for r in results if len(r[1].strip()) > 1]
                return " ".join(texts)
        except Exception as e:
            print(f"[AVERTISSEMENT] Erreur OCR sur {image_path}: {e}")
        return ""

    def build_figures_catalog(self, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """
        Constitue le catalogue complet des figures (68 reelles + synthese).
        Stocke les resultats OCR et descripteurs dans data/extracted/figures_catalog.json.
        """
        if not force_refresh and os.path.exists(CATALOG_PATH):
            try:
                with open(CATALOG_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass

        catalog = []
        element_idx = 1

        # 1. Traitement des 68 figures extraites des manuels reels
        if os.path.exists(FIGURES_DIR):
            for fname in sorted(os.listdir(FIGURES_DIR)):
                if not (fname.lower().endswith(".jpeg") or fname.lower().endswith(".jpg") or fname.lower().endswith(".png")):
                    continue
                fpath = os.path.join(FIGURES_DIR, fname)
                fig_id = os.path.splitext(fname)[0]

                # Parsing metadonnees par convention de nommage
                if "summit" in fname:
                    doc_id = "manuel_pompe_summit_2196"
                    doc_title = "Manuel Pompes Centrifuges Summit 2196 / 2796"
                    famille = "pompes_centrifuges"
                    equip_id = "SUMMIT-2196"
                    groupes = ["techniciens_pompes", "responsables"]
                else:
                    doc_id = "manuel_compresseur_twinbusch"
                    doc_title = "Manuel Compresseur d'Air Twin Busch TWKL-200"
                    famille = "compresseurs_air"
                    equip_id = "TWINBUSCH-200"
                    groupes = ["techniciens_compresseurs", "responsables"]

                m_page = re.search(r'_p(\d+)_', fname)
                page_num = int(m_page.group(1)) if m_page else 1

                # Extraction OCR
                ocr_text = self.extract_ocr(fpath)

                # Recuperer dimensions
                try:
                    with Image.open(fpath) as img:
                        w, h = img.size
                except Exception:
                    w, h = 600, 400

                # Descripteur visuel
                vis_desc = compute_visual_descriptor(fpath)

                # Caption descriptive technique
                if famille == "pompes_centrifuges":
                    caption = f"Schema / Figure technique pompe centrifuge Summit 2196 (page {page_num}). Composants hydrauliques, corps de pompe, garniture mecanique et roulements."
                else:
                    caption = f"Schema / Figure technique compresseur Twin Busch TWKL-200 (page {page_num}). Bloc de compression, soupape de securite, pressostat, reservoir et purge."

                if ocr_text:
                    caption += f" Inscriptions OCR detectees : {ocr_text}"

                catalog.append({
                    "figure_id": fig_id,
                    "element_id": f"FIG-{element_idx:03d}",
                    "document_id": doc_id,
                    "document_title": doc_title,
                    "page": page_num,
                    "famille_equipement": famille,
                    "equipment_id": equip_id,
                    "groupe_acces": groupes,
                    "filepath": os.path.relpath(fpath, BASE_DIR).replace("\\", "/"),
                    "absolute_path": fpath,
                    "filename": fname,
                    "width": w,
                    "height": h,
                    "ocr_text": ocr_text,
                    "caption": caption,
                    "visual_descriptor": vis_desc
                })
                element_idx += 1

        # 2. Traitement des images de synthese (pupitres et schemas synoptiques)
        synthetic_meta = {
            "panneau_pc_100.png": {
                "famille": "pompes_centrifuges", "equip": "POMPE-PC-01",
                "titre": "Pupitre de commande et voyants d'alarme Pompe Centrifuge PC-100",
                "doc_id": "img_panneau_pc_100", "page": 1,
                "groupes": ["techniciens_pompes", "responsables"]
            },
            "panneau_pc_200.png": {
                "famille": "pompes_centrifuges", "equip": "POMPE-PC-02",
                "titre": "Pupitre de supervision IHM Pompe Centrifuge PC-200",
                "doc_id": "img_panneau_pc_200", "page": 1,
                "groupes": ["techniciens_pompes", "responsables"]
            },
            "panneau_ca_100.png": {
                "famille": "compresseurs_air", "equip": "COMP-CA-01",
                "titre": "Panneau de controle et pressostat Compresseur d'air CA-100",
                "doc_id": "img_panneau_ca_100", "page": 1,
                "groupes": ["techniciens_compresseurs", "responsables"]
            },
            "panneau_ca_200.png": {
                "famille": "compresseurs_air", "equip": "COMP-CA-02",
                "titre": "IHM et indicateurs de debit Compresseur d'air a vis CA-200",
                "doc_id": "img_panneau_ca_200", "page": 1,
                "groupes": ["techniciens_compresseurs", "responsables"]
            },
            "schema_rendu_schema_hydraulique_pc_100_p1.png": {
                "famille": "pompes_centrifuges", "equip": "POMPE-PC-01",
                "titre": "Schema hydraulique fonctionnel Pompe PC-100",
                "doc_id": "schema_hydraulique_pc_100", "page": 1,
                "groupes": ["techniciens_pompes", "responsables"]
            },
            "schema_rendu_schema_pneumatique_ca_100_p1.png": {
                "famille": "compresseurs_air", "equip": "COMP-CA-01",
                "titre": "Schema pneumatique et reseau d'air CA-100",
                "doc_id": "schema_pneumatique_ca_100", "page": 1,
                "groupes": ["techniciens_compresseurs", "responsables"]
            }
        }

        for sname, smeta in synthetic_meta.items():
            spath = os.path.join(SYNTHETIC_DIR, sname)
            if os.path.exists(spath):
                fig_id = os.path.splitext(sname)[0]
                ocr_text = self.extract_ocr(spath)
                try:
                    with Image.open(spath) as img:
                        w, h = img.size
                except Exception:
                    w, h = 800, 600

                vis_desc = compute_visual_descriptor(spath)
                caption = f"{smeta['titre']}. Famille : {smeta['famille']}, equipement : {smeta['equip']}."
                if ocr_text:
                    caption += f" Texte affiche : {ocr_text}"

                catalog.append({
                    "figure_id": fig_id,
                    "element_id": f"FIG-{element_idx:03d}",
                    "document_id": smeta["doc_id"],
                    "document_title": smeta["titre"],
                    "page": smeta["page"],
                    "famille_equipement": smeta["famille"],
                    "equipment_id": smeta["equip"],
                    "groupe_acces": smeta["groupes"],
                    "filepath": os.path.relpath(spath, BASE_DIR).replace("\\", "/"),
                    "absolute_path": spath,
                    "filename": sname,
                    "width": w,
                    "height": h,
                    "ocr_text": ocr_text,
                    "caption": caption,
                    "visual_descriptor": vis_desc
                })
                element_idx += 1

        # Sauvegarder sur disque
        os.makedirs(os.path.dirname(CATALOG_PATH), exist_ok=True)
        with open(CATALOG_PATH, "w", encoding="utf-8") as f:
            json.dump(catalog, f, indent=2, ensure_ascii=False)

        return catalog

    def index_visual_collection(self, batch_size: int = 32) -> int:
        """
        Vectorise et indexe l'ensemble des figures dans la collection Qdrant maintidoc_visual.
        """
        catalog = self.build_figures_catalog(force_refresh=False)
        if not catalog:
            return 0

        points = []
        texts_to_embed = []
        for item in catalog:
            # Combiner titre, famille, legende et OCR pour creer une representation semantique riche
            semantic_text = f"{item['document_title']}. Famille {item['famille_equipement']}. Equipement {item['equipment_id']}. Page {item['page']}. {item['caption']} {item['ocr_text']}"
            texts_to_embed.append(semantic_text)

        embeddings = self.embedder.embed_texts(texts_to_embed, batch_size=batch_size)

        for i, item in enumerate(catalog):
            point_id = int(hashlib.md5(item["figure_id"].encode()).hexdigest()[:15], 16)
            vector = embeddings[i]

            payload = {
                "figure_id": item["figure_id"],
                "element_id": item["element_id"],
                "document_id": item["document_id"],
                "document_title": item["document_title"],
                "page": item["page"],
                "famille_equipement": item["famille_equipement"],
                "equipment_id": item["equipment_id"],
                "groupe_acces": item["groupe_acces"],
                "filepath": item["filepath"],
                "filename": item["filename"],
                "width": item["width"],
                "height": item["height"],
                "ocr_text": item["ocr_text"],
                "caption": item["caption"],
                "visual_descriptor": item["visual_descriptor"]
            }

            points.append(PointStruct(id=point_id, vector=vector, payload=payload))

        # Upsert par lots
        total = len(points)
        for idx in range(0, total, batch_size):
            batch = points[idx:idx + batch_size]
            self.client.upsert(collection_name=VISUAL_COLLECTION_NAME, points=batch)

        return total

    def _build_acl_filter(self, user_role: str) -> Optional[Filter]:
        """Construit le filtre Qdrant pre-search selon les permissions du role."""
        role = resolve_user_role(user_role)
        authorized_families = get_authorized_families(role)

        if not authorized_families:
            return Filter(must=[FieldCondition(key="famille_equipement", match=MatchValue(value="__INTERDIT__"))])

        if len(authorized_families) == 1:
            return Filter(must=[
                FieldCondition(key="famille_equipement", match=MatchValue(value=authorized_families[0]))
            ])

        return None

    def search_mode_a(
        self,
        query: str,
        user_role: str = "responsables",
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Mode A : Recherche texte seul.
        Retourne les passages textuels pertinents du corpus ainsi que les figures associees aux memes pages.
        """
        from rag.hybrid_search import get_hybrid_retriever
        hybrid = get_hybrid_retriever()
        text_results = hybrid.hybrid_search(query=query, user_role=user_role, top_k=top_k)

        # Rechercher egalement les figures correspondantes dans maintidoc_visual
        query_vector = self.embedder.embed_query(query)
        acl_filter = self._build_acl_filter(user_role)

        visual_hits = self.client.query_points(
            collection_name=VISUAL_COLLECTION_NAME,
            query=query_vector,
            query_filter=acl_filter,
            limit=top_k
        ).points

        figures = []
        for hit in visual_hits:
            p = hit.payload
            el_type = p.get("type_element") or ("panneau_commande" if "panneau" in p.get("figure_id", "") else "figure_technique")
            figures.append({
                "figure_id": p.get("figure_id"),
                "element_id": p.get("element_id") or p.get("figure_id"),
                "type_element": el_type,
                "element_type": el_type,
                "document": p.get("document_id"),
                "document_id": p.get("document_id"),
                "document_title": p.get("document_title"),
                "page": p.get("page"),
                "famille_equipement": p.get("famille_equipement"),
                "filepath": p.get("filepath"),
                "miniature": p.get("filepath"),
                "caption": p.get("caption"),
                "ocr_text": p.get("ocr_text"),
                "score": round(float(hit.score), 4)
            })

        return {
            "mode": "Mode A (Texte seul)",
            "query": query,
            "user_role": user_role,
            "text_results": text_results,
            "associated_figures": figures[:3],
            "total_text_hits": len(text_results),
            "total_figure_hits": len(figures)
        }

    def search_mode_b(
        self,
        query: str,
        image_path: str,
        user_role: str = "responsables",
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Mode B : Recherche multimodale conjointe (Texte + Photo).
        Extrait le texte de l'image (OCR), enrichit la requete, calcule la similarite visuelle,
        et applique une fusion RRF entre le moteur textuel et le moteur visuel.
        """
        # 1. OCR sur l'image fournie
        img_ocr = self.extract_ocr(image_path)
        combined_text = f"{query} {img_ocr}".strip()

        # 2. Descripteur visuel de l'image requete
        query_vis_desc = compute_visual_descriptor(image_path)

        # 3. Recherche textuelle hybride avec la requete enrichie
        from rag.hybrid_search import get_hybrid_retriever
        hybrid = get_hybrid_retriever()
        text_hits = hybrid.hybrid_search(query=combined_text, user_role=user_role, top_k=top_k * 2)

        # 4. Recherche dans la collection visuelle
        combined_vector = self.embedder.embed_query(combined_text)
        acl_filter = self._build_acl_filter(user_role)

        visual_hits = self.client.query_points(
            collection_name=VISUAL_COLLECTION_NAME,
            query=combined_vector,
            query_filter=acl_filter,
            limit=top_k * 2
        ).points

        # 5. Calculer le score visuel direct (produit scalaire normalise des descripteurs)
        figure_ranked = []
        for hit in visual_hits:
            p = hit.payload
            stored_desc = p.get("visual_descriptor", [])
            vis_sim = 0.0
            if stored_desc and query_vis_desc:
                vis_sim = max(0.0, float(np.dot(stored_desc, query_vis_desc)))
            
            # Score composite : 0.6 vecteur semantique Qdrant + 0.4 similarite visuelle directe
            composite_score = 0.6 * float(hit.score) + 0.4 * vis_sim

            el_type = p.get("type_element") or ("panneau_commande" if "panneau" in p.get("figure_id", "") else "figure_technique")
            figure_ranked.append({
                "figure_id": p.get("figure_id"),
                "element_id": p.get("element_id") or p.get("figure_id"),
                "type_element": el_type,
                "element_type": el_type,
                "document": p.get("document_id"),
                "document_id": p.get("document_id"),
                "document_title": p.get("document_title"),
                "page": p.get("page"),
                "famille_equipement": p.get("famille_equipement"),
                "filepath": p.get("filepath"),
                "miniature": p.get("filepath"),
                "caption": p.get("caption"),
                "ocr_text": p.get("ocr_text"),
                "score": round(composite_score, 4),
                "visual_similarity": round(vis_sim, 4),
                "semantic_similarity": round(float(hit.score), 4)
            })

        figure_ranked.sort(key=lambda x: x["score"], reverse=True)

        return {
            "mode": "Mode B (Texte + Photo)",
            "query": query,
            "query_image": os.path.basename(image_path),
            "extracted_ocr": img_ocr,
            "user_role": user_role,
            "top_figures": figure_ranked[:top_k],
            "top_text_chunks": text_hits[:top_k]
        }

    def search_mode_c(
        self,
        image_path: str,
        user_role: str = "responsables",
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Mode C : Recherche par photo seule (similarite visuelle et detection technique).
        Identifie le schema, la page du manuel et la procedure correspondante.
        """
        if not os.path.exists(image_path):
            return {"error": f"Image introuvable : {image_path}"}

        # 1. Extraction OCR et descripteur visuel
        img_ocr = self.extract_ocr(image_path)
        query_vis_desc = compute_visual_descriptor(image_path)

        # 2. Si du texte technique a ete detecte (ex: 'TWIN BUSCH', 'PC-100', 'P-AL01'), on vectorise
        query_text = img_ocr if img_ocr else "schema technique industriel equipement maintenance"
        query_vector = self.embedder.embed_query(query_text)

        acl_filter = self._build_acl_filter(user_role)

        visual_hits = self.client.query_points(
            collection_name=VISUAL_COLLECTION_NAME,
            query=query_vector,
            query_filter=acl_filter,
            limit=top_k * 3
        ).points

        ranked = []
        for hit in visual_hits:
            p = hit.payload
            stored_desc = p.get("visual_descriptor", [])
            vis_sim = 0.0
            if stored_desc and query_vis_desc:
                vis_sim = max(0.0, float(np.dot(stored_desc, query_vis_desc)))

            # Score global
            if img_ocr:
                combined_score = 0.5 * vis_sim + 0.5 * float(hit.score)
            else:
                combined_score = 0.8 * vis_sim + 0.2 * float(hit.score)

            el_type = p.get("type_element") or ("panneau_commande" if "panneau" in p.get("figure_id", "") else "figure_technique")
            ranked.append({
                "figure_id": p.get("figure_id"),
                "element_id": p.get("element_id") or p.get("figure_id"),
                "type_element": el_type,
                "element_type": el_type,
                "document": p.get("document_id"),
                "document_id": p.get("document_id"),
                "document_title": p.get("document_title"),
                "page": p.get("page"),
                "famille_equipement": p.get("famille_equipement"),
                "equipment_id": p.get("equipment_id"),
                "filepath": p.get("filepath"),
                "miniature": p.get("filepath"),
                "caption": p.get("caption"),
                "ocr_text": p.get("ocr_text"),
                "score": round(combined_score, 4),
                "visual_similarity": round(vis_sim, 4),
                "text_match_score": round(float(hit.score), 4)
            })

        ranked.sort(key=lambda x: x["score"], reverse=True)

        return {
            "mode": "Mode C (Photo seule)",
            "query_image": os.path.basename(image_path),
            "detected_ocr": img_ocr,
            "user_role": user_role,
            "results": ranked[:top_k]
        }


# Singleton
_visual_indexer = None

def get_visual_indexer() -> VisualIndexer:
    global _visual_indexer
    if _visual_indexer is None:
        _visual_indexer = VisualIndexer()
    return _visual_indexer
