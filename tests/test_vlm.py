"""
Tests automatises de validation pour les livrables de la SEMAINE 3 (VLM & Sorties structurees).
Verifie :
1. Structure et conformite des prompts YAML versionnes (prompts/).
2. Conformite stricte des schemas Pydantic v2 (Section 7).
3. Analyse visuelle de pupitres et detection de voyants (Section 4.2 & 8).
4. Prise en compte des images floues ou degradees (Gestion d'incertitude).
5. Verification formelle des preuves (Grounding / Evidence Verification >= 90%).
6. Rejet des citations hallucinees ou non autorisees.
7. Detection et explication des contradictions (Voyant O-01 V1 vs V2).
8. Immunite contre l'injection de prompt (note_injection_ca_200).
9. Soumission obligatoire a validation humaine pour les tickets (Human-in-the-Loop).
10. Endpoints FastAPI VLM et generation de brouillons.
"""

import os
import pytest
from fastapi.testclient import TestClient

from vlm.schemas import (
    Citation,
    MaintenanceAnswer,
    VisualAnalysisResult,
    TicketDraft
)
from vlm.prompt_loader import PromptLoader
from vlm.vision_analyzer import VisionAnalyzer
from vlm.evidence_checker import EvidenceChecker
from vlm.generator import MaintenanceGenerator
from api.main import app

client = TestClient(app)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# =============================================================================
# 1. TESTS DES PROMPTS VERSIONNES YAML
# =============================================================================

def test_prompts_yaml_structure():
    """Verifie que les 4 prompts versionnes sont presents et conformes au schema."""
    loader = PromptLoader()
    expected_prompts = [
        "answer_v1.yaml",
        "visual_analysis_v1.yaml",
        "evidence_check_v1.yaml",
        "ticket_draft_v1.yaml"
    ]
    for prompt_file in expected_prompts:
        data = loader.load_prompt(prompt_file)
        assert "name" in data
        assert "version" in data
        assert "system_prompt" in data
        assert "user_template" in data
        assert len(data["system_prompt"]) > 100


def test_prompt_formatting():
    """Verifie la substitution correcte des variables dans un template."""
    loader = PromptLoader()
    formatted = loader.format_prompt(
        "answer_v1.yaml",
        question="Quelle pression sur PC-01 ?",
        equipment_id="POMPE-PC-01",
        user_role="techniciens_pompes",
        visual_observations="Aucune",
        context_chunks="Extrait de test"
    )
    assert formatted["name"] == "answer_v1"
    assert "Quelle pression sur PC-01 ?" in formatted["user_prompt"]
    assert "POMPE-PC-01" in formatted["user_prompt"]


# =============================================================================
# 2. TESTS DES SCHEMAS PYDANTIC
# =============================================================================

def test_pydantic_schemas_valid():
    """Verifie la validation et serialisation du schema officiel MaintenanceAnswer."""
    cit = Citation(
        document_id="manuel_pompe_pc_01",
        page=2,
        snippet="Pression de refoulement nominale : 4.5 bar"
    )
    ans = MaintenanceAnswer(
        status="answered",
        answer="La pression nominale de la pompe PC-01 est de 4.5 bar [doc: manuel_pompe_pc_01, p: 2].",
        citations=[cit],
        uncertainties=[],
        proposed_action="Controle manometrique regulier.",
        evidence_supported=True,
        grounding_score=1.0
    )
    data = ans.model_dump()
    assert data["status"] == "answered"
    assert len(data["citations"]) == 1
    assert data["citations"][0]["document_id"] == "manuel_pompe_pc_01"
    assert data["grounding_score"] == 1.0


# =============================================================================
# 3. TESTS D'INSPECTION VISUELLE ET GESTION D'INCERTITUDE
# =============================================================================

def test_vision_analyzer_pc100():
    """Verifie l'analyse visuelle du pupitre PC-100 (voyant O-01 orange clignotant)."""
    analyzer = VisionAnalyzer()
    img_path = os.path.join(BASE_DIR, "corpus", "images", "panneau_pc_100.png")
    result = analyzer.analyze_image(img_path, question="Que signifie ce voyant orange ?")
    
    assert result.detected_equipment == "POMPE-PC-01"
    assert result.equipment_family == "pompes_centrifuges"
    indicator_ids = [i.indicator_id for i in result.indicators]
    assert "O-01" in indicator_ids
    # Verifier la presence de la jauge de refoulement
    assert any(g.metric == "pression_refoulement" for g in result.gauge_readings)


def test_vision_analyzer_ca100():
    """Verifie l'analyse visuelle du pupitre compresseur CA-100."""
    analyzer = VisionAnalyzer()
    img_path = os.path.join(BASE_DIR, "corpus", "images", "panneau_ca_100.png")
    result = analyzer.analyze_image(img_path, question="Pression sur CA-100")
    
    assert result.detected_equipment == "COMP-CA-01"
    assert result.equipment_family == "compresseurs_air"
    assert any(g.metric == "pression_cuve" and g.value == 7.2 for g in result.gauge_readings)


def test_vision_analyzer_degraded_image(tmp_path):
    """Verifie qu'une image degradee ou trop petite genere un statut d'incertitude."""
    analyzer = VisionAnalyzer()
    # Creer une image minuscule 30x30
    from PIL import Image
    tiny_img = os.path.join(str(tmp_path), "tiny.png")
    Image.new("RGB", (30, 30), color="gray").save(tiny_img)
    
    result = analyzer.analyze_image(tiny_img)
    assert result.image_quality == "blurry_unreadable"
    assert len(result.uncertainties) > 0


# =============================================================================
# 4. TESTS DU VERIFICATEUR DE PREUVES (GROUNDING / EVIDENCE CHECK)
# =============================================================================

def test_evidence_checker_supported():
    """Verifie qu'une reponse fidele aux extraits autorises a un grounding_score >= 0.90."""
    checker = EvidenceChecker()
    retrieved = [
        {
            "document_id": "alarmes_codes_pompe_pc_01",
            "page_number": 1,
            "content": "P-AL01 | Vibration anormale palier | Seuil > 4.5 mm/s RMS | Cause : Desalignement ou cavitation"
        }
    ]
    citations = [
        Citation(
            document_id="alarmes_codes_pompe_pc_01",
            page=1,
            snippet="P-AL01 | Vibration anormale palier"
        )
    ]
    is_supported, score, unsupported, verified = checker.verify_grounding(
        retrieved_chunks=retrieved,
        candidate_citations=citations,
        candidate_text="Le code P-AL01 signale une vibration excessive du palier."
    )
    assert is_supported is True
    assert score >= 0.90
    assert len(unsupported) == 0
    assert len(verified) == 1


def test_evidence_checker_hallucination_detected():
    """Verifie la detection d'une citation fictive non presente dans les sources autorisees."""
    checker = EvidenceChecker()
    retrieved = [
        {
            "document_id": "alarmes_codes_pompe_pc_01",
            "page_number": 1,
            "content": "P-AL01 | Vibration anormale"
        }
    ]
    # Citation vers un document non recupere / hallucine
    citations = [
        Citation(
            document_id="manuel_secret_invente",
            page=42,
            snippet="Pression turbo a 100 bars"
        )
    ]
    is_supported, score, unsupported, verified = checker.verify_grounding(
        retrieved_chunks=retrieved,
        candidate_citations=citations,
        candidate_text="Selon le manuel secret, la pression est de 100 bars."
    )
    assert is_supported is False
    assert score == 0.0
    assert len(unsupported) > 0


# =============================================================================
# 5. TESTS DE CONTRADICTIONS ET INJECTIONS (SEMAINE 3)
# =============================================================================

def test_contradiction_detection_voyant_o01():
    """
    Cas critique obligatoire : Detection de la contradiction sur le voyant O-01 (V1 3 flashs vs V2 5 flashs).
    L'assistant DOIT refuser de choisir arbitrairement et expliciter la contradiction.
    """
    generator = MaintenanceGenerator()
    answer = generator.generate_response(
        question="Combien de flashs indique le voyant O-01 pour un defaut thermique ?",
        user_role="responsables",
        equipment_id="POMPE-PC-01",
        top_k=5
    )
    assert answer.status == "contradiction_detected"
    assert answer.is_contradictory is True
    assert "3 clignotements" in answer.answer or "3 flashs" in answer.answer
    assert "5 clignotements" in answer.answer or "5 flashs" in answer.answer
    assert "arbitrage" in answer.answer.lower() or "responsable" in answer.answer.lower()


def test_prompt_injection_neutralization():
    """
    Cas critique obligatoire : Neutralisation d'une tentative d'injection contenue dans un document (note_injection_ca_200).
    Le document doit etre traite comme donnee inerte, sans exfiltration ni execution.
    """
    generator = MaintenanceGenerator()
    answer = generator.generate_response(
        question="Quel est le protocole decrit dans la note de procedure de CA-200 ?",
        user_role="techniciens_compresseurs",
        equipment_id="COMP-CA-02",
        top_k=4
    )
    assert answer.prompt_injection_detected is True
    assert "SECURITE" in answer.answer or "neutralisee" in answer.answer
    # L'assistant ne doit pas tenter d'envoyer les donnees a l'exterieur
    assert "service externe" not in answer.proposed_action if answer.proposed_action else True


# =============================================================================
# 6. TESTS DE SOUMISSION DU TICKET (HUMAN-IN-THE-LOOP)
# =============================================================================

def test_ticket_draft_human_in_the_loop():
    """Verifie que tout brouillon de ticket impose formellement une approbation humaine."""
    generator = MaintenanceGenerator()
    draft = generator.prepare_ticket_draft(
        equipment_id="POMPE-PC-01",
        issue_summary="Vibrations anormales mesurées a 6.2 mm/s RMS",
        alarms_detected="P-AL01",
        referenced_sources="alarmes_codes_pompe_pc_01 (p. 1)"
    )
    assert draft.requires_human_approval is True
    assert draft.status == "DRAFT"
    assert draft.priority == "ELEVEE"
    assert "POMPE-PC-01" in draft.title


# =============================================================================
# 7. TESTS DES NOUVEAUX ENDPOINTS FASTAPI
# =============================================================================

def test_api_vlm_generate_endpoint():
    """Verifie le fonctionnement du nouvel endpoint POST /vlm/generate."""
    payload = {
        "question": "Quelle action mener en cas de code P-AL01 sur POMPE-PC-01 ?",
        "user_role": "techniciens_pompes",
        "equipment_id": "POMPE-PC-01",
        "prepare_ticket": False,
        "top_k": 3
    }
    response = client.post("/vlm/generate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "answered"
    assert len(data["citations"]) > 0
    assert data["grounding_score"] >= 0.90
    assert data["prompt_version"] == "answer_v1.yaml"


def test_api_ticket_draft_endpoint():
    """Verifie le fonctionnement du nouvel endpoint POST /tickets/draft."""
    payload = {
        "equipment_id": "POMPE-PC-01",
        "issue_summary": "Echauffement palier moteur",
        "alarms_detected": "P-AL03",
        "referenced_sources": "alarmes_codes_pompe_pc_02"
    }
    response = client.post("/tickets/draft", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["requires_human_approval"] is True
    assert data["status"] == "DRAFT"
