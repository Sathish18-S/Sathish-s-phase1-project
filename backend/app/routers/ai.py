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

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

@router.post("/predict")
def predict_disease_risk(
    req: DiseasePredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Runs a validated disease risk classifier with Explainable AI (XAI) feature attribution."""
    target_pid = req.patient_id
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile:
            raise HTTPException(status_code=400, detail="Patient profile not initialized.")
        target_pid = current_user.patient_profile.id

    patient = db.query(PatientProfile).filter(PatientProfile.id == target_pid).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found.")

    try:
        pred_res = disease_agent.predict(req.disease_type, req.features)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    xai_res = explain_agent.explain_tabular_prediction(
        disease_type=req.disease_type,
        input_features=req.features,
        prediction_prob=pred_res["probability"]
    )

    # Save Prediction to Database
    prediction_record = Prediction(
        patient_id=target_pid,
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
        "patient_id": target_pid,
        "prediction": pred_res,
        "explainability": xai_res
    }

@router.get("/predictions/history")
def get_predictions_history(
    patient_id: Optional[int] = None,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns recent disease risk predictions with stored XAI summaries."""
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        target_pid = current_user.patient_profile.id if current_user.patient_profile else None

    q = db.query(Prediction).filter(Prediction.image_id.is_(None))
    if target_pid:
        q = q.filter(Prediction.patient_id == target_pid)

    preds = q.order_by(Prediction.created_at.desc()).limit(limit).all()
    return [
        {
            "id": p.id,
            "patient_id": p.patient_id,
            "patient_name": p.patient.user.full_name if p.patient and p.patient.user else "Patient",
            "model_name": p.model_name,
            "model_version": p.model_version,
            "prediction_label": p.prediction_label,
            "probability": p.probability,
            "clinical_urgency": p.clinical_urgency,
            "input_features": p.input_features,
            "explanation_text": p.explanation.explanation_text if p.explanation else None,
            "created_at": p.created_at.strftime("%Y-%m-%d %H:%M")
        }
        for p in preds
    ]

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

    patient = db.query(PatientProfile).filter(PatientProfile.id == target_pid).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found.")

    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image format '{ext}'. Supported formats: PNG, JPG, JPEG, BMP, WEBP"
        )

    # Save original image
    safe_filename = f"xray_{uuid.uuid4().hex}_{os.path.basename(file.filename)}"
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

@router.get("/xray/history")
def get_xray_history(
    patient_id: Optional[int] = None,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns recent Chest X-Ray screenings and Grad-CAM URLs."""
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        target_pid = current_user.patient_profile.id if current_user.patient_profile else None

    q = db.query(MedicalImage)
    if target_pid:
        q = q.filter(MedicalImage.patient_id == target_pid)

    images = q.order_by(MedicalImage.upload_date.desc()).limit(limit).all()
    results = []
    for img in images:
        pred = img.predictions[0] if img.predictions else None
        expl = pred.explanation if pred else None
        orig_url = f"/uploads/{os.path.basename(img.file_path)}"
        gradcam_url = f"/uploads/{os.path.basename(expl.visual_path)}" if expl and expl.visual_path else orig_url
        results.append({
            "image_id": img.id,
            "patient_id": img.patient_id,
            "patient_name": img.patient.user.full_name if img.patient and img.patient.user else "Patient",
            "original_filename": img.original_filename,
            "original_image_url": orig_url,
            "gradcam_heatmap_url": gradcam_url,
            "upload_date": img.upload_date.strftime("%Y-%m-%d %H:%M"),
            "analysis": {
                "prediction_label": pred.prediction_label if pred else "Pending",
                "probability": pred.probability if pred else 0.0,
                "confidence": (pred.probability if pred and "Pneumonia" in pred.prediction_label else (1 - pred.probability)) if pred else 0.0,
                "model_version": pred.model_version if pred else "ResNet18-Pneumonia-v2.0.0",
                "radiological_interpretation": expl.explanation_text if expl else ""
            }
        })
    return results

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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Screens medication combinations for clinically documented adverse interactions.
    Includes patient allergy and renal safety checks when patient_id provided.
    """
    # Determine patient_id for safety checks
    patient_id = req.patient_id
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile:
            raise HTTPException(status_code=400, detail="Patient profile not initialized.")
        patient_id = current_user.patient_profile.id
    
    return interaction_agent.check_interactions(req.medications, db=db, patient_id=patient_id)

@router.post("/chat")
def health_assistant_chat(
    req: ChatAssistantRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Patient-facing health education assistant with strict clinical guardrails.
    Provides empathetic, informative health literacy without prescribing or diagnosing.
    Uses patient context (labs, medications, orchestration) for personalized explanations.
    """
    msg = req.message.lower()
    
    # Build patient context if available
    patient_context = {}
    if current_user.role == UserRole.PATIENT and current_user.patient_profile:
        pid = current_user.patient_profile.id
        
        # Latest labs
        from app.models import LabResult, Prescription, ClinicalOrchestration
        recent_labs = db.query(LabResult).filter(LabResult.patient_id == pid).order_by(LabResult.test_date.desc()).limit(10).all()
        patient_context["latest_labs"] = [
            {"parameter": l.parameter_name, "value": l.measured_value, "unit": l.unit, "abnormal": l.is_abnormal}
            for l in recent_labs
        ]
        
        # Active medications
        active_meds = db.query(Prescription).filter(Prescription.patient_id == pid, Prescription.status == "ACTIVE").all()
        patient_context["active_medications"] = [p.medication_name for p in active_meds]
        
        # Latest orchestration brief
        latest_orch = db.query(ClinicalOrchestration).filter(ClinicalOrchestration.patient_id == pid).order_by(ClinicalOrchestration.created_at.desc()).first()
        if latest_orch:
            patient_context["latest_orchestration"] = {
                "risk_level": latest_orch.overall_risk_level,
                "summary": latest_orch.executive_summary[:500]
            }
    
    # Merge with any provided context
    if req.patient_context:
        patient_context.update(req.patient_context)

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

    # Contextual medical guidance with patient context
    context_note = ""
    if patient_context.get("latest_labs"):
        abnormal = [l for l in patient_context["latest_labs"] if l["abnormal"]]
        if abnormal:
            lab_strs = [f'{a["parameter"]} {a["value"]} {a["unit"]}' for a in abnormal[:3]]
            context_note = f"\n\n[Your recent labs show: {', '.join(lab_strs)}]"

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
    elif "medication" in msg or "drug" in msg or "interaction" in msg:
        reply = (
            "Regarding medication safety: Always inform your healthcare providers about all medications you're taking, "
            "including over-the-counter drugs and supplements. Drug interactions can affect efficacy or cause adverse effects. "
            "Use the COIS Drug Interaction Checker for a preliminary screen, but always confirm with your pharmacist or physician."
        )
    else:
        reply = (
            f"Thank you for reaching out. Based on your inquiry regarding '{req.message[:50]}...', I recommend documenting any "
            f"associated symptoms, duration, and lifestyle changes to share with your physician during your upcoming appointment. "
            f"COIS is designed to assist your healthcare team with clinical decision support."
        )

    return {
        "reply": reply + context_note,
        "is_emergency": False,
        "disclaimer": "This information is educational and is NOT a substitute for qualified professional medical advice or diagnosis.",
        "patient_context_used": bool(patient_context)
    }
