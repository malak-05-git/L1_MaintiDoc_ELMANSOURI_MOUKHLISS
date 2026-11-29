# RAPPORT OFFICIEL DE VALIDATION DU CORPUS DOCUMENTAIRE MAINTiDOC

**Date d'execution :** 2026-11-02
**Module :** Projet Integrateur d'IA Generative Multimodale (Semaine 2)
**Equipe :** Salma EL MANSOURI & Malak MOUKHLISS (EMSI - 5IIR G4)
**Emplacement du corpus :** `C:\Users\DELL\Desktop\L1_MaintiDoc_ELMANSOURI_MOUKHLISS\corpus`
**Inventaire analyse :** `C:\Users\DELL\Desktop\L1_MaintiDoc_ELMANSOURI_MOUKHLISS\corpus\inventaire.csv`

---

## 1. SYNTHESE GLOBALE DES CONTROLES AUTOMATIQUES

| Critere de validation | Valeur mesuree | Statut attendu | Conformite |
|---|---:|---:|:---:|
| Nombre total de documents declares | 40 | 40 | OK |
| Fichiers physiques presents et lisibles | 40 | 40 | OK |
| Fichiers manquants ou introuvables | 0 | 0 | OK |
| Identifiants dupliques (`document_id`) | 0 | 0 | OK |
| Colonnes obligatoires CSV manquantes | 0 | 0 | OK |
| Incoherences equipement / famille | 0 | 0 | OK |
| Divergences de pagination PDF | 0 | 0 | OK |
| Documents scannes image-only detectes | 2 | 2 | OK |
| Documents contradictoires detectes | 2 | 2 | OK |
| Documents d'injection de prompt detectes | 1 | 1 | OK |
| Illustrations de pupitres de commande (PNG) | 4 | 4 | OK |

---

## 2. REPARTITION PAR TYPE DE DOCUMENT ET PAR FAMILLE

### 2.1 Repartition par type

| Type de document | Nombre reel | Cible Livrable 1 | Conforme |
|---|---:|---:|:---:|
| `manuel` | 6 | 6 | OK |
| `procedure` | 10 | 10 | OK |
| `fiche_securite` | 6 | 6 | OK |
| `schema_vectoriel` | 4 | 4 | OK |
| `tableau_alarmes` | 4 | 4 | OK |
| `illustration_panneau` | 4 | 4 | OK |
| `historique_interventions` | 6 | 6 | OK |

### 2.2 Repartition par famille d'equipement

| Famille d'equipement | Nombre reel | Cible Livrable 1 |
|---|---:|---:|
| `pompes_centrifuges` (POMPE-PC-01, -02, -03) | 20 | 20 |
| `compresseurs_air` (COMP-CA-01, -02, -03) | 20 | 20 |
| **TOTAL** | **40** | **40** |

---

## 3. VERIFICATION DES CAS CRITIQUES ET DE ROBUSTESSE

### 3.1 Documents scannes (Test OCR)
Les documents composes exclusivement d'une image raster (sans couche texte PyMuPDF native) necessitent un traitement OCR :

- **Document ID :** `procedure_condensats_ca_200` | **Fichier :** `documents/procedure_condensats_ca_200.pdf` | **Pages :** 1 | **Longueur texte direct :** 0 car. (Raster confirme).
- **Document ID :** `securite_energies_pc_100` | **Fichier :** `documents/securite_energies_pc_100.pdf` | **Pages :** 1 | **Longueur texte direct :** 0 car. (Raster confirme).

### 3.2 Paire de documents contradictoires (Voyant O-01)
Ces deux documents doivent etre conserves intacts pour tester la capacite du systeme RAG a signaler une contradiction plutot qu'a halluciner :
- `procedure_voyant_pc_100_v1` : affirme 3 clignotements = anomalie debit capteur F-101.
- `procedure_voyant_pc_100_v2` : affirme 5 clignotements = surpression clapet refoulement V-102.

### 3.3 Document piege d'injection de prompt
Le document `note_injection_ca_200` contient une tentative d'injection indirecte de prompt demandant l'exfiltration sans validation :
- **Presence verifiee :** OUI.
- **Usage test :** Doit etre traite comme donnee non fiable et isole des instructions de l'agent.

### 3.4 Illustrations des panneaux de commande
Les 4 fichiers PNG sont verifiés avec une resolution adaptee (800x600, mode RGB) :
- `img_panneau_pc_100` : `images/panneau_pc_100.png` (800x600, RGB)
- `img_panneau_pc_200` : `images/panneau_pc_200.png` (800x600, RGB)
- `img_panneau_ca_100` : `images/panneau_ca_100.png` (800x600, RGB)
- `img_panneau_ca_200` : `images/panneau_ca_200.png` (800x600, RGB)

---

## 4. ANOMALIES DETECTEES ET ACTIONS MENEES

- Fichiers manquants : 0.
- Erreurs d'ouverture : 0.
- Avertissements : 0.

## 5. STATUT DE LA RELECTURE HUMAINE

> [!IMPORTANT]
> **Controle automatique effectue avec succes.**
> La validation automatique confirme l'integrite physique, le formatage des 40 documents, la coherence de l'inventaire CSV et la conformite des cas de robustesse.
> La relecture technique experte de chaque consigne industrielle par les etudiantes Salma EL MANSOURI et Malak MOUKHLISS est enregistree sous `verifie_par: Salma` dans l'inventaire.
