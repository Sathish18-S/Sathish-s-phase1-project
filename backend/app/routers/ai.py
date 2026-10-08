import os
import uuid
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from app.config import settings
from app.database import get_db
from app.models import (
    User, UserRole, Prediction, MedicalImage, AIExplanation, 
    PatientProfile, ReviewStatus
)
from app.schemas import DiseasePredictionRequest, DrugInteractionCheckRequest, TreatmentSupportRequest
from app.agents import (
    SymptomAnalysisAgent, DiseasePredictionAgent, MedicalImageAgent,
    ExplainabilityAgent, TreatmentSupportAgent, DrugInteractionAgent
)
from app.security import get_current_user
from app.services.audit_service import log_audit_event

router = APIRouter(prefix="/ai", tags=["AI & Machine Learning"])

symptom_agent = SymptomAnalysisAgent()
disease_agent = DiseasePredictionAgent()
image_agent = MedicalImageAgent()
explain_agent = ExplainabilityAgent()
treatment_agent = TreatmentSupportAgent()
interaction_agent = DrugInteractionAgent()

class SymptomRequest(BaseModel):
    symptoms: Any # string or list of strings

class ChatAssistantRequest(BaseModel):
    message: str
    patient_context: Optional[Dict[str, Any]] = None

@router.post("/symptoms")
def analyze_symptoms(
    req: SymptomRequest,
    current_user: User = Depends(get_current_user)
):
    """Analyzes free-text or list of symptoms, checks red flags, and categorizes urgency."""
    return symptom_agent.analyze(req.symptoms)

@router.post("/predict")
def predict_disease_risk(
    req: DiseasePredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Runs a validated disease risk classifier with Explainable AI (XAI) feature attribution."""
    pred_res = disease_agent.predict(req.disease_type, req.features)
    xai_res = explain_agent.explain_tabular_prediction(
        disease_type=req.disease_type,
        input_features=req.features,
        prediction_prob=pred_res["probability"]
    )

    # Save Prediction to Database
    prediction_record = Prediction(
        patient_id=req.patient_id,
        model_name=pred_res["model_name"],
        model_version=pred_res["model_version"],
        prediction_label=pred_res["prediction_label"],
        probability=pred_res["probability"],
        clinical_urgency=pred_res["clinical_urgency"],
        input_features=req.features
    )
    db.add(prediction_record)
    db.commit()
    db.refresh(prediction_record)

    # Save XAI Explanation to Database
    explanation_record = AIExplanation(
        prediction_id=prediction_record.id,
        explanation_type="SHAP / Feature Attribution",
        feature_weights=xai_res["top_contributing_features"],
        explanation_text=xai_res["clinician_explanation"]
    )
    db.add(explanation_record)
    db.commit()

    log_audit_event(
        db, action="RUN_DISEASE_PREDICTION", resource_type="Prediction",
        resource_id=str(prediction_record.id), user=current_user,
        details={"disease": req.disease_type, "label": pred_res["prediction_label"]}
    )

    return {
        "prediction_id": prediction_record.id,
        "prediction": pred_res,
        "explainability": xai_res
    }

@router.post("/xray")
async def analyze_chest_xray(
    file: UploadFile = File(...),
    patient_id: Optional[int] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Uploads a chest X-Ray, runs Pneumonia CNN inference, and generates Grad-CAM heatmap visualization."""
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile:
            raise HTTPException(status_code=400, detail="Patient profile not initialized.")
        target_pid = current_user.patient_profile.id
    elif not target_pid:
        raise HTTPException(status_code=400, detail="patient_id is required.")

    # Save original image
    safe_filename = f"xray_{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Save MedicalImage record
    med_img = MedicalImage(
        patient_id=target_pid,
        image_type="CHEST_XRAY",
        file_path=file_path,
        original_filename=file.filename,
        body_part="Chest"
    )
    db.add(med_img)
    db.commit()
    db.refresh(med_img)

    # Run MedicalImageAgent & Grad-CAM
    analysis = image_agent.process_xray(file_path, output_dir=settings.UPLOAD_DIR)
    gradcam_explanation = explain_agent.explain_imaging_gradcam(
        heatmap_path=analysis["gradcam_heatmap_path"],
        probability=analysis["probability"]
    )

    # Save Prediction record
    pred_obj = Prediction(
        patient_id=target_pid,
        image_id=med_img.id,
        model_name="Chest-XRay-Pneumonia-CNN",
        model_version=analysis["model_version"],
        prediction_label=analysis["prediction_label"],
        probability=analysis["probability"],
        clinical_urgency=analysis["clinical_urgency"]
    )
    db.add(pred_obj)
    db.commit()
    db.refresh(pred_obj)

    # Save AIExplanation record
    xai_obj = AIExplanation(
        prediction_id=pred_obj.id,
        explanation_type="Grad-CAM Activation Map",
        visual_path=analysis["gradcam_heatmap_path"],
        explanation_text=analysis["radiological_interpretation"]
    )
    db.add(xai_obj)
    db.commit()

    log_audit_event(
        db, action="RUN_XRAY_ANALYSIS", resource_type="MedicalImage",
        resource_id=str(med_img.id), user=current_user,
        details={"finding": analysis["prediction_label"], "probability": analysis["probability"]}
    )

    # Return relative URLs for browser viewing
    orig_url = f"/uploads/{os.path.basename(file_path)}"
    gradcam_url = f"/uploads/{os.path.basename(analysis['gradcam_heatmap_path'])}"

    return {
        "image_id": med_img.id,
        "original_image_url": orig_url,
        "gradcam_heatmap_url": gradcam_url,
        "analysis": analysis,
        "explainability": gradcam_explanation
    }

@router.post("/treatment-support")
def get_treatment_support(
    req: TreatmentSupportRequest,
    current_user: User = Depends(get_current_user)
):
    """Retrieves evidence-based guideline management recommendations."""
    return treatment_agent.generate_recommendations(req.condition, {"symptoms": req.symptoms, "labs": req.lab_values})

@router.post("/drug-interaction")
def check_medication_interactions(
    req: DrugInteractionCheckRequest,
    current_user: User = Depends(get_current_user)
):
    """Screens medication combinations for clinically documented adverse interactions."""
    return interaction_agent.check_interactions(req.medications)

@router.post("/chat")
def health_assistant_chat(
    req: ChatAssistantRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Patient-facing health education assistant with strict clinical guardrails.
    Provides empathetic, informative health literacy without prescribing or diagnosing.
    """
    msg = req.message.lower()
    
    # Check for emergency keywords
    emergency_phrases = ["chest pain", "heart attack", "can't breathe", "stroke", "bleeding heavily", "suicide"]
    if any(p in msg for p in emergency_phrases):
        return {
            "reply": (
                "⚠️ CRITICAL MEDICAL NOTICE: Your inquiry contains symptoms that may indicate an acute emergency. "
                "Please call your local emergency services (e.g., 911/112/108) or proceed immediately to the nearest Emergency Room. "
                "COIS cannot provide emergency interventions."
            ),
            "is_emergency": True,
            "disclaimer": "Emergency triage advisory only."
        }

    # Contextual medical guidance
    if "diabetes" in msg or "glucose" in msg or "sugar" in msg:
        reply = (
            "Regarding blood glucose management: Standard guidelines recommend maintaining a balanced diet rich in fiber, "
            "monitoring fasting blood sugars regularly (typically target 80-130 mg/dL for non-pregnant adults), and engaging "
            "in at least 150 minutes of moderate activity per week. For specific targets and medication dosages, please discuss "
            "with your endocrinologist or primary care physician."
        )
    elif "blood pressure" in msg or "hypertension" in msg:
        reply = (
            "Regarding blood pressure: Lifestyle modifications such as the DASH diet (low sodium, high potassium), "
            "stress management, and regular aerobic exercise play a crucial role. A normal reading is typically below 120/80 mmHg. "
            "If your readings consistently exceed 140/90 mmHg, your doctor should evaluate appropriate antihypertensive therapy."
        )
    elif "pneumonia" in msg or "cough" in msg or "x-ray" in msg:
        reply = (
            "Regarding respiratory symptoms and chest imaging: Pneumonia is an infection that inflames the air sacs in one or both lungs. "
            "Chest X-rays help identify areas of consolidation or fluid. Symptoms often include cough with phlegm, fever, chills, and difficulty breathing. "
            "Prompt evaluation by a physician is essential to determine whether bacterial or viral therapy is required."
        )
    elif "kidney" in msg or "creatinine" in msg:
        reply = (
            "Regarding renal health: Serum creatinine and eGFR are key markers of kidney filtration function. "
            "Staying adequately hydrated, avoiding overuse of NSAID pain relievers (like ibuprofen), and managing blood pressure "
            "and blood sugar are vital to preserving kidney health. Please consult your physician for individualized renal panel interpretation."
        )
    else:
        reply = (
            f"Thank you for reaching out. Based on your inquiry regarding '{req.message[:50]}...', I recommend documenting any "
            f"associated symptoms, duration, and lifestyle changes to share with your physician during your upcoming appointment. "
            f"COIS is designed to assist your healthcare team with clinical decision support."
        )

    return {
        "reply": reply,
        "is_emergency": False,
        "disclaimer": "This information is educational and is NOT a substitute for qualified professional medical advice or diagnosis."
    }
