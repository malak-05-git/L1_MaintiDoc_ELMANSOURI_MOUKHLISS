"""
MAINTiDOC - Assistant Multimodal et Gestionnaire des Figures Techniques.
Associe dynamiquement les questions techniques, les passages textuels extraits des manuels réels
et les 68 figures / schémas haute résolution extraits (data/images/figures/).
Permet de localiser des composants, d'expliquer les schémas et de signaler les incertitudes visuelles.
"""

import os
import re
import glob
from typing import List, Dict, Any, Optional

from rag.hybrid_search import get_hybrid_retriever
from rag.technical_generator import TechnicalGenerator

FIGURES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "images", "figures"
)


class MultimodalAssistant:
    """Assistant technique associant recherche documentaire et inspection de figures."""

    def __init__(self, figures_dir: str = FIGURES_DIR):
        self.figures_dir = figures_dir
        self.hybrid_retriever = get_hybrid_retriever()
        self.technical_generator = TechnicalGenerator()
        self.figures_catalog: List[Dict[str, Any]] = []
        self._build_figures_catalog()

    def _build_figures_catalog(self):
        """Scanne data/images/figures/ et construit le catalogue des 68 figures indexées."""
        if not os.path.exists(self.figures_dir):
            return

        catalog = []
        for file_path in glob.glob(os.path.join(self.figures_dir, "*.*")):
            ext = os.path.splitext(file_path)[1].lower()
            if ext not in [".png", ".jpg", ".jpeg"]:
                continue

            filename = os.path.basename(file_path)
            # Pattern : {doc_id}_p{page}_fig{index}.{ext}
            # Ex: manuel_compresseur_twinbusch_p10_fig1.jpeg
            match = re.match(r"^(.*)_p(\d+)_fig(\d+)\.(png|jpe?g)$", filename, re.IGNORECASE)
            if match:
                doc_prefix = match.group(1)
                page_num = int(match.group(2))
                fig_idx = int(match.group(3))
            else:
                doc_prefix = "unknown"
                page_num = 1
                fig_idx = 1

            doc_title = "Manuel Industriel"
            equipment_family = "inconnu"
            if "summit" in doc_prefix:
                doc_title = "Manuel Pompes Centrifuges Summit 2196"
                equipment_family = "pompes_centrifuges"
            elif "twinbusch" in doc_prefix or "compresseur" in doc_prefix:
                doc_title = "Manuel Compresseur d'Air Twin Busch TWKL-200"
                equipment_family = "compresseurs_air"

            catalog.append({
                "figure_id": f"{doc_prefix}_p{page_num}_fig{fig_idx}",
                "filename": filename,
                "file_path": file_path,
                "doc_id": doc_prefix,
                "doc_title": doc_title,
                "equipment_family": equipment_family,
                "page": page_num,
                "fig_index": fig_idx
            })

        self.figures_catalog = catalog

    def get_figures_for_page(self, doc_id: str, page: int, window: int = 1) -> List[Dict[str, Any]]:
        """Retourne les figures associées à une page donnée (avec tolérance fenêtre +- window)."""
        matching = []
        for fig in self.figures_catalog:
            if doc_id.lower() in fig["doc_id"].lower() or fig["doc_id"].lower() in doc_id.lower():
                if abs(fig["page"] - page) <= window:
                    matching.append(fig)
        return matching

    def search_figures_by_keywords(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        """
        Recherche les figures les plus pertinentes pour une question en utilisant
        la recherche documentaire sur la page correspondante.
        """
        hits = self.hybrid_retriever.hybrid_search(query=query, top_k=6)
        matched_figures = []
        seen_files = set()

        for h in hits:
            doc_id = h.get("document_id", "")
            page = h.get("page", 1)
            figs = self.get_figures_for_page(doc_id=doc_id, page=page, window=1)
            for f in figs:
                if f["file_path"] not in seen_files:
                    seen_files.add(f["file_path"])
                    f_copy = dict(f)
                    f_copy["relevance_snippet"] = (h.get("contenu") or "")[:200]
                    f_copy["score"] = h.get("score_hybride", 0.0)
                    matched_figures.append(f_copy)
                if len(matched_figures) >= top_k:
                    break
            if len(matched_figures) >= top_k:
                break

        return matched_figures

    def answer_with_figures(
        self,
        question: str,
        doc_id: Optional[str] = None,
        user_role: str = "responsables"
    ) -> Dict[str, Any]:
        """
        Point d'entrée multimodal complet :
        1. Génère la réponse textuelle sourcée avec citations.
        2. Associe automatiquement les schémas techniques de la page d'origine.
        3. Ajoute des explications de localisation des composants.
        """
        # 1. Obtenir la réponse technique
        ans = self.technical_generator.generate_answer(
            question=question,
            doc_id=doc_id,
            use_hybrid=True,
            user_role=user_role
        )

        associated_figures = []
        visual_explanation = ""

        # Si le système a répondu, chercher les figures de la page citée principale
        if ans["status"] == "answered" and ans.get("citations"):
            top_citation = ans["citations"][0]
            top_doc = top_citation.get("document_id") or doc_id or ""
            top_page = top_citation.get("page", 1)

            figures = self.get_figures_for_page(top_doc, top_page, window=1)
            if figures:
                associated_figures = figures[:3]  # Max 3 figures les plus proches
                fig_names = ", ".join([f["filename"] for f in associated_figures])
                visual_explanation = (
                    f"📷 **Schéma technique associé ({len(associated_figures)} figure(s) disponible(s)) :**\n"
                    f"- Document : *{associated_figures[0]['doc_title']}*\n"
                    f"- Emplacement source : Page {top_page}\n"
                    f"- Fichiers schémas : `{fig_names}`\n"
                    f"- Note d'inspection : Ce schéma détaille les pièces et l'agencement mécanique correspondant "
                    f"aux consignes textuelles de la page {top_page}."
                )
            else:
                visual_explanation = (
                    f"ℹ️ Aucun schéma vectoriel ou figure n'est présent sur la page {top_page} du manuel. "
                    f"La réponse repose exclusivement sur les instructions textuelles officielles."
                )

        ans["associated_figures"] = associated_figures
        ans["visual_explanation"] = visual_explanation
        return ans


_GLOBAL_MULTIMODAL_ASSISTANT: Optional[MultimodalAssistant] = None

def get_multimodal_assistant() -> MultimodalAssistant:
    global _GLOBAL_MULTIMODAL_ASSISTANT
    if _GLOBAL_MULTIMODAL_ASSISTANT is None:
        _GLOBAL_MULTIMODAL_ASSISTANT = MultimodalAssistant()
    return _GLOBAL_MULTIMODAL_ASSISTANT
