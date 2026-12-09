from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List

from app.database import get_db
from app.models import ClinicalOrchestration, User, UserRole, ReviewStatus, PatientProfile, ClinicalNote, FollowUp, FollowUpPriority
from app.schemas import OrchestrationRequest, DoctorReviewSignOffRequest, ClinicalOrchestrationResponse
from app.agents.clinical_orchestration_agent import ClinicalOrchestrationAgent
from app.security import get_current_user, require_role
from app.services.audit_service import log_audit_event
from app.services.notification_service import send_notification

router = APIRouter(prefix="/orchestration", tags=["Clinical Orchestration"])
orchestration_agent = ClinicalOrchestrationAgent()

@router.post("/run")
def trigger_clinical_orchestration(
    req: OrchestrationRequest,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN, UserRole.PATIENT])),
    db: Session = Depends(get_db)
):
    """
    Executes the Master Clinical Orchestration pipeline.
    Synthesizes patient intake, symptoms, lab values, ML disease models, X-Ray Grad-CAM,
    drug interactions, and clinical guidelines into a unified decision-support brief.
    """
    target_pid = req.patient_id
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile:
            raise HTTPException(status_code=400, detail="Patient profile not initialized.")
        target_pid = current_user.patient_profile.id

    doc_id = None
    if current_user.role in [UserRole.DOCTOR, UserRole.ADMIN] and current_user.doctor_profile:
        doc_id = current_user.doctor_profile.id

    try:
        orch_record = orchestration_agent.orchestrate_patient_case(
            patient_id=target_pid,
            db=db,
            doctor_id=doc_id,
            ad_hoc_symptoms=req.notes
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    log_audit_event(
        db, action="RUN_CLINICAL_ORCHESTRATION", resource_type="ClinicalOrchestration",
        resource_id=str(orch_record.id), user=current_user,
        details={"patient_id": target_pid, "risk_level": orch_record.overall_risk_level}
    )

    # Notify patient and assigned doctor
    patient = db.query(PatientProfile).filter(PatientProfile.id == target_pid).first()
    if patient:
        send_notification(
            db, user_id=patient.user_id,
            title="Clinical Evaluation Synthesized",
            message=f"COIS has orchestrated your latest test results and clinical indicators (Risk Tier: {orch_record.overall_risk_level}). Pending doctor review.",
            category="REVIEW",
            link=f"/orchestration/{orch_record.id}"
        )

    return {
        "message": "Clinical orchestration completed successfully.",
        "orchestration_id": orch_record.id,
        "overall_risk_level": orch_record.overall_risk_level,
        "review_status": orch_record.doctor_review_status.value,
        "executive_summary": orch_record.executive_summary,
        "symptoms": orch_record.symptom_analysis,
        "abnormal_labs": orch_record.abnormal_labs_summary,
        "predictions": orch_record.disease_predictions_summary,
        "imaging": orch_record.imaging_summary,
        "drug_interactions": orch_record.drug_interactions_flagged,
        "treatment_options": orch_record.evidence_based_treatment_options,
        "follow_up_plan": orch_record.follow_up_recommendations,
        "soap_draft": orch_record.soap_draft  # Include SOAP draft
    }

@router.get("/")
def list_orchestrations(
    status: Optional[str] = None,
    patient_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lists clinical orchestration briefs with optional status and patient filtering."""
    q = db.query(ClinicalOrchestration)
    if current_user.role == UserRole.PATIENT:
        if current_user.patient_profile:
            q = q.filter(ClinicalOrchestration.patient_id == current_user.patient_profile.id)
        else:
            return []
    elif patient_id:
        q = q.filter(ClinicalOrchestration.patient_id == patient_id)
        
    if status and status.upper() != "ALL":
        q = q.filter(ClinicalOrchestration.doctor_review_status == status.upper())
        
    records = q.order_by(ClinicalOrchestration.created_at.desc()).all()
    return [
        {
            "id": o.id,
            "patient_id": o.patient_id,
            "patient_name": o.patient.user.full_name if o.patient and o.patient.user else "Unknown Patient",
            "overall_risk_level": o.overall_risk_level,
            "executive_summary": o.executive_summary[:160] + "..." if len(o.executive_summary or "") > 160 else o.executive_summary,
            "review_status": o.doctor_review_status.value,
            "created_at": o.created_at.strftime("%Y-%m-%d %H:%M"),
            "reviewed_at": o.reviewed_at.strftime("%Y-%m-%d %H:%M") if o.reviewed_at else None,
            "doctor_decision_notes": o.doctor_decision_notes
        }
        for o in records
    ]

@router.get("/queue")
def get_physician_review_queue(
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Returns pending and recently completed clinical orchestration briefs
    prioritized by clinical urgency (CRITICAL > HIGH > MODERATE > LOW).
    """
    pending = (
        db.query(ClinicalOrchestration)
        .filter(ClinicalOrchestration.doctor_review_status == ReviewStatus.PENDING)
        .all()
    )
    
    # Priority ranking
    rank = {"CRITICAL": 0, "HIGH": 1, "MODERATE": 2, "LOW": 3}
    pending_sorted = sorted(pending, key=lambda x: (rank.get(x.overall_risk_level, 4), -x.created_at.timestamp()))
    
    all_recent = (
        db.query(ClinicalOrchestration)
        .order_by(ClinicalOrchestration.created_at.desc())
        .limit(30)
        .all()
    )
    
    def serialize_item(o):
        return {
            "id": o.id,
            "patient_id": o.patient_id,
            "patient_name": o.patient.user.full_name if o.patient and o.patient.user else "Unknown Patient",
            "patient_gender": o.patient.gender if o.patient else "Unknown",
            "patient_dob": o.patient.date_of_birth if o.patient else None,
            "overall_risk_level": o.overall_risk_level,
            "executive_summary": o.executive_summary,
            "review_status": o.doctor_review_status.value,
            "doctor_decision_notes": o.doctor_decision_notes,
            "created_at": o.created_at.strftime("%Y-%m-%d %H:%M"),
            "reviewed_at": o.reviewed_at.strftime("%Y-%m-%d %H:%M") if o.reviewed_at else None,
        }
        
    return {
        "pending_count": len(pending),
        "pending_queue": [serialize_item(o) for o in pending_sorted],
        "all_cases": [serialize_item(o) for o in all_recent]
    }

@router.get("/patient/{patient_id}/latest")
def get_latest_patient_orchestration(
    patient_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves the most recent clinical orchestration brief for a specified patient."""
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile or patient_id != current_user.patient_profile.id:
            raise HTTPException(status_code=403, detail="Not authorized to access this patient's orchestration brief.")

    orch = (
        db.query(ClinicalOrchestration)
        .filter(ClinicalOrchestration.patient_id == patient_id)
        .order_by(ClinicalOrchestration.created_at.desc())
        .first()
    )
    if not orch:
        raise HTTPException(status_code=404, detail="No clinical orchestration brief found for this patient.")

    patient = orch.patient
    return {
        "id": orch.id,
        "patient_id": orch.patient_id,
        "patient_name": patient.user.full_name if patient and patient.user else "Patient",
        "patient_gender": patient.gender if patient else "",
        "overall_risk_level": orch.overall_risk_level,
        "executive_summary": orch.executive_summary,
        "symptoms": orch.symptom_analysis,
        "abnormal_labs": orch.abnormal_labs_summary,
        "predictions": orch.disease_predictions_summary,
        "imaging": orch.imaging_summary,
        "drug_interactions": orch.drug_interactions_flagged,
        "treatment_options": orch.evidence_based_treatment_options,
        "follow_up_plan": orch.follow_up_recommendations,
        "soap_draft": orch.soap_draft,  # Include SOAP draft
        "review_status": orch.doctor_review_status.value,
        "doctor_decision_notes": orch.doctor_decision_notes,
        "reviewed_at": orch.reviewed_at.strftime("%Y-%m-%d %H:%M") if orch.reviewed_at else None,
        "created_at": orch.created_at.strftime("%Y-%m-%d %H:%M")
    }

@router.get("/{orchestration_id}")
def get_orchestration_brief(
    orchestration_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves full clinical orchestration brief."""
    orch = db.query(ClinicalOrchestration).filter(ClinicalOrchestration.id == orchestration_id).first()
    if not orch:
        raise HTTPException(status_code=404, detail="Clinical orchestration brief not found.")

    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile or orch.patient_id != current_user.patient_profile.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this clinical orchestration brief.")

    patient = orch.patient
    return {
        "id": orch.id,
        "patient_id": orch.patient_id,
        "patient_name": patient.user.full_name,
        "patient_gender": patient.gender,
        "overall_risk_level": orch.overall_risk_level,
        "executive_summary": orch.executive_summary,
        "symptoms": orch.symptom_analysis,
        "abnormal_labs": orch.abnormal_labs_summary,
        "predictions": orch.disease_predictions_summary,
        "imaging": orch.imaging_summary,
        "drug_interactions": orch.drug_interactions_flagged,
        "treatment_options": orch.evidence_based_treatment_options,
        "follow_up_plan": orch.follow_up_recommendations,
        "soap_draft": orch.soap_draft,  # Include SOAP draft
        "review_status": orch.doctor_review_status.value,
        "doctor_decision_notes": orch.doctor_decision_notes,
        "reviewed_at": orch.reviewed_at.strftime("%Y-%m-%d %H:%M") if orch.reviewed_at else None,
        "created_at": orch.created_at.strftime("%Y-%m-%d %H:%M")
    }

@router.post("/{orchestration_id}/sign-off")
def doctor_review_sign_off(
    orchestration_id: int,
    sign_off: DoctorReviewSignOffRequest,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Mandatory Physician Governance Endpoint:
    Allows qualified medical doctor to APPROVE, REJECT, or MODIFY the AI clinical orchestration brief.
    Optionally commits a signed Clinical SOAP Note and creates Follow-Up records.
    """
    orch = db.query(ClinicalOrchestration).filter(ClinicalOrchestration.id == orchestration_id).first()
    if not orch:
        raise HTTPException(status_code=404, detail="Clinical orchestration brief not found.")

    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile or orch.patient_id != current_user.patient_profile.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this clinical orchestration brief.")

    doc_id = current_user.doctor_profile.id if current_user.doctor_profile else None
    
    orch.doctor_id = doc_id
    orch.doctor_review_status = sign_off.status
    orch.doctor_decision_notes = sign_off.doctor_decision_notes
    orch.reviewed_at = datetime.utcnow()
    db.commit()

    # If doctor checks "Commit to Signed Clinical SOAP Note" and status is APPROVED or MODIFIED
    created_records = {}
    if sign_off.commit_to_soap and sign_off.status in [ReviewStatus.APPROVED, ReviewStatus.MODIFIED]:
        # Create signed ClinicalNote (SOAP)
        soap = orch.soap_draft or {}
        clinical_note = ClinicalNote(
            patient_id=orch.patient_id,
            doctor_id=doc_id,
            note_type="SOAP",
            subjective=soap.get("subjective", ""),
            objective=soap.get("objective", ""),
            assessment=soap.get("assessment", ""),
            plan=sign_off.modified_plan or soap.get("plan", ""),
            is_signed=True,
            created_at=datetime.utcnow()
        )
        db.add(clinical_note)
        db.flush()
        
        # Create FollowUp record from orchestration recommendations
        if orch.follow_up_recommendations:
            # Determine priority based on risk level
            priority_map = {"CRITICAL": FollowUpPriority.CRITICAL, "HIGH": FollowUpPriority.URGENT, "MODERATE": FollowUpPriority.URGENT, "LOW": FollowUpPriority.ROUTINE}
            priority = priority_map.get(orch.overall_risk_level, FollowUpPriority.ROUTINE)
            
            # Target date: 7 days for urgent, 30 days for routine
            from datetime import timedelta
            target_days = 7 if priority in [FollowUpPriority.CRITICAL, FollowUpPriority.URGENT] else 30
            
            followup = FollowUp(
                patient_id=orch.patient_id,
                doctor_id=doc_id,
                target_date=datetime.utcnow() + timedelta(days=target_days),
                status="PENDING",
                priority=priority,
                plan_details="; ".join(orch.follow_up_recommendations),
                created_at=datetime.utcnow()
            )
            db.add(followup)
            db.flush()
            created_records["followup_id"] = followup.id
        
        db.commit()
        created_records["clinical_note_id"] = clinical_note.id

    log_audit_event(
        db, action=f"DOCTOR_SIGN_OFF_{sign_off.status.value}", resource_type="ClinicalOrchestration",
        resource_id=str(orch.id), user=current_user,
        details={"status": sign_off.status.value, "notes": sign_off.doctor_decision_notes, "committed_soap": sign_off.commit_to_soap, "created_records": created_records}
    )

    # Notify patient of physician review
    send_notification(
        db, user_id=orch.patient.user_id,
        title="Physician Review Completed",
        message=f"Dr. {current_user.full_name} has finalized review of your clinical orchestration brief ({sign_off.status.value}).",
        category="REVIEW",
        link=f"/orchestration/{orch.id}"
    )

    return {
        "message": f"Clinical orchestration has been signed off as {sign_off.status.value}.",
        "orchestration_id": orch.id,
        "status": orch.doctor_review_status.value,
        "reviewed_at": orch.reviewed_at,
        "committed_soap": sign_off.commit_to_soap,
        "created_records": created_records
    }
