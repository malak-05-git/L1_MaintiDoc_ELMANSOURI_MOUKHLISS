"""
Script de validation du corpus documentaire MAINTiDOC (Point d'entree racine).
Delegue l'execution a ingestion.validate_corpus.
"""

from ingestion.validate_corpus import validate_corpus, find_corpus_dir
import os

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    rep1 = os.path.join(base_dir, "reports", "corpus_validation_report.md")
    rep2 = os.path.join(base_dir, "reports", "week_2", "01_validation_corpus.md")
    res, txt = validate_corpus(base_dir, rep1)
    os.makedirs(os.path.join(base_dir, "reports", "week_2"), exist_ok=True)
    with open(rep2, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"[OK] Validation terminee : {res['total_existing']}/{res['total_declared']} documents valides.")
