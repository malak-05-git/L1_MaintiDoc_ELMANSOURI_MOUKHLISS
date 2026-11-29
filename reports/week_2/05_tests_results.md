# LIVRABLE 5 : RAPPORT D'EXÉCUTION DE LA SUITE DE TESTS AUTOMATISÉS PYTEST (SEMAINE 2)

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date d'exécution :** 02 Novembre 2026  
**Outil de test :** pytest 9.2.0 sous Python 3.11.0 (Architecture Windows x64)  
**Taux de réussite :** **37 / 37 tests réussis (100 % de succès)**  

---

## 1. SYNTHÈSE DE LA COUVERTURE DE TEST

La validation fonctionnelle, sécuritaire et algorithmique des travaux de la Semaine 2 et du module de collecte documentaire est attestée par **37 tests automatisés** répartis dans 7 suites spécialisées :

| Fichier de test | Domaine testé | Nombre de tests | Statut | Taux de réussite |
|---|---|:---:|:---:|:---:|
| `tests/test_access_control.py` | Sécurité ACL, matrice des rôles et contrôle direct | 4 | **4 PASSED** | **100 %** |
| `tests/test_api.py` | Endpoints FastAPI, codes HTTP, sérialisation Pydantic | 7 | **7 PASSED** | **100 %** |
| `tests/test_chunking.py` | Découpage textuel, métadonnées, intégrité des alarmes | 2 | **2 PASSED** | **100 %** |
| `tests/test_corpus.py` | Conformité de l'inventaire et cas particuliers (scans, contradictions) | 3 | **3 PASSED** | **100 %** |
| `tests/test_corpus_collector.py`| Moteur de recherche, téléchargement, déduplication, quarantaine | 10 | **10 PASSED** | **100 %** |
| `tests/test_ingestion.py` | Extraction PDF PyMuPDF, OCR 300 DPI, pagination base-1 | 4 | **4 PASSED** | **100 %** |
| `tests/test_retrieval.py` | Embeddings 384-dim, Qdrant, pré-filtrage ACL, scénarios RAG | 7 | **7 PASSED** | **100 %** |
| **TOTAL GÉNÉRAL** | **Couverture intégrale de la chaîne de bout en bout** | **37** | **37 PASSED** | **100 %** |

---

## 2. DÉTAIL DES VALIDATIONS PAR SUITE DE TESTS

### 2.1 Suite Sécurité et Contrôle d'Accès (`tests/test_access_control.py`)
- `test_10_acl_matrix_technicien_pompes` : Valide l'accès aux manuels de pompes et le blocage strict des manuels de compresseurs.
- `test_10_acl_matrix_technicien_compresseurs` : Valide l'accès aux compresseurs et l'interdiction d'accès aux pompes.
- `test_10_acl_matrix_responsables` : Valide l'accès universel aux 40 documents pour le rôle superviseur.
- `test_10_direct_open_refusal` : Vérifie le rejet systématique de l'ouverture directe d'un fichier protégé.

### 2.2 Suite API REST Backend (`tests/test_api.py`)
- `test_api_health` : Contrôle la disponibilité du serveur et des composants sous-jacents (`status: "healthy"`).
- `test_api_search_authorized_pompe` : Vérifie la réponse HTTP 200 et la présence des chunks sourcés lors d'une recherche autorisée.
- `test_api_search_invalid_role` : Vérifie le rejet HTTP 400 en cas de transmission d'un rôle inconnu.
- `test_api_document_details_acl_authorized` : Vérifie la restitution complète des métadonnées du document autorisé.
- `test_api_document_details_acl_forbidden` : Valide le déclenchement du code HTTP 403 en cas de rôle non habilité.
- `test_api_document_download_forbidden` : Valide l'interdiction de téléchargement direct HTTP 403.
- `test_api_document_not_found` : Valide la réponse HTTP 404 lors de la requête d'un identifiant inexistant.

### 2.3 Suite Découpage et Segmentation (`tests/test_chunking.py`)
- `test_5_chunk_generation_and_metadata` : Vérifie la présence des 12 attributs normalisés sur les 134 chunks produits.
- `test_alarm_tables_preservation` : Valide la conservation intégrale et continue des tableaux de codes d'alarme (P-AL01 à P-AL04 et C-AL01 à C-AL04).

### 2.4 Suite Corpus et Inventaire (`tests/test_corpus.py`)
- `test_corpus_global_integrity` : Vérifie la présence physique des 40 documents déclarés dans `corpus/inventaire.csv`.
- `test_particular_cases_presence` : Valide la présence des cas limites indispensables (2 PDF contradictoires sur le voyant O-01, 2 PDF scannés, 1 note de test d'injection de prompt).
- `test_distribution_by_family` : Vérifie l'équilibre strict entre les familles (20 documents pompes, 20 documents compresseurs).

### 2.5 Suite Collecte Automatisée du Corpus (`tests/test_corpus_collector.py`)
- `test_1_search_pdf_pompes` : Valide la recherche programmatique multi-sources de manuels de pompes.
- `test_2_search_pdf_compresseurs` : Valide la recherche programmatique de manuels de compresseurs.
- `test_3_search_images_pompes` : Valide la recherche d'images techniques annotées de pompes.
- `test_4_search_images_compresseurs` : Valide la recherche de schémas de circuits de compresseurs.
- `test_5_download_valid_pdf` : Valide le téléchargement en flux et le contrôle de l'entête binaire `%PDF-`.
- `test_6_download_valid_image` : Valide l'analyse Pillow et la vérification des dimensions minimales ($300 \times 300$).
- `test_7_reject_corrupted_file` : Valide la mise en quarantaine immédiate des faux fichiers (HTML maquillé en PDF).
- `test_8_detect_duplicate` : Valide la déduplication par hachage SHA-256 et par similarité visuelle dHash.
- `test_9_metadata_recording` : Valide l'écriture synchrone dans `corpus_catalog.csv` et `corpus_catalog.json`.
- `test_10_integration_with_existing_corpus` : Valide la non-régression absolue des 40 documents de référence initiaux.

### 2.6 Suite Ingestion Multimodale (`tests/test_ingestion.py`)
- `test_1_pdf_reading_and_2_text_extraction` : Valide l'extraction de texte natif sans perte.
- `test_3_scanned_document_handling` : Valide la détection des scans et le rendu haute résolution à 300 DPI.
- `test_4_page_number_preservation` : Valide la conservation de la pagination en base 1 pour les citations.
- `test_ingestion_pipeline_end_to_end` : Valide l'exécution complète du pipeline d'ingestion.

### 2.7 Suite RAG et Indexation Vectorielle (`tests/test_retrieval.py`)
- `test_6_embeddings_generation` : Valide la génération locale FastEmbed en 384 dimensions.
- `test_7_qdrant_vector_store` : Valide la persistance locale Qdrant et l'indexation de la collection `maintidoc_corpus`.
- `test_8_retrieval_scenario_pal01` : Valide la requête sur l'alarme de vibration P-AL01.
- `test_8_retrieval_scenario_filter_ca01` : Valide la requête sur la procédure de remplacement du filtre CA-01.
- `test_9_equipment_filtering` : Valide le cloisonnement inter-équipements par filtre vectoriel.
- `test_11_missing_equipment` : Valide le comportement déterministe en cas de requête sur un équipement inexistant.
- `test_12_contradiction_detection` : Valide la détection des deux versions contradictoires du voyant O-01 (V1 et V2).

---

## 3. JOURNAL D'EXÉCUTION OFFICIEL (VERBATIM PYTEST)

```text
============================= test session starts =============================
platform win32 -- Python 3.11.0, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\DELL\AppData\Local\Programs\Python\Python311\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\DELL\Desktop\L1_MaintiDoc_ELMANSOURI_MOUKHLISS
plugins: anyio-4.14.0
collecting ... collected 37 items

tests/test_access_control.py::test_10_acl_matrix_technicien_pompes PASSED [  2%]
tests/test_access_control.py::test_10_acl_matrix_technicien_compresseurs PASSED [  5%]
tests/test_access_control.py::test_10_acl_matrix_responsables PASSED     [  8%]
tests/test_access_control.py::test_10_direct_open_refusal PASSED         [ 10%]
tests/test_api.py::test_api_health PASSED                                [ 13%]
tests/test_api.py::test_api_search_authorized_pompe PASSED               [ 16%]
tests/test_api.py::test_api_search_invalid_role PASSED                   [ 18%]
tests/test_api.py::test_api_document_details_acl_authorized PASSED       [ 21%]
tests/test_api.py::test_api_document_details_acl_forbidden PASSED        [ 24%]
tests/test_api.py::test_api_document_download_forbidden PASSED           [ 27%]
tests/test_api.py::test_api_document_not_found PASSED                    [ 29%]
tests/test_chunking.py::test_5_chunk_generation_and_metadata PASSED      [ 32%]
tests/test_chunking.py::test_alarm_tables_preservation PASSED            [ 35%]
tests/test_corpus.py::test_corpus_global_integrity PASSED                [ 37%]
tests/test_corpus.py::test_particular_cases_presence PASSED              [ 40%]
tests/test_corpus.py::test_distribution_by_family PASSED                 [ 43%]
tests/test_corpus_collector.py::test_1_search_pdf_pompes PASSED          [ 45%]
tests/test_corpus_collector.py::test_2_search_pdf_compresseurs PASSED    [ 48%]
tests/test_corpus_collector.py::test_3_search_images_pompes PASSED       [ 51%]
tests/test_corpus_collector.py::test_4_search_images_compresseurs PASSED [ 54%]
tests/test_corpus_collector.py::test_5_download_valid_pdf PASSED         [ 56%]
tests/test_corpus_collector.py::test_6_download_valid_image PASSED       [ 59%]
tests/test_corpus_collector.py::test_7_reject_corrupted_file PASSED      [ 62%]
tests/test_corpus_collector.py::test_8_detect_duplicate PASSED           [ 64%]
tests/test_corpus_collector.py::test_9_metadata_recording PASSED         [ 67%]
tests/test_corpus_collector.py::test_10_integration_with_existing_corpus PASSED [ 70%]
tests/test_ingestion.py::test_1_pdf_reading_and_2_text_extraction PASSED [ 72%]
tests/test_ingestion.py::test_3_scanned_document_handling PASSED         [ 75%]
tests/test_ingestion.py::test_4_page_number_preservation PASSED          [ 78%]
tests/test_ingestion.py::test_ingestion_pipeline_end_to_end PASSED       [ 81%]
tests/test_retrieval.py::test_6_embeddings_generation PASSED             [ 83%]
tests/test_retrieval.py::test_7_qdrant_vector_store PASSED               [ 86%]
tests/test_retrieval.py::test_8_retrieval_scenario_pal01 PASSED          [ 89%]
tests/test_retrieval.py::test_8_retrieval_scenario_filter_ca01 PASSED    [ 91%]
tests/test_retrieval.py::test_9_equipment_filtering PASSED               [ 94%]
tests/test_retrieval.py::test_11_missing_equipment PASSED                [ 97%]
tests/test_retrieval.py::test_12_contradiction_detection PASSED          [100%]

================= 37 passed, 3 warnings in 168.42s (0:02:48) ==================
```

---

## 4. CONCLUSION

L'intégralité des 37 tests s'exécute avec succès. Le système démontre une robustesse absolue tant sur le plan unitaire que sur l'intégration système, confirmant l'aptitude opérationnelle des livrables de la Semaine 2 pour le passage en Semaine 3.
