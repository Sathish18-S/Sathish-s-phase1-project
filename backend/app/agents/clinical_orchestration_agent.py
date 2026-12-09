from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import (
    PatientProfile, MedicalReport, LabResult, MedicalImage, 
    Prediction, Prescription, ClinicalOrchestration, ReviewStatus,
    ClinicalNote, FollowUp, FollowUpPriority
)
from app.agents.patient_intake_agent import PatientIntakeAgent
from app.agents.symptom_analysis_agent import SymptomAnalysisAgent
from app.agents.treatment_support_agent import TreatmentSupportAgent
from app.agents.drug_interaction_agent import DrugInteractionAgent
from app.agents.follow_up_agent import FollowUpAgent

class ClinicalOrchestrationAgent:
    """
    Agent 10: Clinical Orchestration Agent (COIS Central Brain)
    The master conductor coordinating agents 1 through 9. Unifies multimodal patient context:
    - Intake & Demographics
    - Symptom Analysis
    - Laboratory Biomarkers & OCR Reports
    - Machine Learning Disease Risk Predictions
    - Chest Radiographs & Grad-CAM Explainability
    - Pharmacology & Drug Interactions
    - Evidence-based Guideline Suggestions
    - Longitudinal Follow-up Plan
    Synthesizes a cohesive, prioritized Clinical Decision Support Brief for physician review.
    AI NEVER BYPASSES DOCTOR REVIEW.
    """
    def __init__(self):
        self.name = "ClinicalOrchestrationAgent"
        self.version = "2.0.0"
        self.intake_agent = PatientIntakeAgent()
        self.symptom_agent = SymptomAnalysisAgent()
        self.treatment_agent = TreatmentSupportAgent()
        self.interaction_agent = DrugInteractionAgent()
        self.followup_agent = FollowUpAgent()

    def _generate_soap_draft(self, 
                            patient, user,
                            intake_res: Dict,
                            symptom_res: Dict,
                            abnormal_labs_list: List,
                            predictions_summary: List,
                            imaging_summary: Optional[Dict],
                            interaction_res: Dict,
                            treatment_res: Dict,
                            followup_res: Dict,
                            overall_risk: str,
                            risk_factors: List[str]) -> Dict[str, str]:
        """Generate structured SOAP note draft from orchestration data."""
        
        # SUBJECTIVE
        subjective_parts = []
        subjective_parts.append(f"Patient: {user.full_name}, {patient.gender or 'Unknown gender'}, DOB: {patient.date_of_birth or 'Unknown'}")
        subjective_parts.append(f"Chief Complaint: {symptom_res.get('extracted_symptoms', ['Clinical review'])[0] if symptom_res.get('extracted_symptoms') else 'Routine clinical review'}")
        
        # History of present illness from symptoms
        if symptom_res.get('extracted_symptoms'):
            subjective_parts.append(f"History of Present Illness: Patient reports {', '.join(symptom_res['extracted_symptoms'])}.")
        
        # Relevant history from intake
        if patient.medical_history_summary:
            subjective_parts.append(f"Past Medical History: {patient.medical_history_summary}")
        
        # Allergies
        if patient.allergies:
            subjective_parts.append(f"Allergies: {patient.allergies}")
        
        # Current medications from interaction check
        meds = interaction_res.get('medications_list', [])
        if meds:
            subjective_parts.append(f"Current Medications: {', '.join(meds)}")
        
        subjective = "\n\n".join(subjective_parts)
        
        # OBJECTIVE
        objective_parts = []
        
        # Vitals (from intake if available)
        if patient.height and patient.weight:
            bmi = round(patient.weight / ((patient.height/100) ** 2), 1)
            objective_parts.append(f"Vitals: Height {patient.height}cm, Weight {patient.weight}kg, BMI {bmi}")
        
        # Abnormal labs
        if abnormal_labs_list:
            objective_parts.append("Laboratory Findings:")
            for lab in abnormal_labs_list:
                objective_parts.append(f"  - {lab['parameter_name']}: {lab['measured_value']} {lab['unit']} (Ref: {lab.get('reference_min', '')}-{lab.get('reference_max', '')}) [{lab['interpretation']}]")
        
        # Disease predictions
        if predictions_summary:
            objective_parts.append("AI Risk Predictions:")
            for pred in predictions_summary:
                objective_parts.append(f"  - {pred['model_name']}: {pred['label']} ({pred['probability']*100:.1f}% probability, {pred['urgency']} urgency)")
        
        # Imaging
        if imaging_summary:
            objective_parts.append(f"Imaging: {imaging_summary.get('finding', 'Chest X-Ray')} - {imaging_summary.get('probability', 0)*100:.1f}% probability ({imaging_summary.get('urgency', 'ROUTINE')} urgency)")
        
        # Drug interactions
        if interaction_res.get('interactions'):
            objective_parts.append("Drug Interaction Alerts:")
            for inter in interaction_res['interactions']:
                objective_parts.append(f"  - {inter['drug_a']} + {inter['drug_b']}: {inter['severity']} - {inter['clinical_recommendation']}")
        
        if interaction_res.get('allergy_warnings'):
            objective_parts.append("Allergy Warnings:")
            for warn in interaction_res['allergy_warnings']:
                objective_parts.append(f"  - {warn['message']}")
        
        if interaction_res.get('renal_warnings'):
            objective_parts.append("Renal Safety Warnings:")
            for warn in interaction_res['renal_warnings']:
                objective_parts.append(f"  - {warn['message']}")
        
        objective = "\n\n".join(objective_parts) if objective_parts else "No abnormal objective findings."
        
        # ASSESSMENT
        assessment_parts = []
        assessment_parts.append(f"Overall Risk Stratification: {overall_risk}")
        assessment_parts.append(f"Key Risk Drivers: {'; '.join(risk_factors) if risk_factors else 'No significant risk factors identified'}")
        
        # Clinical impressions from predictions
        high_risk_preds = [p for p in predictions_summary if p['probability'] >= 0.7]
        if high_risk_preds:
            assessment_parts.append("High-Probability AI Predictions:")
            for pred in high_risk_preds:
                assessment_parts.append(f"  - {pred['model_name']}: {pred['label']} ({pred['probability']*100:.1f}%)")
        
        if imaging_summary and "Pneumonia" in imaging_summary.get('finding', ''):
            assessment_parts.append("Radiographic evidence of pneumonia.")
        
        if interaction_res.get('safety_status') in ['CRITICAL_INTERACTION_FLAGGED', 'MAJOR_WARNING']:
            assessment_parts.append("Significant drug-drug interaction(s) requiring medication review.")
        
        if interaction_res.get('allergy_warnings'):
            assessment_parts.append("Documented allergy conflicts with current medications.")
        
        if interaction_res.get('renal_warnings'):
            assessment_parts.append("Renal impairment with nephrotoxic medications - dose adjustment/monitoring needed.")
        
        assessment = "\n\n".join(assessment_parts)
        
        # PLAN
        plan_parts = []
        plan_parts.append("1. PHYSICIAN REVIEW REQUIRED: This AI-generated draft must be reviewed and signed by attending physician.")
        
        # Treatment guidelines
        if treatment_res.get('first_line_considerations'):
            plan_parts.append("2. Evidence-Based Treatment Considerations:")
            for i, tx in enumerate(treatment_res['first_line_considerations'][:3], 1):
                plan_parts.append(f"   {i}. {tx}")
        
        # Drug interaction management
        if interaction_res.get('interactions'):
            plan_parts.append("3. Medication Safety Actions:")
            for inter in interaction_res['interactions'][:3]:
                plan_parts.append(f"   - {inter['clinical_recommendation']}")
        
        # Allergy management
        if interaction_res.get('allergy_warnings'):
            plan_parts.append("4. Allergy Management:")
            for warn in interaction_res['allergy_warnings']:
                plan_parts.append(f"   - {warn['message']}")
        
        # Renal management
        if interaction_res.get('renal_warnings'):
            plan_parts.append("5. Renal Safety Actions:")
            for warn in interaction_res['renal_warnings']:
                plan_parts.append(f"   - {warn['message']}")
        
        # Follow-up plan
        if followup_res.get('suggested_actions'):
            plan_parts.append("6. Follow-Up Plan:")
            for i, action in enumerate(followup_res['suggested_actions'], 1):
                plan_parts.append(f"   {i}. {action}")
        
        # Monitoring
        plan_parts.append("7. Monitoring: Repeat relevant labs and clinical assessment per follow-up timeline.")
        
        plan = "\n\n".join(plan_parts)
        
        return {
            "subjective": subjective,
            "objective": objective,
            "assessment": assessment,
            "plan": plan
        }

    def orchestrate_patient_case(
        self,
        patient_id: int,
        db: Session,
        doctor_id: Optional[int] = None,
        ad_hoc_symptoms: Optional[str] = None
    ) -> ClinicalOrchestration:
        """Runs the multi-agent clinical orchestration pipeline for the specified patient."""
        # 1. Fetch Patient Record & Profiles
        patient = db.query(PatientProfile).filter(PatientProfile.id == patient_id).first()
        if not patient:
            raise ValueError(f"Patient profile {patient_id} not found.")

        user = patient.user
        intake_raw = {
            "full_name": user.full_name,
            "gender": patient.gender,
            "date_of_birth": patient.date_of_birth,
            "height": patient.height,
            "weight": patient.weight,
            "allergies": patient.allergies,
            "emergency_contact": patient.emergency_contact,
            "medical_history_summary": patient.medical_history_summary
        }
        intake_res = self.intake_agent.process(intake_raw)

        # 2. Symptom Analysis
        symptom_input = ad_hoc_symptoms or patient.medical_history_summary or "Routine clinical review"
        symptom_res = self.symptom_agent.analyze(symptom_input)

        # 3. Laboratory Biomarkers
        recent_labs = db.query(LabResult).filter(LabResult.patient_id == patient_id).all()
        abnormal_labs_list = []
        for lab in recent_labs:
            if lab.is_abnormal:
                abnormal_labs_list.append({
                    "parameter_name": lab.parameter_name,
                    "measured_value": lab.measured_value,
                    "unit": lab.unit,
                    "reference_min": lab.reference_min,
                    "reference_max": lab.reference_max,
                    "interpretation": lab.interpretation
                })

        # 4. Disease Predictions
        recent_predictions = (
            db.query(Prediction)
            .filter(Prediction.patient_id == patient_id)
            .order_by(Prediction.created_at.desc())
            .limit(5)
            .all()
        )
        predictions_summary = []
        for p in recent_predictions:
            predictions_summary.append({
                "model_name": p.model_name,
                "label": p.prediction_label,
                "probability": p.probability,
                "urgency": p.clinical_urgency
            })

        # 5. Imaging / Chest X-Ray
        latest_image = (
            db.query(MedicalImage)
            .filter(MedicalImage.patient_id == patient_id)
            .order_by(MedicalImage.upload_date.desc())
            .first()
        )
        imaging_summary = None
        if latest_image and latest_image.predictions:
            pred = latest_image.predictions[0]
            imaging_summary = {
                "image_id": latest_image.id,
                "file_path": latest_image.file_path,
                "finding": pred.prediction_label,
                "probability": pred.probability,
                "urgency": pred.clinical_urgency
            }

        # 6. Active Prescriptions & Drug Interactions
        active_prescriptions = (
            db.query(Prescription)
            .filter(Prescription.patient_id == patient_id, Prescription.status == "ACTIVE")
            .all()
        )
        med_names = [p.medication_name for p in active_prescriptions]
        interaction_res = self.interaction_agent.check_interactions(med_names, db=db, patient_id=patient_id)

        # 7. Overall Risk Stratification & Cross-Modal Correlation
        risk_score = 0
        risk_factors = []

        if symptom_res.get("urgency_tier") in ["CRITICAL_EMERGENCY", "URGENT"]:
            risk_score += 3
            risk_factors.append("Elevated/urgent symptom triage")

        if len(abnormal_labs_list) >= 3:
            risk_score += 3
            risk_factors.append(f"{len(abnormal_labs_list)} abnormal laboratory biomarkers")
        elif len(abnormal_labs_list) > 0:
            risk_score += 1.5
            risk_factors.append(f"{len(abnormal_labs_list)} abnormal laboratory biomarker(s)")

        high_prob_preds = [p for p in predictions_summary if p["probability"] >= 0.70]
        if high_prob_preds:
            risk_score += 2.5
            risk_factors.append(f"{len(high_prob_preds)} high-probability disease risk model flag(s)")

        if imaging_summary and "Pneumonia" in imaging_summary.get("finding", ""):
            risk_score += 3
            risk_factors.append("Radiographic evidence of acute pulmonary consolidation")

        if interaction_res.get("safety_status") in ["CRITICAL_INTERACTION_FLAGGED", "MAJOR_WARNING"]:
            risk_score += 2.5
            risk_factors.append("Significant drug-drug interaction warning detected")

        # Determine Tier
        if risk_score >= 6:
            overall_risk = "CRITICAL"
        elif risk_score >= 4:
            overall_risk = "HIGH"
        elif risk_score >= 2:
            overall_risk = "MODERATE"
        else:
            overall_risk = "LOW"

        # 8. Treatment Guidelines Support
        primary_condition = "diabetes"
        if high_prob_preds:
            primary_condition = high_prob_preds[0]["model_name"].split()[0].lower()
        elif imaging_summary and "Pneumonia" in imaging_summary.get("finding", ""):
            primary_condition = "pneumonia"
        elif abnormal_labs_list:
            first_lab = abnormal_labs_list[0]["parameter_name"].lower()
            if "creatinine" in first_lab or "urea" in first_lab:
                primary_condition = "ckd"
            elif "cholesterol" in first_lab or "bp" in first_lab:
                primary_condition = "heart"

        treatment_res = self.treatment_agent.generate_recommendations(primary_condition)

        # 9. Follow-Up Planning
        followup_res = self.followup_agent.evaluate_follow_up_need(
            overall_risk_level=overall_risk,
            abnormal_labs=abnormal_labs_list,
            recent_xray_findings={"is_pneumonia": "Pneumonia" in (imaging_summary.get("finding", "") if imaging_summary else "")}
        )

        # 10. Generate Structured SOAP Draft
        soap_draft = self._generate_soap_draft(
            patient, user, intake_res, symptom_res, abnormal_labs_list,
            predictions_summary, imaging_summary, interaction_res,
            treatment_res, followup_res, overall_risk, risk_factors
        )

        # 11. Generate Master Executive Summary
        exec_summary = (
            f"COIS MULTIMODAL CLINICAL ORCHESTRATION BRIEF (Risk Level: {overall_risk})\n\n"
            f"Patient {user.full_name} ({patient.gender or 'Age N/A'}) evaluated across {len(recent_labs)} lab values, "
            f"{len(predictions_summary)} ML risk models, {len(active_prescriptions)} medications, and imaging.\n"
            f"Key Drivers: {'; '.join(risk_factors) if risk_factors else 'Normal physiological markers'}.\n"
            f"Guideline Consultation: {treatment_res.get('guideline_source')}.\n"
            f"Follow-up Proposal: {followup_res.get('clinical_guidance')}\n\n"
            f"DOCTOR ACTION REQUIRED: Review findings below and choose APPROVE, REJECT, or MODIFY."
        )

        # Persist ClinicalOrchestration Record
        orchestration = ClinicalOrchestration(
            patient_id=patient_id,
            doctor_id=doctor_id,
            overall_risk_level=overall_risk,
            executive_summary=exec_summary,
            symptom_analysis=symptom_res,
            abnormal_labs_summary=abnormal_labs_list,
            disease_predictions_summary=predictions_summary,
            imaging_summary=imaging_summary,
            drug_interactions_flagged=interaction_res.get("interactions", []),
            evidence_based_treatment_options=treatment_res.get("first_line_considerations", []),
            follow_up_recommendations=followup_res.get("suggested_actions", []),
            soap_draft=soap_draft,  # Store SOAP draft
            doctor_review_status=ReviewStatus.PENDING,
            created_at=datetime.utcnow()
        )
        db.add(orchestration)
        db.commit()
        db.refresh(orchestration)

        return orchestration
