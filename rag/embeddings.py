"""
Module de generation d'embeddings textuels multilingues pour MAINTiDOC.
Utilise sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 via FastEmbed / ONNX.
Prend en charge les questions techniques en francais, garantit des performances locales rapides
et documente la dimension vectorielle (384 dimensions).
"""

import os
from typing import List, Union
import numpy as np

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

DEFAULT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
EMBEDDING_DIM = 384


class TextEmbedder:
    """Gestionnaire d'embeddings multilingues optimise pour CPU local."""
    
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME):
        self.model_name = model_name
        self.embedding_dim = EMBEDDING_DIM
        self._model = None
        self._init_model()

    def _init_model(self):
        try:
            from fastembed import TextEmbedding
            self._model = TextEmbedding(self.model_name)
        except Exception as e:
            print(f"[ATTENTION] Impossible de charger le modele {self.model_name} : {e}")
            self._model = None

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Calcule les vecteurs d'embeddings pour une liste de textes en francais.
        """
        if not texts:
            return []
            
        if self._model is not None:
            try:
                embeddings_generator = self._model.embed(texts, batch_size=batch_size)
                return [arr.tolist() for arr in embeddings_generator]
            except Exception as e:
                print(f"[ERREUR] Echec lors du calcul d'embeddings : {e}")
                
        # Repli deterministe en cas d'indisponibilite du moteur ONNX (ex: tests isoles)
        print("[AVERTISSEMENT] Utilisation du generateur de secours normalise.")
        return [self._fallback_deterministic_vector(t) for t in texts]

    def embed_query(self, query: str) -> List[float]:
        """Genere le vecteur d'une question utilisateur."""
        results = self.embed_texts([query])
        return results[0] if results else [0.0] * self.embedding_dim

    def _fallback_deterministic_vector(self, text: str) -> List[float]:
        """Vecteur pseudo-aleatoire deterministe base sur le hachage pour les tests unitaires sans GPU."""
        import hashlib
        seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)
        rng = np.random.RandomState(seed)
        vec = rng.randn(self.embedding_dim).astype(np.float32)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec /= norm
        return vec.tolist()


# Instance singleton
_embedder_instance = None

def get_text_embedder() -> TextEmbedder:
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = TextEmbedder()
    return _embedder_instance


if __name__ == "__main__":
    emb = get_text_embedder()
    test_query = "Que signifie le code P-AL01 pour la pompe ?"
    vec = emb.embed_query(test_query)
    print(f"Modele actif : {emb.model_name}")
    print(f"Dimension vectorielle : {len(vec)}")
    print(f"Extrait vecteur : {vec[:4]}")
