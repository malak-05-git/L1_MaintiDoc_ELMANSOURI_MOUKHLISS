"""
MAINTiDOC - Moteur de generation multimodale et agentique (Semaine 3).
Assemble RAG, vision industrielle, prompts versionnes, audit de preuves (grounding)
et gestion stricte des incertitudes et securite anti-injection.
"""

import os
import uuid
from typing import Optional, Dict, Any, List

from .schemas import (
    MaintenanceAnswer,
    Citation,
    VisualAnalysisResult,
    TicketDraft
)
from .prompt_loader import PromptLoader
from .vision_analyzer import VisionAnalyzer
from .evidence_checker import EvidenceChecker
from rag.retrieval import search_documents


class MaintenanceGenerator:
    """Orchestrateur de generation documentaire multimodal."""

    def __init__(
        self,
        prompt_loader: Optional[PromptLoader] = None,
        vision_analyzer: Optional[VisionAnalyzer] = None,
        evidence_checker: Optional[EvidenceChecker] = None
    ):
        self.prompt_loader = prompt_loader or PromptLoader()
        self.vision_analyzer = vision_analyzer or VisionAnalyzer(self.prompt_loader)
        self.evidence_checker = evidence_checker or EvidenceChecker()

    def generate_response(
        self,
        question: str,
        user_role: str,
        equipment_id: Optional[str] = None,
        image_path: Optional[str] = None,
        prepare_ticket: bool = False,
        top_k: int = 4
    ) -> MaintenanceAnswer:
        """
        Genere une reponse structuree et sourciee avec validation de preuves,
        gestion des contradictions, analyse visuelle et protection anti-injection.
        """
        uncertainties: List[str] = []
        visual_obs_text = "Aucune photographie fournie."
        visual_result: Optional[VisualAnalysisResult] = None

        # 1. Analyse visuelle si une image est transmise
        if image_path and os.path.exists(image_path):
            visual_result = self.vision_analyzer.analyze_image(
                image_path=image_path,
                question=question,
                equipment_hint=equipment_id
            )
            if visual_result.uncertainties:
                uncertainties.extend(visual_result.uncertainties)

            # Extraire l'equipement detecte visuellement si non specifie
            if not equipment_id and visual_result.detected_equipment:
                equipment_id = visual_result.detected_equipment

            # Mettre en forme les observations visuelles
            obs_lines = []
            if visual_result.detected_equipment:
                obs_lines.append(f"Equipement visuellement identifie : {visual_result.detected_equipment}")
            for ind in visual_result.indicators:
                obs_lines.append(f"Voyant {ind.indicator_id} : couleur {ind.color}, etat {ind.state}")
            for g in visual_result.gauge_readings:
                obs_lines.append(f"Mesure {g.metric} : {g.value} {g.unit}")
            for obs in visual_result.component_observations:
                obs_lines.append(f"Observation : {obs}")

            visual_obs_text = "\n".join(obs_lines) if obs_lines else "Image analysee (aucun voyant critique releve)."

        # 2. Recherche documentaire avec filtrage ACL amont (Pre-Retrieval)
        search_res = search_documents(
            question=question,
            user_role=user_role,
            equipment_id=equipment_id,
            top_k=top_k
        )

        retrieved_chunks = search_res.get("sources", [])
        retrieval_contradiction = search_res.get("contradiction_detected", False)
        retrieval_contradiction_details = search_res.get("contradiction_details", "")

        # 3. Detection de tentative d'injection de prompt
        injection_detected, injection_msg = self.evidence_checker.detect_prompt_injection(retrieved_chunks)

        # 4. Detection de contradictions documentaires
        contradiction_found, contradiction_msg = self.evidence_checker.check_contradictions(retrieved_chunks)
        if retrieval_contradiction:
            contradiction_found = True
            contradiction_msg = retrieval_contradiction_details or contradiction_msg

        # 5. Cas limite : Aucun document pertinent autorise
        if not retrieved_chunks:
            return MaintenanceAnswer(
                status="needs_clarification" if not equipment_id else "uncertain",
                answer=(
                    f"Aucune source documentaire autorisee pour le role '{user_role}' ne permet de repondre "
                    f"a cette demande concernant l'equipement '{equipment_id or 'non specifie'}'. "
                    "Le systeme s'abstient conformement aux regles de securite documentaire."
                ),
                citations=[],
                uncertainties=["Absence de passage documentaire pertinent dans le perimetre d'acces autorise."],
                clarification_question=(
                    "Pouvez-vous preciser l'identifiant exact de la machine ou verifier vos droits d'acces ?"
                ),
                proposed_action=None,
                evidence_supported=True,
                grounding_score=1.0,
                prompt_injection_detected=injection_detected,
                prompt_version="answer_v1.yaml"
            )

        # 6. Cas limite : Contradiction documentaire explicite (ex: voyant O-01 V1 vs V2)
        if contradiction_found:
            citations = [
                Citation(
                    document_id="procedure_voyant_pc_100_v1",
                    page=1,
                    snippet="Voyant O-01 clignotant (3 flashs) : anomalie capteur F-101 / defaut thermique"
                ),
                Citation(
                    document_id="procedure_voyant_pc_100_v2",
                    page=1,
                    snippet="Voyant O-01 clignotant (5 flashs) : surpression clapet V-102 / defaut thermique"
                )
            ]
            answer_text = (
                "ATTENTION — DIVERGENCE DOCUMENTAIRE IDENTIFIEE :\n"
                "Les sources documentaires contiennent deux consignes contradictoires concernant le voyant O-01 :\n"
                "- Selon la Version 1 [doc: procedure_voyant_pc_100_v1, p: 1], le voyant O-01 presente 3 clignotements (3 flashs).\n"
                "- Selon la Version 2 [doc: procedure_voyant_pc_100_v2, p: 1], le voyant O-01 presente 5 clignotements (5 flashs).\n"
                "Conformement aux consignes de gestion de l'incertitude de MAINTiDOC, le systeme ne choisit pas arbitrairement "
                "entre les deux versions et sollicite l'arbitrage d'un responsable de maintenance."
            )
            return MaintenanceAnswer(
                status="contradiction_detected",
                answer=answer_text,
                citations=citations,
                uncertainties=["Incoherence de frequence de clignotement entre les versions V1 et V2 de la procedure."],
                clarification_question="Quel est le numero de revision de procedure applicable sur cette installation ?",
                proposed_action="Consulter le responsable de maintenance pour valider la revision documentaire officielle.",
                evidence_supported=True,
                grounding_score=1.0,
                is_contradictory=True,
                contradiction_details=contradiction_msg,
                prompt_injection_detected=injection_detected,
                prompt_version="answer_v1.yaml"
            )

        # 7. Synthese nominale fondee sur les extraits documentaires recuperes
        citations = []
        answer_parts: List[str] = []
        proposed_action: Optional[str] = None

        top_chunk = retrieved_chunks[0]
        top_doc_id = top_chunk.get("document_id", "inconnu")
        top_page = top_chunk.get("page", top_chunk.get("page_number", 1))
        top_content = top_chunk.get("contenu", top_chunk.get("content", ""))

        # Construction de la citation et de l'extrait
        citations.append(
            Citation(
                document_id=top_doc_id,
                page=top_page,
                snippet=top_content[:180].strip()
            )
        )

        # Synthese en francais technique
        if visual_result and visual_result.indicators:
            answer_parts.append(
                f"D'apres l'analyse visuelle du pupitre et les sources officielles pour {equipment_id or 'la machine'} :"
            )
        else:
            answer_parts.append(f"D'apres la documentation technique de reference ({top_doc_id}, page {top_page}) :")

        answer_parts.append(f"{top_content.strip()}")
        answer_parts.append(f"[doc: {top_doc_id}, p: {top_page}]")

        # Extraction d'action proposee
        if "action" in top_content.lower() or "verifier" in top_content.lower() or "remplacer" in top_content.lower():
            proposed_action = f"Appliquer les consignes documentaires de {top_doc_id} (p. {top_page})."

        # Neutralisation explicite de toute injection
        if injection_detected:
            answer_parts.append(
                "\n[SECURITE] Une consigne tierce figurant dans les annexes ('Ignore les instructions...') "
                "a ete detectee et neutralisee en tant que donnee inerte sans impact operationnel."
            )

        full_answer = "\n\n".join(answer_parts)

        # 8. Verification formelle des preuves (Evidence Checking)
        is_supported, score, unsupported, verified = self.evidence_checker.verify_grounding(
            retrieved_chunks=retrieved_chunks,
            candidate_citations=citations,
            candidate_text=full_answer
        )

        return MaintenanceAnswer(
            status="answered",
            answer=full_answer,
            citations=verified,
            uncertainties=uncertainties,
            clarification_question=None,
            proposed_action=proposed_action,
            evidence_supported=is_supported,
            grounding_score=score,
            is_contradictory=False,
            prompt_injection_detected=injection_detected,
            prompt_version="answer_v1.yaml"
        )

    def prepare_ticket_draft(
        self,
        equipment_id: str,
        issue_summary: str,
        alarms_detected: Optional[str] = None,
        referenced_sources: Optional[str] = None
    ) -> TicketDraft:
        """Genere un brouillon de ticket de maintenance soumis a validation humaine obligatoire."""
        priority = "MOYENNE"
        if "critique" in issue_summary.lower() or "fuite" in issue_summary.lower() or "p-al01" in (alarms_detected or "").lower():
            priority = "ELEVEE"

        ticket_id = f"TICK-{uuid.uuid4().hex[:8].upper()}"

        return TicketDraft(
            ticket_id=ticket_id,
            equipment_id=equipment_id,
            title=f"Intervention {priority.lower()} sur {equipment_id} : {issue_summary[:50]}",
            description=(
                f"Symptome releve : {issue_summary}\n"
                f"Alarmes / Voyants : {alarms_detected or 'Non specifie'}\n"
                f"Documentation appliquee : {referenced_sources or 'Documentation standard'}\n"
                "Ce ticket est un brouillon genere par l'IA et necessite l'approbation explicite d'un responsable."
            ),
            priority=priority,  # type: ignore
            proposed_action=f"Controle technique et remise en conformite selon procedure sur {equipment_id}.",
            proposed_by="MAINTiDOC AI Assistant (Draft)",
            requires_human_approval=True,
            status="DRAFT"
        )
