"""
MAINTiDOC - Composant de Visualisation du Graphe Multi-Agents LangGraph.
Fournit la cartographie visuelle des 6 agents, l'état des nœuds et la trace pas-à-pas.
"""

import streamlit as st
from typing import Dict, Any, List


AGENTS_REGISTRY = [
    {
        "id": "router",
        "name": "Router Agent",
        "icon": "🧭",
        "role": "Qualification d'intention & Routage",
        "tools": ["Regex Classifier", "Intent Model"],
        "status": "Actif"
    },
    {
        "id": "retrieval",
        "name": "Retrieval Agent",
        "icon": "🔍",
        "role": "Recherche Hybride Qdrant + BM25",
        "tools": ["Qdrant Vector DB", "BM25 Okapi", "RRF Fusion"],
        "status": "Actif"
    },
    {
        "id": "vision",
        "name": "Vision Agent",
        "icon": "🔬",
        "role": "Analyse Visuelle & Figures",
        "tools": ["VLM Engine", "Figures Catalog", "BBox Localizer"],
        "status": "Actif"
    },
    {
        "id": "maintenance",
        "name": "Maintenance Agent",
        "icon": "📋",
        "role": "Propositions d'Ordres de Travail",
        "tools": ["GMAO SQLite", "Pydantic Validator", "LOTO Rules"],
        "status": "Actif"
    },
    {
        "id": "technical_expert",
        "name": "Technical Expert Agent",
        "icon": "⚙️",
        "role": "Génération Sourcée sans Extrapolation",
        "tools": ["Prompt Template", "Citation Engine", "Comparator"],
        "status": "Actif"
    },
    {
        "id": "validation",
        "name": "Validation Agent",
        "icon": "🛡️",
        "role": "Vérification de Preuves & Abstention",
        "tools": ["Grounding Scorer", "Anti-Hallucination Filter"],
        "status": "Actif"
    }
]


def render_agent_grid() -> None:
    """Affiche les 6 cartes descriptives des agents LangGraph."""
    cols = st.columns(3)
    for idx, agent in enumerate(AGENTS_REGISTRY):
        with cols[idx % 3]:
            st.markdown(f"""
            <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;padding:1rem;margin-bottom:12px;box-shadow:0 1px 3px rgba(0,0,0,0.05);border-top:3px solid #367BF5;">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
                    <span style="font-size:1.2rem;">{agent['icon']}</span>
                    <span style="background:rgba(24,182,164,0.15);color:#0D9488;font-size:0.7rem;font-weight:700;padding:2px 8px;border-radius:12px;">
                        ● {agent['status'].upper()}
                    </span>
                </div>
                <div style="font-weight:700;font-size:0.95rem;color:#101B2D;margin-bottom:2px;">{agent['name']}</div>
                <div style="font-size:0.78rem;color:#64748B;margin-bottom:8px;">{agent['role']}</div>
                <div style="display:flex;flex-wrap:wrap;gap:4px;">
                    {''.join([f'<span style="background:#F1F5F9;color:#334155;font-size:0.68rem;padding:2px 6px;border-radius:4px;border:1px solid #E2E8F0;">{t}</span>' for t in agent['tools']])}
                </div>
            </div>
            """, unsafe_allow_html=True)


def render_state_graph_diagram() -> None:
    """Affiche le diagramme officiel du StateGraph LangGraph sous format visuel moderne."""
    st.markdown("""
    <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;padding:1.4rem;margin:1rem 0;box-shadow:0 1px 3px rgba(0,0,0,0.05);">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
            <div style="font-weight:700;color:#101B2D;font-size:0.95rem;">Workflow LangGraph Exécutable (StateGraph)</div>
            <span style="background:#EFF6FF;color:#2563EB;font-size:0.75rem;padding:3px 8px;border-radius:6px;font-weight:600;">
                5 Branches Conditionnelles
            </span>
        </div>
        <div style="text-align:center;">
    """, unsafe_allow_html=True)

    st.markdown("""
    ```mermaid
    flowchart LR
        START((● START)) --> R[🧭 Router Agent]
        
        R -->|intention: standard| RET[🔍 Retrieval Agent]
        R -->|intention: hors_domaine| TE[⚙️ Technical Expert]
        
        RET -->|branche: multimodal| V[🔬 Vision Agent]
        RET -->|branche: ticket| M[📋 Maintenance Agent]
        RET -->|branche: documentaire| TE
        
        V --> TE
        M --> TE
        
        TE --> VAL[🛡️ Validation Agent]
        VAL --> END((● FIN))

        style START fill:#101B2D,stroke:#367BF5,color:#fff
        style END fill:#101B2D,stroke:#18B6A4,color:#fff
        style R fill:#EFF6FF,stroke:#367BF5,color:#1E3A8A,stroke-width:2px
        style RET fill:#F0FDF4,stroke:#18B6A4,color:#065F46,stroke-width:2px
        style V fill:#F5F3FF,stroke:#8B5CF6,color:#5B21B6
        style M fill:#FFFBEB,stroke:#F59E0B,color:#92400E
        style TE fill:#EFF6FF,stroke:#367BF5,color:#1E3A8A,stroke-width:2px
        style VAL fill:#ECFDF5,stroke:#10B981,color:#064E3B,stroke-width:2px
    ```
    """)
    st.markdown("</div></div>", unsafe_allow_html=True)


def render_step_trace(execution_trace: List[Dict[str, Any]]) -> None:
    """Affiche la trace d'exécution pas-à-pas avec statuts et latences réelles."""
    if not execution_trace:
        st.info("Aucune trace d'exécution disponible.")
        return

    st.markdown("<div style='font-weight:700;font-size:0.9rem;color:#101B2D;margin:1rem 0 0.5rem 0;'>📍 Trace d'Exécution pas-à-pas (Pipeline LangGraph) :</div>", unsafe_allow_html=True)
    
    for idx, step in enumerate(execution_trace, 1):
        agent_name = step.get("agent", "Agent")
        action = step.get("action", "")
        latency = step.get("latency_seconds", 0.0)
        
        st.markdown(f"""
        <div class="agent-step-row">
            <span class="agent-step-badge">ÉTAPE {idx}</span>
            <span style="font-weight:600;color:#1E293B;">{agent_name}</span>
            <span style="color:#64748B;">•</span>
            <span style="color:#334155;">{action}</span>
            <span class="agent-latency-chip">⏱️ {latency:.4f} s</span>
        </div>
        """, unsafe_allow_html=True)
