# DOCUMENTATION TECHNIQUE DE L'API REST — MAINTiDOC

**Projet :** MAINTiDOC — Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle  
**Framework :** FastAPI 0.133.0 / Pydantic v2  
**URL locale :** `http://127.0.0.1:8000`  
**Swagger UI :** `http://127.0.0.1:8000/docs`  
**ReDoc :** `http://127.0.0.1:8000/redoc`  

---

## 1. Index des Endpoints REST

| Méthode | Route | Description | Tag |
|---|---|---|---|
| `GET` | `/health` | Vérification de l'état du serveur et de Qdrant | Santé |
| `GET` | `/documents` | Liste l'ensemble des documents (synthétiques + réels) | Gestion Documentaire |
| `POST` | `/documents/upload` | Téléversement et indexation vectorielle d'un nouveau PDF | Gestion Documentaire |
| `GET` | `/documents/{document_id}` | Consultation sécurisée des métadonnées avec ACL | Gestion Documentaire |
| `GET` | `/documents/{document_id}/download` | Téléchargement sécurisé du fichier PDF original | Gestion Documentaire |
| `GET` | `/documents/real/list` | Liste des manuels constructeurs réels indexés | Manuels Réels |
| `POST` | `/documents/real/answer` | Génération de réponse sourcée sur les manuels réels | Manuels Réels |
| `POST` | `/rag/search` | Recherche documentaire hybride (Dense + BM25 RRF) | RAG Avancé |
| `POST` | `/rag/answer` | Génération technique ancrée avec recherche hybride | RAG Avancé |
| `GET` | `/rag/evaluate` | Métriques et rapport officiel du banc d'essai | RAG Avancé |
| `POST` | `/agents/run` | Exécution du workflow multi-agents LangGraph | Orchestration LangGraph |
| `GET` | `/agents/status` | Topologie et statut des 6 agents spécialisés | Orchestration LangGraph |
| `POST` | `/maintenance/tickets` | Création d'une proposition de ticket GMAO | GMAO & Tickets |
| `GET` | `/maintenance/tickets` | Consultation des tickets de maintenance existants | GMAO & Tickets |
| `PATCH` | `/maintenance/tickets/{ticket_id}` | Validation humaine d'un ordre d'intervention | GMAO & Tickets |

---

## 2. Spécification Détaillée des Endpoints Clés

### 2.1 Recherche Hybride : `POST /rag/search`
Effectue une recherche combinée (Dense Vectorielle Qdrant + Lexicale BM25) avec fusion de rangs réciproques (RRF).

**Corps de la requête (`application/json`) :**
```json
{
  "query": "Quelles sont les huiles recommandées dans le Tableau 4 ?",
  "user_role": "responsables",
  "doc_id": "manuel_pompe_summit_2196",
  "top_k": 3
}
```

**Exemple de réponse (`200 OK`) :**
```json
{
  "status": "success",
  "query": "Quelles sont les huiles recommandées dans le Tableau 4 ?",
  "results_count": 3,
  "results": [
    {
      "chunk_id": "manuel_pompe_summit_2196_p15_c22",
      "document_id": "manuel_pompe_summit_2196",
      "document_title": "Manuel Pompes Centrifuges Summit 2196 / 2796",
      "page": 15,
      "score_hybride": 1.0,
      "score_dense": 0.6787,
      "score_lexical": 0.6366,
      "contenu": "Tableau 4 : Huiles de lubrification recommandées..."
    }
  ]
}
```

---

### 2.2 Exécution de l'Orchestration LangGraph : `POST /agents/run`
Déclenche le graphe d'états multi-agents LangGraph et renvoie la traçabilité complète des nœuds exécutés.

**Corps de la requête (`application/json`) :**
```json
{
  "question": "Où se trouve la vis de purge du compresseur ?",
  "user_role": "responsables",
  "doc_id": "manuel_compresseur_twinbusch"
}
```

**Exemple de réponse (`200 OK`) :**
```json
{
  "status": "success",
  "intent": "multimodal",
  "grounding_score": 1.0,
  "final_answer": "D'après la documentation officielle (Manuel Compresseur d'Air Twin Busch TWKL-200, Page 11)...",
  "citations": [
    {
      "document_id": "manuel_compresseur_twinbusch",
      "document_title": "Manuel Compresseur d'Air Twin Busch TWKL-200",
      "page": 11,
      "score": 0.82
    }
  ],
  "associated_figures": [
    {
      "figure_id": "manuel_compresseur_twinbusch_p11_fig1",
      "filename": "manuel_compresseur_twinbusch_p11_fig1.jpeg",
      "page": 11
    }
  ],
  "execution_trace": [
    {"agent": "RouterAgent", "action": "Qualification d'intention : 'multimodal'", "latency_seconds": 0.0002},
    {"agent": "RetrievalAgent", "action": "Recherche hybrid exécutée", "latency_seconds": 0.024},
    {"agent": "VisionAgent", "action": "Sélection de 2 figure(s) pour analyse", "latency_seconds": 0.003},
    {"agent": "TechnicalExpertAgent", "action": "Synthèse technique formulée", "latency_seconds": 0.0005},
    {"agent": "ValidationAgent", "action": "Audit qualité achevé", "latency_seconds": 0.0002}
  ],
  "total_latency_seconds": 0.028
}
```

---

### 2.3 Validation d'un Ticket de Maintenance : `PATCH /maintenance/tickets/{ticket_id}`
Permet au superviseur d'approuver ou rejeter une proposition d'ordre de travail (*Human-in-the-Loop*).

**Corps de la requête (`application/json`) :**
```json
{
  "status": "valide",
  "validated_by": "Ingénieur Chef d'Atelier",
  "comment": "Intervention autorisée pour l'arrêt programmé de samedi."
}
```

**Exemple de réponse (`200 OK`) :**
```json
{
  "status": "success",
  "message": "Statut du ticket TICK-20261122-F47D mis à jour : 'valide'"
}
```
