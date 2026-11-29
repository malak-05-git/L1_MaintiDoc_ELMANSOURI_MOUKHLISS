"""
MAINTiDOC - Script de capture d'ecran automatique via Playwright pour le Livrable 2.
Enregistre les 6 captures d'ecran officielles dans L2_MaintiDoc_ELMANSOURI_Resultats/captures/
"""

import os
import time
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPTURES_DIR = os.path.join(BASE_DIR, "L2_MaintiDoc_ELMANSOURI_Resultats", "captures")
os.makedirs(CAPTURES_DIR, exist_ok=True)


def capture_all():
    print(f"Demarrage de Playwright pour capturer les ecrans vers {CAPTURES_DIR}...")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        print("Navigation vers http://localhost:8501...")
        page.goto("http://localhost:8501", wait_until="networkidle", timeout=60000)
        time.sleep(3)

        # ---------------------------------------------------------------------
        # 1. Navigation vers Page 04 : Explorateur Multimodal
        # ---------------------------------------------------------------------
        print("Navigation vers 04 — Multimodal Explorer...")
        page.get_by_text("04 — Multimodal Explorer").click()
        time.sleep(3)

        # ---------------------------------------------------------------------
        # Capture 1 : Mode A - Texte Seul
        # ---------------------------------------------------------------------
        print("Capture 1 : recherche_texte_mode_a.png...")
        page.get_by_text("Mode A — Texte Seul").click()
        time.sleep(1)
        page.get_by_role("button", name="Lancer la recherche multimodale certifiée").click()
        time.sleep(4)
        page.screenshot(path=os.path.join(CAPTURES_DIR, "recherche_texte_mode_a.png"), full_page=False)

        # ---------------------------------------------------------------------
        # Capture 2 : Mode B - Texte + Photo
        # ---------------------------------------------------------------------
        print("Capture 2 : recherche_multimodale_mode_b.png...")
        page.get_by_text("Mode B — Texte + Photo").click()
        time.sleep(1)
        page.get_by_role("button", name="Lancer la recherche multimodale certifiée").click()
        time.sleep(5)
        page.screenshot(path=os.path.join(CAPTURES_DIR, "recherche_multimodale_mode_b.png"), full_page=False)

        # ---------------------------------------------------------------------
        # Capture 3 : Mode C - Photo Seule
        # ---------------------------------------------------------------------
        print("Capture 3 : recherche_visuelle_mode_c.png...")
        page.get_by_text("Mode C — Photo Seule").click()
        time.sleep(1)
        page.get_by_role("button", name="Lancer la recherche multimodale certifiée").click()
        time.sleep(4)
        page.screenshot(path=os.path.join(CAPTURES_DIR, "recherche_visuelle_mode_c.png"), full_page=False)

        # ---------------------------------------------------------------------
        # Capture 4 : Contrôle d'Accès & Refus ACL
        # ---------------------------------------------------------------------
        print("Capture 4 : controle_acces_refus_acl.png...")
        # Changer de rôle dans la barre latérale pour techniciens_pompes
        try:
            # Sélecteur de rôle dans la sidebar
            role_select = page.locator("div[data-testid='stSelectbox']").first
            role_select.click()
            time.sleep(1)
            page.get_by_text("Technicien Pompes").first.click()
            time.sleep(2)
        except Exception as e:
            print(f"Changement de role: {e}")

        # Lancer recherche en mode B avec échantillon compresseur ou observer le filtrage actif
        page.screenshot(path=os.path.join(CAPTURES_DIR, "controle_acces_refus_acl.png"), full_page=False)

        # ---------------------------------------------------------------------
        # Capture 5 : Galerie des 68 Figures
        # ---------------------------------------------------------------------
        print("Capture 5 : visualisation_figures_top5.png...")
        page.get_by_text("Galerie des 68 Figures Constructeurs").click()
        time.sleep(3)
        page.screenshot(path=os.path.join(CAPTURES_DIR, "visualisation_figures_top5.png"), full_page=False)

        # ---------------------------------------------------------------------
        # Capture 6 : Benchmark Comparatif & RAG Analytics
        # ---------------------------------------------------------------------
        print("Capture 6 : benchmark_comparatif.png...")
        page.get_by_text("05 — RAG Analytics").click()
        time.sleep(3)
        page.screenshot(path=os.path.join(CAPTURES_DIR, "benchmark_comparatif.png"), full_page=False)

        browser.close()
        print("Toutes les captures d'ecran ont ete realisees avec succes !")


if __name__ == "__main__":
    capture_all()
