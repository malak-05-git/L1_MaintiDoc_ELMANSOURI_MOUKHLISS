"""
MAINTiDOC - Composants de cartes KPI et bannières visuelles industrielles.
"""

import streamlit as st
from typing import Optional


def render_hero_banner(
    title: str,
    subtitle: str,
    badge_text: str = "MAINTiDOC v2.1.0 • Plateforme IA Industrielle",
    status_text: str = "Système Opérationnel (100%)"
) -> None:
    """Affiche une bannière d'en-tête SaaS industrielle avec gradient bleu nuit et badge."""
    html_code = f"""
    <div class="hero-banner">
        <div class="hero-pill-badge">
            <span style="color:#18B6A4;">●</span> {badge_text} &nbsp;|&nbsp; <span style="color:#60A5FA;">{status_text}</span>
        </div>
        <h1 class="hero-title">{title}</h1>
        <p class="hero-subtitle">{subtitle}</p>
    </div>
    """
    st.markdown(html_code, unsafe_allow_html=True)


def render_kpi_card(
    title: str,
    value: str,
    subtitle: str,
    icon: str = "📊",
    theme: str = "blue",
    delta: Optional[str] = None
) -> None:
    """
    Rend une carte KPI professionnelle moderne.
    Themes: 'blue', 'teal', 'dark'.
    """
    theme_class = "teal" if theme == "teal" else ("dark" if theme == "dark" else "")
    delta_html = f'<span class="kpi-delta positive">{delta}</span>' if delta else ""

    html_code = f"""
    <div class="kpi-card {theme_class}">
        <div class="kpi-header">
            <span class="kpi-title">{title}</span>
            <div class="kpi-icon">{icon}</div>
        </div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-subtitle">
            {subtitle} {delta_html}
        </div>
    </div>
    """
    st.markdown(html_code, unsafe_allow_html=True)


def render_badge(text: str, status: str = "valide") -> str:
    """Génère le HTML d'un badge de statut."""
    status_lower = status.lower()
    if "valid" in status_lower:
        cls = "valide"
    elif "attente" in status_lower or "pend" in status_lower:
        cls = "pending"
    elif "rejet" in status_lower:
        cls = "rejete"
    elif "clot" in status_lower or "clos" in status_lower:
        cls = "cloture"
    else:
        cls = "valide"

    return f'<span class="badge-status {cls}">{text}</span>'
