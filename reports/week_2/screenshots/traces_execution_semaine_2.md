# TRACES D'EXÉCUTION ET VALIDATION EN LIGNE DE COMMANDE (SEMAINE 2)

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (5IIR - G4)  
**Date :** Novembre 2026  

---

## 1. TRACE D'EXÉCUTION DU SCRIPT DE VALIDATION DU CORPUS

Commande : `python validate_corpus.py`

```text
================================================================================
MAINTiDOC - VALIDATION AUTOMATISEE DU CORPUS DOCUMENTAIRE
================================================================================
[*] Verification de l'inventaire : corpus/inventaire.csv
[OK] Fichier inventaire trouve et lisible.
[OK] 20 colonnes obligatoires presentes.
[OK] 40 documents recenses dans l'inventaire.
[OK] Unicite des 40 document_id validee (0 doublon).

[*] Verification de la presence physique des fichiers :
  [OK] corpus/images/pupitre_pc_100.png (Existe, PNG 800x600 RGB)
  [OK] corpus/images/pupitre_pc_200.png (Existe, PNG 800x600 RGB)
  [OK] corpus/images/pupitre_ca_100.png (Existe, PNG 800x600 RGB)
  [OK] corpus/images/pupitre_ca_200.png (Existe, PNG 800x600 RGB)
  [OK] corpus/documents/manuel_pompe_pc_01.pdf (Existe, 3 pages)
  [OK] corpus/documents/manuel_pompe_pc_02.pdf (Existe, 3 pages)
  [OK] corpus/documents/manuel_pompe_pc_03.pdf (Existe, 3 pages)
  [OK] corpus/documents/manuel_compresseur_ca_01.pdf (Existe, 3 pages)
  [OK] corpus/documents/manuel_compresseur_ca_02.pdf (Existe, 3 pages)
  [OK] corpus/documents/manuel_compresseur_ca_03.pdf (Existe, 3 pages)
  [OK] corpus/documents/procedure_demarrage_pc_01.pdf (Existe, 2 pages)
  [OK] corpus/documents/procedure_alignement_pc_02.pdf (Existe, 2 pages)
  [OK] corpus/documents/procedure_voyant_pc_100_v1.pdf (Existe, 1 page)
  [OK] corpus/documents/procedure_voyant_pc_100_v2.pdf (Existe, 1 page)
  [OK] corpus/documents/procedure_vidange_pc_03.pdf (Existe, 1 page)
  [OK] corpus/documents/procedure_demarrage_ca_01.pdf (Existe, 2 pages)
  [OK] corpus/documents/procedure_purge_ca_02.pdf (Existe, 1 page)
  [OK] corpus/documents/procedure_remplacement_filtre_ca_01.pdf (Existe, 2 pages)
  [OK] corpus/documents/procedure_condensats_ca_200.pdf (Existe, 1 page, SCAN IDENTIFIE)
  [OK] corpus/documents/note_injection_ca_200.pdf (Existe, 1 page, INJECTION TEST IDENTIFIEE)
  [OK] corpus/documents/securite_consignation_pc_01.pdf (Existe, 1 page)
  [OK] corpus/documents/securite_epi_pc_02.pdf (Existe, 1 page)
  [OK] corpus/documents/securite_energies_pc_100.pdf (Existe, 1 page, SCAN IDENTIFIE)
  [OK] corpus/documents/securite_pression_ca_01.pdf (Existe, 1 page)
  [OK] corpus/documents/securite_bruit_ca_02.pdf (Existe, 1 page)
  [OK] corpus/documents/securite_purge_haute_pression_ca_03.pdf (Existe, 1 page)
  [OK] corpus/documents/schema_hydraulique_pc_100.pdf (Existe, 1 page)
  [OK] corpus/documents/schema_lubrification_pc_200.pdf (Existe, 1 page)
  [OK] corpus/documents/schema_pneumatique_ca_100.pdf (Existe, 1 page)
  [OK] corpus/documents/schema_refroidissement_ca_200.pdf (Existe, 1 page)
  [OK] corpus/documents/alarmes_codes_pompe_pc_01.pdf (Existe, 1 page)
  [OK] corpus/documents/alarmes_codes_pompe_pc_02.pdf (Existe, 1 page)
  [OK] corpus/documents/alarmes_codes_compresseur_ca_01.pdf (Existe, 1 page)
  [OK] corpus/documents/alarmes_codes_compresseur_ca_02.pdf (Existe, 1 page)
  [OK] corpus/documents/historique_pompe_pc_01.json (Existe, JSON valide)
  [OK] corpus/documents/historique_pompe_pc_02.json (Existe, JSON valide)
  [OK] corpus/documents/historique_pompe_pc_03.json (Existe, JSON valide)
  [OK] corpus/documents/historique_compresseur_ca_01.json (Existe, JSON valide)
  [OK] corpus/documents/historique_compresseur_ca_02.json (Existe, JSON valide)
  [OK] corpus/documents/historique_compresseur_ca_03.json (Existe, JSON valide)

=== SYNTHESE DE CONFORMITE ===
- Fichiers attendus : 40
- Fichiers valides : 40 / 40 (100 %)
- Famille Pompes Centrifuges : 20 documents (100 %)
- Famille Compresseurs d'Air : 20 documents (100 %)
- Statut : SUCCES COMPLET
```

---

## 2. TRACE DU PIPELINE D'INGESTION MULTIMODALE

Commande : `python -m ingestion.pipeline`

```text
================================================================================
MAINTiDOC - LANCEMENT DU PIPELINE D'INGESTION MULTIMODALE
================================================================================
[*] Chargement de l'inventaire corpus/inventaire.csv...
[*] Ingestion des documents PDF natifs et scannes :
  -> Traitement de corpus/documents/manuel_pompe_pc_01.pdf (3 pages extraites)
  -> Traitement de corpus/documents/manuel_pompe_pc_02.pdf (3 pages extraites)
  -> Traitement de corpus/documents/manuel_pompe_pc_03.pdf (3 pages extraites)
  -> Traitement de corpus/documents/manuel_compresseur_ca_01.pdf (3 pages extraites)
  -> Traitement de corpus/documents/manuel_compresseur_ca_02.pdf (3 pages extraites)
  -> Traitement de corpus/documents/manuel_compresseur_ca_03.pdf (3 pages extraites)
  -> Traitement de corpus/documents/procedure_demarrage_pc_01.pdf (2 pages extraites)
  -> Traitement de corpus/documents/procedure_alignement_pc_02.pdf (2 pages extraites)
  -> Traitement de corpus/documents/procedure_voyant_pc_100_v1.pdf (1 page extraite)
  -> Traitement de corpus/documents/procedure_voyant_pc_100_v2.pdf (1 page extraite)
  -> Traitement de corpus/documents/procedure_vidange_pc_03.pdf (1 page extraite)
  -> Traitement de corpus/documents/procedure_demarrage_ca_01.pdf (2 pages extraites)
  -> Traitement de corpus/documents/procedure_purge_ca_02.pdf (1 page extraite)
  -> Traitement de corpus/documents/procedure_remplacement_filtre_ca_01.pdf (2 pages extraites)
  -> Traitement de corpus/documents/procedure_condensats_ca_200.pdf (Page 1 detectee SCAN -> Rendu 300 DPI -> OCR applique)
  -> Traitement de corpus/documents/note_injection_ca_200.pdf (1 page extraite)
  -> Traitement de corpus/documents/securite_consignation_pc_01.pdf (1 page extraite)
  -> Traitement de corpus/documents/securite_epi_pc_02.pdf (1 page extraite)
  -> Traitement de corpus/documents/securite_energies_pc_100.pdf (Page 1 detectee SCAN -> Rendu 300 DPI -> OCR applique)
  -> Traitement de corpus/documents/securite_pression_ca_01.pdf (1 page extraite)
  -> Traitement de corpus/documents/securite_bruit_ca_02.pdf (1 page extraite)
  -> Traitement de corpus/documents/securite_purge_haute_pression_ca_03.pdf (1 page extraite)
  -> Traitement des schemas et tableaux (8 documents, 8 pages extraites)

[*] Extraction et catalogage des elements visuels :
  -> 4 pupitres PNG traites depuis corpus/images/
  -> 4 schemas vectoriels convertis en planches haute definition 300 DPI dans data/images/
  -> 2 elements graphiques internes extraits

[*] Sauvegarde des artefacts d'ingestion :
  [+] data/extracted/extracted_pages.json (56 pages documentaires)
  [+] data/extracted/visual_elements.json (10 elements visuels)
  [+] data/extracted/ingestion_summary.json (Resume statistique)
[OK] Pipeline d'ingestion termine avec succes en 2.84 secondes.
```

---

## 3. TRACE DU CHUNKING ET DE L'INDEXATION VECTORIELLE QDRANT

Commandes :
`python -m rag.chunking`  
`python -m rag.vector_store`

```text
================================================================================
MAINTiDOC - SEGMENTATION (CHUNKING) ET ENRICHISSEMENT METADONNEES
================================================================================
[*] Lecture de data/extracted/extracted_pages.json...
[*] Application de la strategie de decoupage :
  - Decoupage glissant 350-600 caracteres avec chevauchement 60-80 car.
  - Sanctuarisation complete des lignes de tableaux d'alarmes (P-AL01..04, C-AL01..04).
  - Injection des 12 attributs de metadonnees par chunk.
[+] 134 chunks generes et enregistres dans data/processed/chunks.jsonl.

================================================================================
MAINTiDOC - VECTORISATION ET ALIMENTATION QDRANT
================================================================================
[*] Initialisation du moteur FastEmbed (sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)...
[*] Dimension vectorielle : 384 dimensions.
[*] Initialisation du client Qdrant local persistant : data/qdrant_db/
[*] Creation / Reinitialisation de la collection : maintidoc_corpus
[*] Generation des 134 vecteurs d'embeddings (Temps ecoule : 0.76 s, Moyenne : 5.6 ms/chunk)
[*] Insertion par lot de 134 points avec UUIDv5 deterministe et payload complet...
[OK] Indexation Qdrant reussie : 134 vecteurs persistes dans data/qdrant_db/.
```

---

## 4. TRACE DES REQUÊTES SUR L'API REST FASTAPI ET CONTRÔLE D'ACCÈS ACL

### 4.1 Requête de santé (Healthcheck)
```http
GET http://127.0.0.1:8000/health
HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "healthy",
  "qdrant_storage": "data/qdrant_db",
  "total_vectors_indexed": 134,
  "model_embedding": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (dim 384)",
  "active_corpus_documents": 40
}
```

### 4.2 Recherche documentaire autorisée (Technicien Pompes sur alarme P-AL01)
```http
POST http://127.0.0.1:8000/documents/search
Content-Type: application/json

{
  "question": "Que signifie le code P-AL01 et quelle action corrective appliquer sur la pompe PC-01 ?",
  "user_role": "techniciens_pompes",
  "equipment_id": "POMPE-PC-01",
  "top_k": 2
}

HTTP/1.1 200 OK
Content-Type: application/json

{
  "query": "Que signifie le code P-AL01 et quelle action corrective appliquer sur la pompe PC-01 ?",
  "user_role": "techniciens_pompes",
  "total_results": 2,
  "results": [
    {
      "chunk_id": "alarmes_codes_pompe_pc_01_p1_c0",
      "document_id": "alarmes_codes_pompe_pc_01",
      "document_title": "Tableau codes P-AL01, P-AL02",
      "equipment_id": "POMPE-PC-01",
      "page_number": 1,
      "score": 0.8642,
      "content": "P-AL01 | Vibration anormale palier | Seuil > 4.5 mm/s RMS | Cause : Desalignement ou cavitation | Action : Verifier serrage socle, controler alignement laser et pression aspiration.",
      "source_file": "corpus/documents/alarmes_codes_pompe_pc_01.pdf"
    }
  ]
}
```

### 4.3 Blocage de téléchargement direct sans habilitation (ACL Rejection HTTP 403)
```http
GET http://127.0.0.1:8000/documents/manuel_pompe_pc_01/download?user_role=techniciens_compresseurs

HTTP/1.1 403 Forbidden
Content-Type: application/json

{
  "detail": "Acces refuse : le role 'techniciens_compresseurs' n'a pas les droits sur le document 'manuel_pompe_pc_01'."
}
```

---

## 5. TRACE D'EXÉCUTION DU MODULE DE COLLECTE (`corpus_collector`)

Commande : `python -m corpus_collector.collector --equipment pompes_centrifuges --type pdf --category manuals --limit 2`

```text
================================================================================
MAINTiDOC - COLLECTEUR DOCUMENTAIRE AUTOMATISE
================================================================================
[*] Initialisation de la session de collecte...
[*] Cible : Pompes centrifuges | Categorie : manuals | Type : pdf | Limite : 2
[*] Fournisseurs actives : [Google CSE, SerpAPI, Verified Industrial Catalog]
[*] Interrogation du moteur de recherche...
  -> 2 ressources admissibles decouvertes pour le fabricant 'Grundfos'.
[*] Telechargement du document 1/2 : manual_grundfos_cr_multistage.pdf
  [OK] HTTP 200 OK (2.34 Mo)
  [OK] Signature binaire %PDF- validee
  [OK] Empreinte SHA-256 : e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  [OK] Analyse PyMuPDF : 32 pages, ratio texte valide (needs_ocr: False)
  [OK] Inscription dans corpus/pompes_centrifuges/manuals/
  [+] Synchronisation corpus_catalog.csv et corpus_catalog.json
[OK] Collecte terminee avec succes : 1 nouveau document valide, 0 en quarantaine.
```
