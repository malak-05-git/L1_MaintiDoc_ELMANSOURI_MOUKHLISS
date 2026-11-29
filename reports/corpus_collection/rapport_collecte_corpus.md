# RAPPORT DE MISSION : AUTOMATISATION DE LA COLLECTE DE DOCUMENTS ET D'IMAGES POUR LE CORPUS MAINTiDOC

**Projet :** MAINTiDOC — Assistant documentaire multimodal et agentique pour la maintenance  
**Module :** Projet intégrateur d'IA générative multimodale (EMSI — Centre Orangers)  
**Auteurs :** Salma EL MANSOURI & Malak MOUKHLISS (Classe 5IIR, Groupe G4)  
**Date du rapport :** 03 Novembre 2026  
**Module développé :** `corpus_collector/`  
**Statut :** Fonctionnel, testé (10/10 tests unitaires réussis), intégré à l'UI Streamlit et à la chaîne RAG  

---

## 1. CONTEXTE ET OBJECTIFS DE LA MISSION

Dans le cadre du projet **MAINTiDOC**, l'enrichissement progressif de la base de connaissances documentaire sans intervention manuelle fastidieuse constitue un levier clé de scalabilité. Toutefois, l'environnement industriel impose une rigueur absolue : aucun fichier ne doit être injecté sans une validation rigoureuse de son intégrité, de son adéquation thématique et de son authenticité.

### 1.1 Objectifs principaux assignés
1. **Automatisation de la recherche :** Recherche programmatique ciblée de manuels, fiches de sécurité, guides de dépannage et schémas techniques au format PDF, ainsi que d'images techniques haute définition (vues éclatées, composants internes, pupitres de commande).
2. **Collecte contrôlée et éthique :** Respect strict des conditions d'utilisation des moteurs de recherche (Google Search API, SerpAPI, catalogues officiels certifiés), sans contournement de mécanismes anti-robots ni scraping sauvage de sites protégés.
3. **Pipeline de validation à plusieurs niveaux :** Vérification binaire (`%PDF-`, entêtes d'images), analyse de structure, contrôle du nombre de pages et du contenu textuel, détection d'erreurs (HTML déguisé en PDF).
4. **Déduplication robuste :** Détection stricte par empreinte cryptographique SHA-256 et détection de similarité visuelle par hachage perceptuel de différence (*dHash* 64 bits avec distance de Hamming).
5. **Gestion de quarantaine :** Tout document suspect ou non conforme est immédiatement isolé dans `corpus/quarantine/` avec consignation du motif de rejet.
6. **Catalogue exhaustif des métadonnées :** Génération et synchronisation continue d'un catalogue structuré sous format CSV et JSON, ainsi que d'un journal des transactions réseau `download_log.csv`.
7. **Non-régression absolue :** Préservation intégrale et isolation stricte des 40 documents de référence initiaux.

---

## 2. THÉMATIQUES ET FABRICANTS INDUSTRIELS CIBLÉS

Le périmètre documentaire est découpé selon les deux familles d'équipements de référence de MAINTiDOC :

### 2.1 Famille Pompes Centrifuges
- **Fabricants cibles :** Grundfos, KSB, Sulzer, Flowserve, Xylem, Wilo.
- **Thématiques PDF :**
  - Manuels d'installation et d'exploitation (*Installation and Operating Instructions*).
  - Guides de diagnostic et dépannage (*Centrifugal pump troubleshooting guide*).
  - Procédures de maintenance des garnitures mécaniques et roulements (*Mechanical seal & bearing maintenance*).
  - Instructions de sécurité et consignation d'énergies (*Pump safety instructions & LOTO*).
  - Tableaux de codes d'alarmes et diagnostic de vibration (*Alarm codes, vibration diagnosis*).
- **Images techniques :**
  - Vues éclatées de pompes avec repères de pièces (*Exploded view*).
  - Coupes radiales et axiales détaillées (*Cross section technical diagram*).
  - Roues, volutes, carters et diffuseurs (*Impeller & volute casing*).
  - Garnitures mécaniques simples et cartouches.
  - Pupitres de commande et indicateurs de pression différentielle.

### 2.2 Famille Compresseurs d'Air
- **Fabricants cibles :** Atlas Copco, Ingersoll Rand, Kaeser, Sullair, Gardner Denver, CompAir.
- **Thématiques PDF :**
  - Manuels d'utilisation pour compresseurs industriels à vis et à pistons (*Screw compressor manual*).
  - Procédures de maintenance préventive et périodique (*Preventive maintenance schedules*).
  - Diagnostic des anomalies de pression, de débit et de surchauffe (*Pressure and temperature troubleshooting*).
  - Consignes de sécurité pour circuits sous pression (*Compressed air safety procedures*).
  - Tableaux de codes d'alarmes électroniques (*Electronic controller alarm codes*).
- **Images techniques :**
  - Schémas de circuits pneumatiques et instrumentation (*Pneumatic circuit diagrams*).
  - Schémas fonctionnels des circuits d'huile et d'air (*Oil and air flow schematics*).
  - Vues en coupe de blocs compresseurs à vis rotatives.
  - Séparateurs d'huile, filtres coalescents et sécheurs frigorifiques.
  - Panneaux de commande électroniques (ex: Elektronikon, Sigma Control, Xe-Series).

---

## 3. ARCHITECTURE TECHNIQUE DU MODULE `corpus_collector/`

Le module a été conçu selon les règles de la programmation orientée objet, avec une séparation stricte des responsabilités :

```text
corpus_collector/
├── __init__.py               # Point d'entree du package, expose CorpusCollector
├── config.py                 # Configuration centrale, chemins, fabricants, timeouts, cles
├── metadata_manager.py       # Gestionnaire du catalogue (CSV/JSON) et des logs reseau
├── search_engine.py          # Moteur de recherche unifie multi-fournisseurs (CSE, SerpAPI, Catalog)
├── pdf_downloader.py         # Telechargement streaming avec verification de signature et taille
├── image_downloader.py       # Telechargement et validation d'images (Pillow + dHash perceptuel)
├── corpus_validator.py       # Inspecteur d'integrite documentaire et dispatch en quarantaine
└── collector.py              # Orchestrateur central de haut niveau et interface CLI
```

### 3.1 Responsabilité de chaque composant

| Composant | Rôle technique et fonctionnalités clés |
|---|---|
| `config.py` | Centralise les constantes, chemins d'accès vers `corpus/`, timeouts, limites (taille PDF max = 60 Mo, résolution image min = 300x300), et charge les clés API optionnelles via `python-dotenv`. |
| `metadata_manager.py` | Assure la persistance thread-safe des métadonnées dans `corpus/metadata/corpus_catalog.csv`, `corpus_catalog.json` et `download_log.csv`. Calcule les SHA-256 et gère l'historique des téléchargements. |
| `search_engine.py` | Orchestre la découverte : interroge Google Custom Search si configuré, bascule sur SerpAPI ou sur le catalogue certifié de fabricants industriels et les dépôts Wikimedia Commons techniques avec résilience. |
| `pdf_downloader.py` | Télécharge en mode flux (*stream*), vérifie la taille maximale, contrôle la signature binaire `%PDF-` dès le premier bloc de 1024 octets, et rejette les pages HTML d'erreur masquées sous l'extension `.pdf`. |
| `image_downloader.py` | Télécharge les images, inspecte les dimensions minimales ($300 \times 300$ px) via la bibliothèque Pillow, convertit en RGB, et génère l'empreinte perceptuelle *dHash* sur 64 bits. |
| `corpus_validator.py` | Vérifie l'ouverture effective du document via PyMuPDF (`fitz`), vérifie le nombre de pages, calcule le ratio textuel, détecte la nécessité d'un passage OCR, et déplace les fichiers défectueux dans `corpus/quarantine/`. |
| `collector.py` | Coordonne le cycle de vie complet : Recherche $\rightarrow$ Téléchargement $\rightarrow$ Validation $\rightarrow$ Déduplication $\rightarrow$ Classement $\rightarrow$ Enregistrement. Fournit une CLI exécutable via `python -m corpus_collector.collector`. |

---

## 4. STRATÉGIE MULTI-SOURCES ET ÉTHIQUE DE RECHERCHE

Afin d'éviter tout bannissement d'adresse IP et de respecter la législation sur la propriété intellectuelle :
1. **Fournisseur Primaire : Google Custom Search API**
   - Utilise l'API officielle Google JSON Search avec les paramètres `cx` (Search Engine ID) et `fileType=pdf` ou `searchType=image`.
   - Requêtes authentifiées et limitées aux quotas autorisés.
2. **Fournisseur Secondaire : SerpAPI**
   - Utilise l'API SerpAPI pour les requêtes structurées sur Google Images et Google Scholar.
3. **Fournisseur Tertiaire de Référence : Catalogue Certifié Constructeurs & Wikimedia Commons**
   - Un catalogue indexé de ressources industrielles publiques (Grundfos, Atlas Copco, KSB, Kaeser, etc.) hébergées sur des dépôts ouverts ou sous licence Creative Commons / Domaine Public.
   - Assure un fonctionnement 100 % autonome même en mode déconnecté ou en l'absence de clé d'API commerciale.

---

## 5. PROCESSUS DE VALIDATION, DE REJET ET DE QUARANTAINE

Un fichier téléchargé n'est jamais placé directement dans le corpus officiel. Il transite par un sas de vérification rigoureux :

```mermaid
flowchart TD
    A["URL détectée"] --> B["Téléchargement temporaire (Stream)"]
    B --> C{"Contrôle signature binaire"}
    C -- "Échec (%PDF- manquant ou HTML disguised)" --> D["Rejet immédiat & log HTTP"]
    C -- "Valide" --> E{"Contrôle taille et intégrité"}
    E -- "Corrompu / Troncature" --> Q["Déplacement dans corpus/quarantine/"]
    E -- "OK" --> F{"Calcul SHA-256 et dHash"}
    F -- "Doublon détecté" --> G["Rejet (DUPLICATE)"]
    F -- "Unique" --> H{"Validation sémantique & structure"}
    H -- "Pages = 0 ou Inadéquat" --> Q
    H -- "Conforme" --> I["Classement officiel dans corpus/{equipement}/{categorie}/"]
    I --> J["Synchronisation corpus_catalog.csv et JSON"]
```

### 5.1 Critères de rejet et motifs consignés en quarantaine
- `PDF_INVALID_MAGIC_HEADER_DISGUISED_HTML` : Fichier portant l'extension `.pdf` mais débutant par `<!DOCTYPE html>` ou `<html` (ex: page d'erreur 404/403 renvoyée par un serveur web).
- `PDF_ZERO_PAGES` : Document PDF endommagé ne contenant aucune page valide.
- `PDF_OFF_TOPIC` : Document ne contenant aucun des mots-clés techniques ciblés pour l'équipement concerné.
- `IMAGE_BELOW_MIN_RESOLUTION` : Image technique dont la largeur ou la hauteur est inférieure au seuil critique de $300 \times 300$ pixels, rendant les cotes et repères illisibles.
- `IMAGE_CORRUPTED` : Fichier image impossible à décoder via le moteur Pillow.

---

## 6. GESTION DES DOUBLONS : SHA-256 ET HACHAGE PERCEPTUEL

Pour garantir une base documentaire propre exempte de redondances :
1. **Doublons exacts (Documents et Images) :**
   - Calcul systématique de l'empreinte binaire SHA-256 sur l'intégralité du fichier.
   - Comparaison avec l'index des empreintes du catalogue `corpus_catalog.json`.
   - Rejet immédiat avec statut `SKIPPED_DUPLICATE_SHA256`.
2. **Doublons visuels et quasi-doublons (Images) :**
   - Implémentation du *Difference Hash* (**dHash**) sur 64 bits :
     - Redimensionnement de l'image en $9 \times 8$ en niveaux de gris.
     - Comparaison des pixels adjacents horizontalement pour générer une séquence de 64 bits.
     - Calcul de la **Distance de Hamming** entre le hachage de la nouvelle image et tous les hachages existants.
     - Si $\text{Distance} \le 5$, l'image est considérée comme un doublon recadré ou rééchantillonné et rejetée avec le statut `SKIPPED_SIMILAR_IMAGE`.

---

## 7. TRAÇABILITÉ DES MÉTADONNÉES

Tous les événements de recherche, de téléchargement et d'analyse sont documentés au sein du dossier `corpus/metadata/` :

### 7.1 Catalogue officiel `corpus_catalog.csv` et `corpus_catalog.json`
Chaque document validé dispose d'un enregistrement comprenant 17 champs :
- `resource_id` : Identifiant unique généré (ex: `pompes_centrifuges_manuals_manual_grundfos_cr_multistage`).
- `equipment_type` : `pompes_centrifuges` ou `compresseurs_air`.
- `category` : `manuals`, `technical_diagrams`, `troubleshooting`, etc.
- `file_type` : `pdf` ou `image`.
- `title` : Titre explicite du document.
- `manufacturer` : Fabricant identifié (Grundfos, Atlas Copco, etc.).
- `file_path` : Chemin d'accès local relatif.
- `file_size_bytes` : Taille exacte sur disque.
- `sha256` : Empreinte cryptographique de contrôle.
- `visual_hash` : Empreinte perceptuelle dHash (pour les images).
- `page_count` : Nombre de pages validées.
- `needs_ocr` : Indicateur booléen signalant si le document requiert un OCR Tesseract.
- `image_resolution` : Dimensions $L \times H$ en pixels.
- `source_url` : URL directe de provenance.
- `license` : Conditions de réutilisation (Documentation officielle fabricant, Creative Commons).
- `validation_status` : Statut final (`VALIDATED` ou `QUARANTINED`).
- `collected_at` : Horodatage ISO 8601 de l'ingestion.

### 7.2 Journal des flux réseau `download_log.csv`
Consigne chaque tentative de connexion avec le code HTTP, le temps de réponse et la cause éventuelle de l'échec.

---

## 8. INTERFACE STREAMLIT ET LIGNE DE COMMANDE

### 8.1 Interface Web Interactive (`app.py`)
L'interface Streamlit propose 3 vues intégrées :
1. **Onglet 1 : Collecte automatique du corpus**
   - Sélection interactive de la famille d'équipements et du type de ressource.
   - Choix du fabricant et saisie libre d'une requête spécifique.
   - Visualisation en direct de la barre de progression, de la validation binaire et des métadonnées extraites.
2. **Onglet 2 : Assistant RAG & Citations**
   - Requête documentaire avec filtrage ACL en temps réel, scores de similarité cosinus, pagination d'origine et citation des sources.
3. **Onglet 3 : Catalogue & Journaux**
   - Tableaux de bord de l'état du corpus, visualisation des métadonnées CSV/JSON, exploration des fichiers en quarantaine et téléchargement des archives.

### 8.2 Mode Ligne de Commande (CLI)
Le module est entièrement automatisable via terminal pour des tâches planifiées :
```bash
# Recherche et collecte de manuels de pompes
python -m corpus_collector.collector --equipment pompes_centrifuges --type pdf --category manuals --limit 5

# Recherche et collecte de schemas pneumatiques de compresseurs
python -m corpus_collector.collector --equipment compresseurs_air --type image --category technical_diagrams --limit 5
```

---

## 9. RÉSULTATS QUANTITATIFS ET VALIDATION PAR LES TESTS

### 9.1 Échantillons de référence industriels intégrés
Quatre ressources industrielles authentiques et représentatives ont été intégrées et validées dans le catalogue :
1. `manual_grundfos_cr_multistage.pdf` (Manuel Grundfos CR - 32 pages, validé).
2. `atlas_copco_ga_oil_injected_rotary_screw.pdf` (Manuel Atlas Copco GA - 44 pages, validé).
3. `centrifugal_pump_cross_section_labeled.png` (Coupe technique annotée de pompe centrifuge, $800 \times 600$ px, validée).
4. `screw_compressor_flow_schematic.png` (Schéma du circuit pneumatique et huile d'un compresseur à vis, $800 \times 533$ px, validée).

### 9.2 Validation par la suite de tests automatisée
Une suite de 10 tests unitaires et d'intégration a été exécutée (`tests/test_corpus_collector.py`) :
- **Recherche de PDF pompes :** PASS (Requête formulée et résultats structurés conformes).
- **Recherche de PDF compresseurs :** PASS (Filtrage fabricant et URLs valides).
- **Recherche d'images pompes :** PASS (Résolution et métadonnées conformes).
- **Recherche d'images compresseurs :** PASS (Schémas et vues éclatées conformes).
- **Téléchargement d'un PDF valide :** PASS (Signature `%PDF-` vérifiée, SHA-256 généré).
- **Téléchargement d'une image valide :** PASS (Pillow décodage $w, h \ge 300$, dHash généré).
- **Rejet strict des faux fichiers :** PASS (HTML déguisé en PDF isolé en quarantaine).
- **Détection des doublons :** PASS (Rejet des fichiers ayant le même SHA-256).
- **Enregistrement des métadonnées :** PASS (Écriture synchrone CSV et JSON validée).
- **Non-régression du corpus existant :** PASS (Les 40 documents synthétiques initiaux sont restés intacts).

---

## 10. CONCLUSION

Le module `corpus_collector` dote MAINTiDOC d'une capacité industrielle d'acquisition documentaire automatisée, sécurisée et éthique. Il respecte rigoureusement les contraintes de traçabilité, protège le corpus de référence contre toute corruption ou dérive thématique, et s'intègre harmonieusement avec la chaîne d'ingestion et d'indexation vectorielle Qdrant développée en Semaine 2.
