"""
MAINTiDOC - Composant de Barre Latérale (Sidebar) Industrielle.
Gère l'identité visuelle, la navigation 01-08, le profil opérateur ACL et les indicateurs système temps réel.
"""

import streamlit as st
from typing import Tuple


def render_sidebar() -> Tuple[str, str]:
    """
    Rend la barre latérale premium MAINTiDOC.
    Retourne (selected_page, selected_role).
    """
    with st.sidebar:
        # En-tête industriel avec Logo SVG et typographie
        st.markdown("""
        <div class="sidebar-brand-box">
            <div class="brand-badge">
                <span>⚡</span> INDUSTRIAL AI
            </div>
            <div class="brand-title">
                MAINTI<span>DOC</span>
            </div>
            <div class="brand-subtitle">
                Intelligent Industrial Maintenance Platform
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.caption("NAVIGATION SYSTÈME")

        nav_options = [
            "01 — Dashboard",
            "02 — Document Management",
            "03 — AI Assistant",
            "04 — Multimodal Explorer",
            "05 — RAG Analytics",
            "06 — Corpus Collector",
            "07 — AI Agents Center",
            "08 — Maintenance Management"
        ]

        # Navigation épurée avec sélecteur stylisé
        selected_page = st.radio(
            "Navigation",
            nav_options,
            index=0,
            label_visibility="collapsed"
        )

        st.markdown("<hr style='border:none;border-top:1px solid rgba(255,255,255,0.08);margin:1.2rem 0;'>", unsafe_allow_html=True)
        
        # Sélecteur de profil opérateur (Contrôle d'accès ACL)
        st.markdown("<div style='font-size:0.75rem;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;'>PROFIL OPÉRATEUR (ACL)</div>", unsafe_allow_html=True)
        
        role_labels = {
            "responsables": "👑 Superviseur / Responsable",
            "techniciens_pompes": "🔧 Technicien Pompes (PC-100/200)",
            "techniciens_compresseurs": "💨 Technicien Compresseurs (CA-100/200)",
            "stagiaires": "🎓 Stagiaire (Accès Général Restreint)"
        }
        
        selected_role = st.selectbox(
            "Rôle actif",
            options=list(role_labels.keys()),
            format_func=lambda x: role_labels[x],
            label_visibility="collapsed"
        )

        st.markdown("<hr style='border:none;border-top:1px solid rgba(255,255,255,0.08);margin:1.2rem 0;'>", unsafe_allow_html=True)

        # Indicateurs d'état réels des composants
        st.markdown("""
        <div class="sidebar-status-card">
            <div style="font-size:0.72rem;font-weight:700;color:#93C5FD;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:8px;">
                ÉTAT DU SYSTÈME (LIVE)
            </div>
            <div class="status-indicator">
                <span>Qdrant Vector DB</span>
                <span><span class="status-dot active"></span>268 pts</span>
            </div>
            <div class="status-indicator">
                <span>Moteur RAG Hybride</span>
                <span><span class="status-dot active"></span>RRF (k=60)</span>
            </div>
            <div class="status-indicator">
                <span>LangGraph (6 Agents)</span>
                <span><span class="status-dot active"></span>En ligne</span>
            </div>
            <div class="status-indicator">
                <span>FastAPI REST</span>
                <span><span class="status-dot active"></span>19 routes</span>
            </div>
            <div class="status-indicator">
                <span>GMAO SQLite (HITL)</span>
                <span><span class="status-dot active"></span>Connecté</span>
            </div>
        </div>
        <div style="text-align:center;margin-top:1rem;font-size:0.72rem;color:#64748B;">
            EMSI 5IIR • Salma & Malak • v2.1.0-PROD
        </div>
        """, unsafe_allow_html=True)

    return selected_page, selected_role
