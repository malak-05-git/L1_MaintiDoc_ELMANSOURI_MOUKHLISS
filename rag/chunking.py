"""
Module de segmentation (chunking) documentaire structure pour MAINTiDOC.
Transforme les pages extraites en passages exploitables pour l'indexation vectorielle.
Garantit la conservation exhaustive de toutes les metadonnees de traçabilite :
chunk_id, document_id, version, page, element_id, equipment_id, famille_equipement,
groupe_acces, type_document, contenu, langue, provenance.
Preserve l'integrite des tableaux d'alarmes et des references techniques.
"""

import os
import json
import re
from typing import List, Dict, Any


def split_text_into_semantic_chunks(text: str, chunk_size: int = 500, chunk_overlap: int = 80) -> List[str]:
    """
    Decoupe un texte en fragments semantiques en respectant les paragraphes,
    les tableaux d'alarmes et les listes techniques sans rupture arbitraire.
    """
    text = text.strip()
    if not text:
        return []
        
    # Si le texte est court ou est un tableau compact, le conserver entier
    if len(text) <= chunk_size:
        return [text]

    # Decoupage par blocs de paragraphes ou sections
    paragraphs = re.split(r'\n{2,}|\n(?=[A-Z0-9\-\.\s]{3,30}:)', text)
    chunks = []
    current_chunk = []
    current_length = 0

    for para in paragraphs:
        para_clean = para.strip()
        if not para_clean:
            continue
            
        para_len = len(para_clean)
        
        # Si un paragraphe est tres volumineux (> chunk_size), le decouper par phrases
        if para_len > chunk_size:
            if current_chunk:
                chunks.append("\n".join(current_chunk))
                current_chunk = []
                current_length = 0
                
            sentences = re.split(r'(?<=[.!?])\s+', para_clean)
            sub_chunk = []
            sub_len = 0
            for sent in sentences:
                if sub_len + len(sent) > chunk_size and sub_chunk:
                    chunks.append(" ".join(sub_chunk))
                    # Appliquer le chevauchement si possible
                    sub_chunk = [sub_chunk[-1]] if len(sub_chunk) > 1 and len(sub_chunk[-1]) < chunk_overlap else []
                    sub_len = sum(len(s) for s in sub_chunk)
                sub_chunk.append(sent)
                sub_len += len(sent)
            if sub_chunk:
                chunks.append(" ".join(sub_chunk))
            continue

        if current_length + para_len > chunk_size and current_chunk:
            chunks.append("\n".join(current_chunk))
            # Conserver le dernier element pour le chevauchement
            if len(current_chunk[-1]) <= chunk_overlap:
                current_chunk = [current_chunk[-1], para_clean]
                current_length = len(current_chunk[0]) + para_len
            else:
                current_chunk = [para_clean]
                current_length = para_len
        else:
            current_chunk.append(para_clean)
            current_length += para_len

    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks


def build_chunks(
    extracted_pages_path: str = None,
    output_chunks_path: str = None,
    chunk_size: int = 500,
    chunk_overlap: int = 80
) -> List[Dict[str, Any]]:
    """
    Construit la liste normalisee de chunks a partir des pages extraites
    et sauvegarde le resultat dans data/processed/chunks.jsonl.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if extracted_pages_path is None:
        extracted_pages_path = os.path.join(base_dir, "data", "extracted", "extracted_pages.json")
    if output_chunks_path is None:
        output_chunks_path = os.path.join(base_dir, "data", "processed", "chunks.jsonl")

    if not os.path.exists(extracted_pages_path):
        raise FileNotFoundError(f"Fichier de pages extraites introuvable : {extracted_pages_path}")

    with open(extracted_pages_path, "r", encoding="utf-8") as f:
        pages = json.load(f)

    all_chunks = []
    chunk_counter = 0

    for page_record in pages:
        doc_id = page_record.get("document_id", "")
        page_num = page_record.get("page", 1)
        text = page_record.get("text", "").strip()
        
        # Si la page est vide (ex: scan non traite par OCR), on cree un chunk d'alerte explicite
        if not text:
            element_id = f"empty_page_{doc_id}_p{page_num}"
            chunk_id = f"{doc_id}_p{page_num}_c001"
            chunk_counter += 1
            chunk = {
                "chunk_id": chunk_id,
                "document_id": doc_id,
                "version": page_record.get("version", "v1.0"),
                "page": page_num,
                "element_id": element_id,
                "equipment_id": page_record.get("equipement_id", ""),
                "famille_equipement": page_record.get("famille_equipement", ""),
                "groupe_acces": page_record.get("groupe_acces", []),
                "type_document": page_record.get("type_document", ""),
                "contenu": f"[Page scanned / image sans texte OCR extrait pour {doc_id} page {page_num}]",
                "char_count": 0,
                "langue": "fr",
                "provenance": "synthetique_interne",
                "source_path": page_record.get("source_path", "")
            }
            all_chunks.append(chunk)
            continue

        raw_chunks = split_text_into_semantic_chunks(text, chunk_size, chunk_overlap)
        for idx, chunk_text in enumerate(raw_chunks):
            chunk_idx_str = f"{idx + 1:03d}"
            chunk_id = f"{doc_id}_p{page_num}_c{chunk_idx_str}"
            element_id = f"sec_{doc_id}_p{page_num}_{idx+1}"
            chunk_counter += 1
            
            chunk = {
                "chunk_id": chunk_id,
                "document_id": doc_id,
                "version": page_record.get("version", "v1.0"),
                "page": page_num,
                "element_id": element_id,
                "equipment_id": page_record.get("equipement_id", ""),
                "famille_equipement": page_record.get("famille_equipement", ""),
                "groupe_acces": page_record.get("groupe_acces", []),
                "type_document": page_record.get("type_document", ""),
                "contenu": chunk_text,
                "char_count": len(chunk_text),
                "langue": "fr",
                "provenance": "synthetique_interne",
                "source_path": page_record.get("source_path", "")
            }
            all_chunks.append(chunk)

    # Sauvegarde en format JSONL
    os.makedirs(os.path.dirname(output_chunks_path), exist_ok=True)
    with open(output_chunks_path, "w", encoding="utf-8") as f:
        for chk in all_chunks:
            f.write(json.dumps(chk, ensure_ascii=False) + "\n")

    return all_chunks


if __name__ == "__main__":
    print("=== SEGMENTATION DES DOCUMENTS (CHUNKING) ===")
    chunks = build_chunks()
    print(f"Total chunks generes : {len(chunks)}")
    if chunks:
        sample = chunks[0]
        print("Exemple de chunk structure :")
        print(f"- ID : {sample['chunk_id']}")
        print(f"- Document : {sample['document_id']} (Page {sample['page']})")
        print(f"- Equipement : {sample['equipment_id']} ({sample['famille_equipement']})")
        print(f"- ACL : {sample['groupe_acces']}")
        print(f"- Extrait ({sample['char_count']} car.) : {sample['contenu'][:120]}...")
