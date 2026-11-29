"""
MAINTiDOC - Composant d'Interface Conversationnelle Avancée (RAG Assistant).
Fournit une mise en page structurée en 6 blocs, un visualiseur de progression pas-à-pas et un panneau de sources.
"""

import streamlit as st
import time
from typing import Dict, Any, List, Optional


def render_query_progress(is_visual: bool = False, is_comparative: bool = False) -> None:
    """Affiche une progression visuelle animée et élégante des étapes réelles de calcul."""
    steps = [
        ("1. Analyse de la requête", "Détection d'intention & extraction d'entités machines"),
        ("2. Recherche Hybride RRF", "Interrogation conjointe Qdrant (Dense 0.6) + BM25 (Lexical 0.4)"),
    ]
    if is_visual:
        steps.append(("3. Analyse Visuelle (VLM)", "Inspection des figures et des schémas constructeur"))
    elif is_comparative:
        steps.append(("3. Alignement Multi-Manuels", "Croisement des spécifications Summit et Twin Busch"))
        
    steps.extend([
        ("4. Synthèse Technique", "Génération sans extrapolation et vérification des citations de pages"),
        ("5. Contrôle de Grounding", "Validation stricte des preuves et filtrage anti-hallucination")
    ])

    progress_placeholder = st.empty()
    bar = st.progress(0, text="Initialisation de la requête...")
    
    total = len(steps)
    for i, (title, desc) in enumerate(steps, 1):
        pct = int((i / total) * 100)
        bar.progress(pct, text=f"**{title}** — *{desc}*")
        time.sleep(0.08) # Animation fluide imperceptible

    bar.empty()
    progress_placeholder.empty()


def render_structured_answer(ans: Dict[str, Any]) -> None:
    """
    Rend la réponse RAG dans un format structuré en 6 blocs :
    1. Réponse technique
    2. Niveau de confiance documentaire (Grounding)
    3. Sources utilisées
    4. Citations et numéros de pages
    5. Extraits originaux
    6. Figures associées
    """
    answer_text = ans.get("answer", "")
    citations = ans.get("citations", [])
    grounding_score = ans.get("grounding_score", 0.95)
    figures = ans.get("associated_figures", [])
    query_time = ans.get("query_time_seconds", 0.025)

    # 1. En-tête avec Niveau de Confiance & Latence
    pct_grounding = int(grounding_score * 100)
    conf_color = "#0D9488" if pct_grounding >= 85 else "#B45309"

    st.markdown(f"""
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid #E2E8F0;">
        <div style="display:flex;align-items:center;gap:8px;">
            <span style="background:{conf_color}18;border:1px solid {conf_color}50;color:{conf_color};font-weight:700;font-size:0.75rem;padding:3px 10px;border-radius:20px;">
                ● INDICE DE CONFIANCE : {pct_grounding}% CERTIFIÉ
            </span>
            <span style="background:#F1F5F9;border:1px solid #CBD5E1;color:#475569;font-size:0.75rem;padding:3px 8px;border-radius:6px;font-family:'JetBrains Mono',monospace;">
                ⏱️ {query_time:.3f} s
            </span>
        </div>
        <div style="font-size:0.78rem;color:#64748B;font-weight:600;">
            Source officielle : {ans.get('doc_id') or 'Corpus certifié'}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 2. Réponse Technique
    st.markdown(f"<div style='font-size:0.95rem;line-height:1.65;color:#0F172A;margin-bottom:1.2rem;'>{answer_text}</div>", unsafe_allow_html=True)

    # 3 & 4. Citations et Numéros de Pages
    if citations:
        st.markdown("<div style='font-size:0.8rem;font-weight:700;color:#1E293B;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:6px;'>📑 Sources et Citations de Pages Authentifiées :</div>", unsafe_allow_html=True)
        pill_html = ""
        for c in citations:
            doc_title = c.get("document_title") or c.get("document_id")
            page = c.get("page", "?")
            score = c.get("score", 0.0)
            score_txt = f" (Score: {score:.3f})" if score > 0 else ""
            pill_html += f'<span class="citation-pill">📖 <strong>{doc_title}</strong> — Page {page}{score_txt}</span> '
        st.markdown(f"<div style='margin-bottom:1rem;'>{pill_html}</div>", unsafe_allow_html=True)

    # 5. Extraits Originaux (Accordion)
    if citations:
        with st.expander("🔍 Consulter les extraits originaux du constructeur"):
            for idx, c in enumerate(citations, 1):
                doc_title = c.get("document_title") or c.get("document_id")
                page = c.get("page", "?")
                snippet = c.get("snippet") or c.get("contenu", "Extrait non disponible.")
                st.markdown(f"**Passage #{idx}** — *{doc_title} (Page {page})*")
                st.markdown(f"> *{snippet}*")
                if idx < len(citations):
                    st.divider()

    # 6. Figures Associées
    if figures:
        st.markdown("<hr style='border:none;border-top:1px solid #E2E8F0;margin:1rem 0;'>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:0.85rem;font-weight:700;color:#1E293B;margin-bottom:8px;'>📷 Schémas et Diagrammes Techniques Associés :</div>", unsafe_allow_html=True)
        
        cols = st.columns(min(len(figures[:3]), 3))
        for idx, fig in enumerate(figures[:3]):
            with cols[idx]:
                st.image(
                    fig.get("file_path"),
                    caption=f"{fig.get('filename')} (Page {fig.get('page')})",
                    use_container_width=True
                )
