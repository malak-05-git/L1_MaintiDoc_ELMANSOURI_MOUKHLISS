"""
MAINTiDOC - Script officiel d'ingestion documentaire (Livrable 2 - Section 2.1).
Exécute la chaîne complète d'ingestion depuis le dossier du corpus :
  python scripts/ingest.py --corpus corpus/
"""

import os
import sys
import argparse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.relancer_ingestion import execute_unified_ingestion


def main():
    parser = argparse.ArgumentParser(description="Script d'ingestion officiel MAINTiDOC")
    parser.add_argument("--corpus", default="corpus", help="Chemin du dossier corpus (défaut: corpus)")
    parser.add_argument("--force", action="store_true", help="Force la réindexation complète")
    parser.add_argument("--verify-only", action="store_true", help="Vérifie l'intégrité sans réindexer")
    args = parser.parse_args()

    execute_unified_ingestion(force=args.force, verify_only=args.verify_only)


if __name__ == "__main__":
    main()
