# ==============================================================================
# MAINTiDOC — Dockerfile Officiel Multi-Services (Livrable 2)
# Base Python 3.11 Slim avec ONNX Runtime CPU et bibliothèques multimédia
# ==============================================================================

FROM python:3.11-slim

# Éviter l'écriture de bytecode et forcer le flush stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HF_HUB_DISABLE_SYMLINKS_WARNING=1

WORKDIR /app

# Installation des dépendances système légères pour PyMuPDF et traitement d'image
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copie et installation des dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code source et des configurations
COPY . .

# Exposer les ports API (8000) et Streamlit (8501)
EXPOSE 8000 8501

# Commande par défaut (démarrage API FastAPI)
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
