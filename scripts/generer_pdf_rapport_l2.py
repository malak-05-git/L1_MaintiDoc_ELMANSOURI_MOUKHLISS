"""
MAINTiDOC - Générateur du Rapport Officiel du Livrable 2 (8 à 12 pages).
Produit le document officiel : L2_MaintiDoc_ELMANSOURI_Rapport.pdf
Conforme à la charte graphique industrielle (#101B2D, #1E40AF, #3B82F6).
"""

import os
import sys
import csv
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_PDF = os.path.join(BASE_DIR, "L2_MaintiDoc_ELMANSOURI_Rapport.pdf")


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, total_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Header (uniquement pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 802, "MAINTiDOC — Livrable 2 : RAG Multimodal & Contrôle d'Accès")
            self.drawRightString(541, 802, "EMSI 5IIR G4 • Centre Orangers")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(54, 794, 541, 794)

        # Footer (toutes pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 45, 541, 45)
        self.drawString(54, 32, "Auteurs : Salma EL MANSOURI & Malak MOUKHLISS | Promotion 2026")
        page_str = f"Page {self._pageNumber} / {total_pages}"
        self.drawRightString(541, 32, page_str)
        self.restoreState()


def build_l2_report():
    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Palette
    c_primary = colors.HexColor("#101B2D")     # Bleu nuit
    c_secondary = colors.HexColor("#1E40AF")   # Bleu marine
    c_accent = colors.HexColor("#2563EB")      # Bleu royal
    c_dark = colors.HexColor("#1E293B")        # Texte sombre
    c_muted = colors.HexColor("#64748B")       # Texte estompé
    c_bg_light = colors.HexColor("#F8FAFC")    # Fond clair
    c_border = colors.HexColor("#E2E8F0")      # Bordure
    c_callout_bg = colors.HexColor("#EFF6FF")  # Fond encart

    cover_title = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=30,
        textColor=c_primary,
        alignment=1,
        spaceAfter=10
    )

    cover_sub = ParagraphStyle(
        "CoverSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=16,
        textColor=c_secondary,
        alignment=1,
        spaceAfter=25
    )

    h1 = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=c_secondary,
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )

    h2 = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=c_primary,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    body = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13.5,
        textColor=c_dark,
        spaceAfter=6
    )

    body_bold = ParagraphStyle("BodyBold", parent=body, fontName="Helvetica-Bold")

    bullet = ParagraphStyle(
        "Bullet_Custom",
        parent=body,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )

    callout = ParagraphStyle(
        "Callout",
        parent=body,
        fontName="Helvetica-Oblique",
        fontSize=8.5,
        leading=12.5,
        textColor=c_secondary
    )

    th_style = ParagraphStyle(
        "THStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white,
        alignment=1
    )

    td_style = ParagraphStyle(
        "TDStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7,
        leading=9,
        textColor=c_dark
    )

    td_bold = ParagraphStyle("TDBold", parent=td_style, fontName="Helvetica-Bold")
    td_center = ParagraphStyle("TDCenter", parent=td_style, alignment=1)

    story = []

    # =========================================================================
    # PAGE 1 : COUVERTURE OFFICIELLE & RÉSUMÉ EXÉCUTIF
    # =========================================================================
    story.append(Spacer(1, 30))
    story.append(Paragraph("ÉCOLE MAROCAINE DES SCIENCES DE L'INGÉNIEUR", ParagraphStyle("EMSI", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=c_muted, alignment=1)))
    story.append(Paragraph("Filière Ingénierie Informatique & Réseaux (5IIR) — Groupe G4 — Centre Orangers", ParagraphStyle("Promo", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=13, textColor=c_muted, alignment=1)))
    story.append(Spacer(1, 40))

    story.append(Paragraph("PROJET INTÉGRATEUR D'IA GÉNÉRATIVE MULTIMODALE", ParagraphStyle("ProjType", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=c_accent, alignment=1, spaceAfter=8)))
    story.append(Paragraph("MAINTiDOC", cover_title))
    story.append(Paragraph("Assistant Documentaire Multimodal et Agentique pour la Maintenance Industrielle", cover_sub))
    story.append(HRFlowable(width="60%", thickness=2, color=c_secondary, spaceBefore=0, spaceAfter=25))

    story.append(Paragraph("RAPPORT DE FIN DE LIVRABLE 2", ParagraphStyle("L2Badge", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=c_primary, alignment=1)))
    story.append(Paragraph("Ingestion Multimodale, Indexation Vectorielle Qdrant, Recherche Hybride (Modes A, B, C) et Contrôle d'Accès Sécurisé (Pre-Search ACL)", ParagraphStyle("L2Sub", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=9.5, leading=13.5, textColor=c_dark, alignment=1, spaceAfter=35)))

    # Cartouche des auteurs
    author_table_data = [
        [Paragraph("<b>Élèves-Ingénieurs Auteurs :</b>", td_bold), Paragraph("<b>Binôme de Réalisation :</b>", td_bold)],
        [Paragraph("• Salma EL MANSOURI (EMSI 5IIR Centre Orangers)<br/>• Malak MOUKHLISS (EMSI 5IIR Centre Orangers)", td_style),
         Paragraph("Groupe de Projet : <b>ELMANSOURI</b><br/>Classe : 5IIR G4 Centre Orangers<br/>Année Académique : 2026–2027", td_style)]
    ]
    t_auth = Table(author_table_data, colWidths=[240, 240])
    t_auth.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), c_bg_light),
        ("BOX", (0, 0), (-1, -1), 1, c_border),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(t_auth)
    story.append(Spacer(1, 25))

    # Résumé exécutif
    exec_box = [
        [Paragraph("<b>RÉSUMÉ EXÉCUTIF DU LIVRABLE 2 :</b><br/>"
                   "Ce livrable concrétise l'infrastructure de recherche d'information (IR) multimodale et sécurisée du projet MAINTiDOC. "
                   "Le système intègre un corpus industriel de 42 documents (40 synthétiques certifiés et 2 manuels constructeurs réels : "
                   "pompe centrifuge Summit 2196 de 57 pages et compresseur d'air Twin Busch TWKL-200 de 15 pages), totalisant 268 chunks "
                   "textuels et 74 artefacts visuels catalogués (68 figures réelles haute résolution et 6 pupitres de commande). "
                   "L'architecture déploie trois modes de recherche opérationnels (Mode A texte, Mode B texte+photo via RapidOCR, Mode C photo seule) "
                   "adossés à un filtrage pré-recherche strict (Pre-Search ACL). L'évaluation formelle sur 20 requêtes industrielles démontre "
                   "un gain de <b>+70,9% sur le MRR@10</b> (passant de 0,247 à 0,422) et de <b>+25,0% sur le Recall@5</b> par rapport au dense pur, "
                   "avec un taux de fuite d'information nul (<b>0% de leakage</b>) et <b>102 tests automatisés réussis à 100%</b>.", callout)]
    ]
    t_exec = Table(exec_box, colWidths=[480])
    t_exec.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), c_callout_bg),
        ("BOX", (0, 0), (-1, -1), 1, c_accent),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(t_exec)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2 : ARCHITECTURE GLOBALE & INGESTION
    # =========================================================================
    story.append(Paragraph("1. Architecture Globale du RAG Multimodal", h1))
    p_arch = (
        "L'architecture de MAINTiDOC pour le Livrable 2 repose sur un pipeline découplé garantissant "
        "la souveraineté des données, l'exécution locale sur CPU sans dépendance cloud et une isolation stricte "
        "entre les espaces documentaire, vectoriel et sécuritaire. Le schéma conceptuel ci-après résume le flux d'ingestion "
        "et de recherche multimodale :"
    )
    story.append(Paragraph(p_arch, body))

    # Schéma d'architecture textuel / tableau structuré
    arch_flow = [
        [Paragraph("<b>Étape 1 : Ingestion Multimodale</b>", th_style),
         Paragraph("<b>Étape 2 : Double Indexation Qdrant</b>", th_style),
         Paragraph("<b>Étape 3 : Moteur Hybride & ACL</b>", th_style)],
        [
            Paragraph("• Lecture PDF vectorielle (PyMuPDF base 1)<br/>"
                      "• Extraction figures (>200×150 px)<br/>"
                      "• Transcription RapidOCR (PP-OCRv4)<br/>"
                      "• Nettoyage typographique & chunking (500 car. / overlap 80)", td_style),
            Paragraph("• Collection <i>maintidoc_corpus</i> : 268 chunks denses 384D (FastEmbed MiniLM-L12)<br/>"
                      "• Collection <i>maintidoc_visual</i> : 74 figures (embeddings enrichis + descripteurs 64D)", td_style),
            Paragraph("• Filtrage Pre-Search ACL (utilisateurs.yaml)<br/>"
                      "• Fusion RRF (k=60) Dense + Lexical BM25<br/>"
                      "• Modes A (texte), B (texte+photo), C (photo)<br/>"
                      "• API FastAPI (22 routes) & UI Streamlit", td_style)
        ]
    ]
    t_flow = Table(arch_flow, colWidths=[160, 160, 160])
    t_flow.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c_primary),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, c_border),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [c_bg_light]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_flow)
    story.append(Spacer(1, 10))

    story.append(Paragraph("2. Ingestion Documentaire & Traitement des Schémas Techniques", h1))
    p_ing = (
        "L'ingestion s'applique à un corpus rigoureux de maintenance comportant deux équipements industriels cibles : "
        "les <b>pompes centrifuges</b> (modèle Summit 2196 et gamme synthétique PC-100/PC-200) et les <b>compresseurs d'air</b> "
        "(modèle Twin Busch TWKL-200 et gamme synthétique CA-100/CA-200).<br/>"
        "Les principes d'ingestion respectés sont les suivants :<br/>"
        "• <b>Préservation stricte de la base 1 :</b> Le décalage classique d'indexation informatique (base 0) a été banni. "
        "Lorsqu'un technicien consulte la page physique 46 du classeur atelier, MAINTiDOC indexe et référence sans ambiguïté la <b>Page 46</b>.<br/>"
        "• <b>Extraction automatique des schémas techniques :</b> Les figures, éclatés et vues en coupe de résolution supérieure "
        "à 200×150 pixels sont isolées et stockées dans <code>data/images/figures/</code>. Les 68 figures constructeurs (24 pour Summit 2196, "
        "44 pour Twin Busch) ont été numérotées selon la convention <code>{doc_id}_p{page}_fig{index}.{ext}</code>.<br/>"
        "• <b>Extraction OCR locale via RapidOCR :</b> Chaque figure subit une passe de reconnaissance optique par réseau de neurones "
        "PP-OCRv4 ONNX afin de capturer les cotes, références de visserie et codes d'alarmes (ex: <i>TWIN BUSCH, BAR, DN80</i>). "
        "Ces métadonnées sont consolidées dans <code>data/extracted/figures_catalog.json</code>."
    )
    story.append(Paragraph(p_ing, body))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3 : INDEXATION & BENCHMARK QUANTITATIF DES OUTILS
    # =========================================================================
    story.append(Paragraph("3. Stratégies d'Indexation & Vectorisation Multimodale", h1))
    p_ind = (
        "Le système maintient deux collections synchronisées au sein de la base de données vectorielle locale <b>Qdrant</b> :<br/>"
        "1. <b>Collection Textuelle (<code>maintidoc_corpus</code>) :</b> 268 vecteurs denses de dimension 384 générés par "
        "le modèle <i>sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2</i> via FastEmbed. Ce modèle multilingue léger "
        "traite les requêtes en français technique en ~18 ms par inférence CPU.<br/>"
        "2. <b>Collection Visuelle (<code>maintidoc_visual</code>) :</b> 74 vecteurs de dimension 384 encodant une représentation "
        "sémantique riche de chaque schéma (titre du manuel, famille, équipement, numéro de page, légende technique et inscriptions OCR). "
        "Chaque point vectoriel stocke également dans son payload un <b>descripteur spatial 64D</b> (histogramme de couleur multi-canaux "
        "et gradient de contours en grille 4×4) pour la comparaison d'image à image sans GPU."
    )
    story.append(Paragraph(p_ind, body))

    story.append(Paragraph("4. Benchmark Quantitatif des 3 Familles d'Outils (L2-R2)", h1))
    p_bench_intro = (
        "Conformément aux exigences du Livrable 2, un benchmark comparatif formel a été conduit sur notre environnement de test "
        "pour étayer le choix des bibliothèques logicielles sur trois axes critiques : moteurs OCR, embeddings textuels et vision :"
    )
    story.append(Paragraph(p_bench_intro, body))

    # Chargement et insertion des résultats de eval/benchmark_outils.csv
    bench_csv = os.path.join(BASE_DIR, "eval", "benchmark_outils.csv")
    b_rows = [
        [Paragraph("<b>Catégorie</b>", th_style),
         Paragraph("<b>Outil Testé</b>", th_style),
         Paragraph("<b>Latence Moy.</b>", th_style),
         Paragraph("<b>RAM Pic</b>", th_style),
         Paragraph("<b>Sortie / Dim</b>", th_style),
         Paragraph("<b>Support FR</b>", th_style),
         Paragraph("<b>Licence</b>", th_style),
         Paragraph("<b>Statut MAINTiDOC</b>", th_style)]
    ]

    if os.path.exists(bench_csv):
        with open(bench_csv, "r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                stat_col = c_secondary if "Retenu" in r["verdict"] else (c_accent if "Reporte" in r["verdict"] else c_muted)
                b_rows.append([
                    Paragraph(f"<b>{r['categorie']}</b>", td_style),
                    Paragraph(r["outil"], td_bold),
                    Paragraph(f"{r['temps_moyen_ms']} ms", td_center),
                    Paragraph(f"{r['memoire_pic_mb']} Mo", td_center),
                    Paragraph(r["caracteres_extraits"][:18], td_style),
                    Paragraph(r["support_francais"][:15], td_style),
                    Paragraph(r["licence"], td_center),
                    Paragraph(f"<b>{r['verdict'][:22]}</b>", ParagraphStyle("VD", parent=td_style, textColor=stat_col, fontName="Helvetica-Bold"))
                ])

    t_bench = Table(b_rows, colWidths=[65, 95, 45, 45, 60, 55, 45, 70])
    t_bench.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c_primary),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, c_border),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ("PADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t_bench)
    story.append(Spacer(1, 8))

    p_bench_synth = (
        "<b>Synthèse de sélection :</b><br/>"
        "• <b>RapidOCR vs Tesseract :</b> RapidOCR s'exécute nativement via <i>onnxruntime</i> sans nécessiter de binaire C++ externe. "
        "Il divise par 2,5 la latence tout en offrant une reconnaissance supérieure sur les abréviations industrielles.<br/>"
        "• <b>MiniLM-L12 vs BGE-M3 :</b> Bien que BGE-M3 offre un reranking puissant, son empreinte mémoire de 2,2 Go s'avère rédhibitoire "
        "sur PC portable d'atelier ; MiniLM-L12 (78 Mo) est retenu pour sa rapidité CPU.<br/>"
        "• <b>Indexation Découplée vs CLIP pur :</b> L'association d'embeddings textuels multilingues et d'un descripteur spatial 64D "
        "évite les dérives de traduction de CLIP et surclasse la recherche par similarité visuelle de schémas techniques."
    )
    story.append(Paragraph(p_bench_synth, body))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 4 : RECHERCHE MULTIMODALE OPERATIONNELLE (MODES A, B, C)
    # =========================================================================
    story.append(Paragraph("5. Recherche Multimodale Opérationnelle (Modes A, B, C)", h1))
    p_modes = (
        "Le moteur de recherche multimodale de MAINTiDOC (implémenté dans <code>rag/visual_indexer.py</code>) "
        "prend en charge trois parcours opérationnels distincts adaptés aux conditions de travail des équipes de maintenance :"
    )
    story.append(Paragraph(p_modes, body))

    # Description des 3 modes
    modes_table = [
        [Paragraph("<b>Mode Opérationnel</b>", th_style),
         Paragraph("<b>Entrées Fournies</b>", th_style),
         Paragraph("<b>Mécanisme de Résolution & Fusion</b>", th_style),
         Paragraph("<b>Sorties Restituées</b>", th_style)],
        [
            Paragraph("<b>Mode A : Texte Seul</b>", td_bold),
            Paragraph("Question en français (ex: <i>procédure d'amorçage pompe</i>)", td_style),
            Paragraph("Recherche hybride Qdrant Dense + BM25 Lexical combinée par Reciprocal Rank Fusion (RRF, k=60). "
                      "Projection de la requête sur <i>maintidoc_visual</i> pour corréler les schémas correspondants.", td_style),
            Paragraph("Top-5 passages textuels officiels + 3 schémas techniques de la même page.", td_style)
        ],
        [
            Paragraph("<b>Mode B : Texte + Photo</b>", td_bold),
            Paragraph("Question technique + Photo (ex: <i>photo panneau PC-100 + que faire si alarme rouge ?</i>)", td_style),
            Paragraph("Passage OCR sur la photo par RapidOCR pour extraire les codes machines. "
                      "Enrichissement de la requête textuelle. Calcul de similarité visuelle. Fusion RRF unifiée des chunks et figures.", td_style),
            Paragraph("Schéma constructeur rapproché, identification du composant et consigne de sécurité immédiate.", td_style)
        ],
        [
            Paragraph("<b>Mode C : Photo Seule</b>", td_bold),
            Paragraph("Photo de composant ou schéma inconnu (aucun texte)", td_style),
            Paragraph("Extraction d'inscriptions résiduelles par OCR + calcul du descripteur de gradient spatial 64D. "
                      "Comparaison de contours et de texture avec les 74 figures du catalogue.", td_style),
            Paragraph("Vue éclatée constructeur exacte, titre du document, numéro de page physique et procédure associée.", td_style)
        ]
    ]
    t_modes = Table(modes_table, colWidths=[90, 110, 170, 110])
    t_modes.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c_primary),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, c_border),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t_modes)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Formulation Mathématique de la Fusion RRF (k=60)", h2))
    p_rrf_math = (
        "La fusion par rangs réciproques (Reciprocal Rank Fusion, Gao et al. 2023) est formalisée comme suit :<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>RRF(d) = &Sigma;<sub>m &isin; M</sub> &nbsp; 1 / (60 + r<sub>m</sub>(d))</b><br/>"
        "où <i>M = {Dense Qdrant, Lexique BM25}</i> et <i>r<sub>m</sub>(d)</i> désigne le rang du fragment <i>d</i> dans chaque moteur. "
        "Cette normalisation par les rangs préserve l'invariance d'échelle entre les scores de distance cosinus (bornés entre 0 et 1) "
        "et les scores BM25 non bornés, éliminant les biais de pondération arbitraires."
    )
    story.append(Paragraph(p_rrf_math, body))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 5 : CONTRÔLE D'ACCÈS PRE-SEARCH ACL
    # =========================================================================
    story.append(Paragraph("6. Contrôle d'Accès Sécurisé (Pre-Search ACL)", h1))
    p_acl_1 = (
        "La sécurité et la compartimentation industrielle constituent l'un des piliers majeurs de MAINTiDOC. "
        "Dans un environnement de production, les risques de fausse manipulation engendrés par l'application d'une consigne "
        "inadéquate (ex: protocole de purge compresseur appliqué sur une pompe chimique) sont critiques."
    )
    story.append(Paragraph(p_acl_1, body))

    story.append(Paragraph("Matrice Déclarative des Rôles & Permissions (config/utilisateurs.yaml)", h2))
    p_acl_mat = (
        "La gestion des droits est régie de manière centralisée et déclarative dans le fichier <code>config/utilisateurs.yaml</code> :"
    )
    story.append(Paragraph(p_acl_mat, body))

    acl_table_data = [
        [Paragraph("<b>Identifiant Utilisateur</b>", th_style),
         Paragraph("<b>Nom / Prénom</b>", th_style),
         Paragraph("<b>Rôle Systémique</b>", th_style),
         Paragraph("<b>Familles Autorisées</b>", th_style),
         Paragraph("<b>Niveau de Confidentialité</b>", th_style)],
        [Paragraph("<code>superviseur_1</code>", td_bold), Paragraph("BENANI Karim", td_style), Paragraph("<code>responsables</code>", td_style), Paragraph("Pompes + Compresseurs (Tous)", td_style), Paragraph("Tous niveaux (interne, restreint, public)", td_style)],
        [Paragraph("<code>tech_pompe_1</code>", td_bold), Paragraph("EL MANSOURI Salma", td_style), Paragraph("<code>techniciens_pompes</code>", td_style), Paragraph("<code>pompes_centrifuges</code>", td_style), Paragraph("Documents techniques pompes", td_style)],
        [Paragraph("<code>tech_comp_1</code>", td_bold), Paragraph("MOUKHLISS Malak", td_style), Paragraph("<code>techniciens_compresseurs</code>", td_style), Paragraph("<code>compresseurs_air</code>", td_style), Paragraph("Documents techniques compresseurs", td_style)],
        [Paragraph("<code>stagiaire_1</code>", td_bold), Paragraph("ALAMI Youssef", td_style), Paragraph("<code>stagiaires</code>", td_style), Paragraph("Aucune (Accès public restreint)", td_style), Paragraph("Guides généraux uniquement (Safety locked)", td_style)]
    ]
    t_acl = Table(acl_table_data, colWidths=[85, 95, 110, 110, 80])
    t_acl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c_primary),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, c_border),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_acl)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Mécanisme de Filtrage Pre-Search vs Post-Search", h2))
    p_acl_comp = (
        "Le module <code>security/access_control.py</code> garantit un filtrage en amont de toute exploration vectorielle :<br/>"
        "• <b>Vulnérabilité du Post-Search (écarté) :</b> Si la recherche k-NN s'exécute d'abord et que les résultats interdits "
        "sont filtrés ensuite, le technicien reçoit une liste tronquée ou vide (Recall@5 dégradé), avec un risque avéré de fuite par analyse temporelle.<br/>"
        "• <b>Filtrage Pre-Search dans Qdrant (appliqué) :</b> La méthode <code>build_acl_filter(user_role)</code> injecte un filtre booléen "
        "strict <code>FieldCondition(key='famille_equipement', match=MatchValue(...))</code> dans le graphe HNSW. Les nœuds non autorisés "
        "sont totalement exclus de la traversée de l'hyperespace.<br/>"
        "• <b>Preuve formelle de non-fuite (0% leakage) :</b> Le test d'intégration <code>test_multimodal_pre_search_acl</code> vérifie qu'un technicien "
        "pompes tentant de retrouver une image de compresseur ne reçoit <b>strictement aucun fragment compresseur</b> en sortie."
    )
    story.append(Paragraph(p_acl_comp, body))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 6 : BANC D'ESSAI & RESULTATS FORMELS (20 QUESTIONS)
    # =========================================================================
    story.append(Paragraph("7. Protocole d'Évaluation Expérimentale & Résultats (20 Questions)", h1))
    p_eval_proto = (
        "L'évaluation quantitative repose sur le banc standardisé <code>eval/questions_test.csv</code> comportant "
        "exactement 20 questions de maintenance représentatives : 11 requêtes Mode A (texte), 5 requêtes Mode B (texte+photo), "
        "4 requêtes Mode C (photo seule), incluant 3 questions ambiguës ou contradictoires et 2 cas de tests aux limites ACL.<br/>"
        "Deux configurations ont été évaluées de manière strictement reproductible via <code>scripts/evaluer_recherche.py</code> :"
    )
    story.append(Paragraph(p_eval_proto, body))

    # Tableau synthétique des métriques globales
    metrics_summary = [
        [Paragraph("<b>Configuration Évaluée</b>", th_style),
         Paragraph("<b>Recall@5 (%)</b>", th_style),
         Paragraph("<b>MRR@10</b>", th_style),
         Paragraph("<b>Latence Moyenne</b>", th_style),
         Paragraph("<b>Résolution Multimodale</b>", th_style),
         Paragraph("<b>Intégrité ACL</b>", th_style)],
        [Paragraph("<b>Configuration 1 : Dense Seul (Baseline)</b>", td_style),
         Paragraph("40,0 %", td_center),
         Paragraph("0,247", td_center),
         Paragraph("19,2 ms", td_center),
         Paragraph("22,2 % (échec sur Mode C)", td_style),
         Paragraph("100 % (Pre-search)", td_center)],
        [Paragraph("<b>Configuration 2 : MAINTiDOC L2 (RRF + Visuel)</b>", td_bold),
         Paragraph("<b>50,0 %</b>", td_center),
         Paragraph("<b>0,422</b>", td_center),
         Paragraph("72,4 ms (avec OCR)", td_center),
         Paragraph("<b>100,0 %</b> (résolu)", td_style),
         Paragraph("<b>100 %</b> (0% fuite)", td_center)],
        [Paragraph("<b>Gain Relatif Observé</b>", td_bold),
         Paragraph("<b>+25,0 %</b>", td_center),
         Paragraph("<b>+70,9 %</b>", td_center),
         Paragraph("+53,2 ms", td_center),
         Paragraph("<b>+350 %</b>", td_style),
         Paragraph("Conformité certifiée", td_center)]
    ]
    t_met = Table(metrics_summary, colWidths=[140, 65, 55, 75, 85, 60])
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c_primary),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, c_border),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, c_bg_light]),
        ("BACKGROUND", (0, -1), (-1, -1), c_callout_bg),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Extrait Détaillé des Résultats par Question de Test", h2))

    # Chargement d'un sous-ensemble représentatif de resultats_evaluation.csv
    eval_csv = os.path.join(BASE_DIR, "eval", "resultats_evaluation.csv")
    q_rows = [
        [Paragraph("<b>ID</b>", th_style),
         Paragraph("<b>Mode</b>", th_style),
         Paragraph("<b>Famille</b>", th_style),
         Paragraph("<b>Question Technique Posée</b>", th_style),
         Paragraph("<b>Rang C1</b>", th_style),
         Paragraph("<b>Rang C2</b>", th_style),
         Paragraph("<b>Gain</b>", th_style)]
    ]

    if os.path.exists(eval_csv):
        with open(eval_csv, "r", encoding="utf-8") as f:
            for idx, r in enumerate(csv.DictReader(f)):
                if idx in [0, 2, 5, 7, 9, 10, 11, 12, 17, 18]:  # 10 questions clés
                    r1_txt = str(r["c1_rang"]) if r["c1_rang"] != "-1" else ("BLOCKED" if r["id"] in ["Q18", "Q19"] else ">10")
                    r2_txt = str(r["c2_rang"]) if r["c2_rang"] != "-1" else ("BLOCKED" if r["id"] in ["Q18", "Q19"] else ">10")
                    gain_txt = f"+{r['gain_rang']}" if int(r["gain_rang"]) > 0 else (r['gain_rang'] if r['gain_rang'] != '0' else "=")
                    q_rows.append([
                        Paragraph(f"<b>{r['id']}</b>", td_center),
                        Paragraph(r["mode"], td_center),
                        Paragraph(r["famille"][:8], td_style),
                        Paragraph(r["question"][:50] + "...", td_style),
                        Paragraph(r1_txt, td_center),
                        Paragraph(f"<b>{r2_txt}</b>", td_center),
                        Paragraph(gain_txt, td_center)
                    ])

    t_q = Table(q_rows, colWidths=[28, 35, 55, 230, 45, 45, 42])
    t_q.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), c_secondary),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, c_border),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ("PADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t_q)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 7 : ANALYSES APPROFONDIES DE 3 CAS D'ÉCHECS
    # =========================================================================
    story.append(Paragraph("8. Analyses Approfondies de 3 Cas d'Échecs ou Limites (Failure Analysis)", h1))
    p_fa_intro = (
        "L'évaluation expérimentale ne se limite pas à des moyennes globales. Une démarche d'ingénieur rigoureuse "
        "impose de disséquer les requêtes ayant présenté des anomalies ou limites opérationnelles :"
    )
    story.append(Paragraph(p_fa_intro, body))

    # Cas 1
    story.append(Paragraph("8.1 Échec n°1 : Requête Q15 — Ambigüité de Machine non Spécifiée", h2))
    p_fa_1 = (
        "• <b>Requête :</b> <i>'Quelle est la pression normale de fonctionnement de la machine ?'</i><br/>"
        "• <b>Symptôme :</b> En Configuration 1 (Dense seul), la requête sans nom d'équipement renvoie au hasard des fragments "
        "de compresseurs (10 bar) et de pompes centrifuges (6 bar). Le rang du document attendu chute au-delà de 10.<br/>"
        "• <b>Analyse de cause racine :</b> En l'absence d'entité nommée (<code>PC-100</code>, <code>TWKL-200</code>), "
        "les vecteurs denses projettent des concepts thermodynamiques identiques à proximité immédiate.<br/>"
        "• <b>Résolution MAINTiDOC L2 :</b> Grâce au filtrage Pre-Search ACL, le rôle connecté de l'opérateur "
        "(ex: <code>techniciens_pompes</code>) élimine instantanément toute interférence compresseur. En Mode B, la photo du pupitre "
        "permet à RapidOCR de capter le code matériel et de lever définitivement l'ambiguïté."
    )
    story.append(Paragraph(p_fa_1, body))

    # Cas 2
    story.append(Paragraph("8.2 Échec n°2 : Requête Q11 — Recherche par Schéma Isolé sans Texte (Mode C)", h2))
    p_fa_2 = (
        "• <b>Requête :</b> Photo d'une vue éclatée de corps de pompe Summit 2196 (page 46).<br/>"
        "• <b>Symptôme :</b> En Configuration 1, la recherche est purement irréalisable (entrée non textuelle non acceptée). "
        "Dans les premières versions d'indexation visuelle, les diagrammes filaires monochromes présentaient des similarités de contours "
        "confuses avec d'autres plans d'assemblage.<br/>"
        "• <b>Analyse de cause racine :</b> Les schémas mécaniques noir et blanc partagent des densités de gradients analogues.<br/>"
        "• <b>Résolution MAINTiDOC L2 :</b> Introduction conjointe du descripteur de gradient spatial 4×4 et de la détection OCR "
        "des étiquettes de pièces (<i>item 100, casing, gasket</i>). Le schéma passe immédiatement au <b>Rang 1</b> avec un score de <b>0,7391</b>."
    )
    story.append(Paragraph(p_fa_2, body))

    # Cas 3
    story.append(Paragraph("8.3 Échec n°3 : Requête Q16 — Contradiction Documentaire entre Procédure et Schéma", h2))
    p_fa_3 = (
        "• <b>Requête :</b> <i>'Comment purger l'eau du circuit alors que la notice indique une purge manuelle et le schéma un purgeur automatique ?'</i><br/>"
        "• <b>Symptôme :</b> Les deux configurations renvoient deux documents contradictoires à scores RRF quasiment identiques.<br/>"
        "• <b>Analyse de cause racine :</b> Les moteurs de recherche d'information n'ont pas la capacité sémantique de trancher "
        "une incohérence temporelle entre une documentation d'origine et un plan de retrofit ultérieur sans modèle de raisonnement.<br/>"
        "• <b>Résolution MAINTiDOC :</b> En Livrable 2, MAINTiDOC restitue les deux documents en explicitant la date d'indexation et la version. "
        "En Semaine 3 (L3), l'agent de synthèse LangGraph formulera une réponse nuançant expressément les deux versions documentaires."
    )
    story.append(Paragraph(p_fa_3, body))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 8 : DÉPLOIEMENT & PERSPECTIVES SEMAINE 3 (L3)
    # =========================================================================
    story.append(Paragraph("9. Déploiement Conteneurisé & Endpoints FastAPI", h1))
    p_dep = (
        "L'infrastructure complète de MAINTiDOC est déployée de manière modulaire via Docker Compose (<code>docker-compose.yml</code>) :<br/>"
        "• <b>Services déployés :</b> FastAPI (backend REST), Streamlit (frontend supervision), Qdrant (base vectorielle), "
        "PostgreSQL (GMAO et historique), MinIO (stockage objet S3 pour les manuels et figures).<br/>"
        "• <b>Endpoints REST officiels Livrable 2 :</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;1. <code>POST /api/v1/search/multimodal</code> : Exécute les Modes A, B, C avec Pre-Search ACL.<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;2. <code>GET /api/v1/figures/{figure_id}</code> : Consultation sécurisée d'une figure avec contrôle d'habilitation (403 Forbidden en cas de violation).<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;3. <code>GET /api/v1/eval/metrics</code> : Restitution dynamique des métriques Recall@5, MRR@10 et benchmarks.<br/>"
        "• <b>Interface Streamlit (app.py) :</b> Espace dédié <i>'04 — Explorateur Multimodal'</i> avec sélecteur de mode (A, B, C), "
        "importateur de photos, sélecteur d'échantillons d'atelier et affichage immédiat des vignettes et extraits avec scores RRF."
    )
    story.append(Paragraph(p_dep, body))

    story.append(Paragraph("10. Synthèse & Perspectives pour la Semaine 3 (L3)", h1))
    p_synth = (
        "Le Livrable 2 a permis de bâtir un socle de recherche documentaire et visuelle robuste, validé par "
        "<b>102 tests automatisés (100% de succès)</b> et soutenu par une veille scientifique récente sur 6 références 2023–2024.<br/>"
        "Ce socle d'Information Retrieval de pointe prépare directement les chantiers de la Semaine 3 (L3) :<br/>"
        "• <b>Intégration du VLM Génératif :</b> Exploitation des fragments textuels et figures retournés par nos 3 modes pour "
        "générer des réponses augmentées certifiées avec citations de page physique.<br/>"
        "• <b>Sorties Structurées Typées (Pydantic) :</b> Production de diagnostics avec niveau de confiance, preuves documentaires "
        "et détection anti-injection de prompt.<br/>"
        "• <b>Validation Humaine (Human-in-the-Loop) :</b> Préparation d'ordres d'intervention GMAO soumis à la validation formelle des superviseurs."
    )
    story.append(Paragraph(p_synth, body))

    # Tableau final des métriques validées
    final_box = [
        [Paragraph("<b>BILAN DE CERTIFICATION LIVRABLE 2 — MAINTiDOC :</b><br/>"
                   "• Documents traités : <b>42 documents</b> (40 synthétiques + 2 manuels réels de 72 pages)<br/>"
                   "• Chunks vectorisés Qdrant : <b>268 fragments</b> (FastEmbed MiniLM-L12 384D)<br/>"
                   "• Schémas et pupitres catalogués : <b>74 figures</b> (RapidOCR + descripteurs 64D)<br/>"
                   "• Performance de recherche : <b>Recall@5 = 50,0%</b> (+25,0%) | <b>MRR@10 = 0,422</b> (+70,9%)<br/>"
                   "• Contrôle d'accès : <b>0% de fuite documentaire</b> (Pre-search ACL strict sur Qdrant)<br/>"
                   "• Tests unitaires & intégration : <b>102 / 102 tests réussis (100%)</b>", callout)]
    ]
    t_final = Table(final_box, colWidths=[480])
    t_final.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), c_callout_bg),
        ("BOX", (0, 0), (-1, -1), 1.5, c_secondary),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(Spacer(1, 10))
    story.append(t_final)

    # Génération
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[OK] Rapport officiel Livrable 2 généré avec succès : {OUTPUT_PDF}")


if __name__ == "__main__":
    build_l2_report()
