from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.database import get_db
from app.models import (
    User, UserRole, DoctorProfile, PatientProfile, ClinicalOrchestration,
    ReviewStatus, ClinicalNote, FollowUp, FollowUpPriority, PatientDoctorAssignment,
    MedicalReport, Prediction, LabResult, Appointment
)
from app.schemas import ClinicalNoteCreate, ClinicalNoteResponse, FollowUpCreate, FollowUpResponse
from app.security import get_current_user, require_role
from app.services.audit_service import log_audit_event

router = APIRouter(prefix="/doctors", tags=["Doctors"])

@router.get("/dashboard")
def get_doctor_dashboard(
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Summarizes doctor caseload, pending AI reviews, and daily schedule."""
    doc_id = current_user.doctor_profile.id if current_user.doctor_profile else None
    
    # Total assigned or system-wide patients
    total_patients = db.query(PatientProfile).count()
    pending_reviews = db.query(ClinicalOrchestration).filter(ClinicalOrchestration.doctor_review_status == ReviewStatus.PENDING).count()
    completed_reviews = db.query(ClinicalOrchestration).filter(ClinicalOrchestration.doctor_review_status == ReviewStatus.APPROVED).count()
    today_appointments = db.query(Appointment).filter(Appointment.status == "SCHEDULED").count()
    
    recent_pending_cases = (
        db.query(ClinicalOrchestration)
        .filter(ClinicalOrchestration.doctor_review_status == ReviewStatus.PENDING)
        .order_by(ClinicalOrchestration.created_at.desc())
        .limit(5)
        .all()
    )

    return {
        "doctor_name": current_user.full_name,
        "specialization": current_user.doctor_profile.specialization if current_user.doctor_profile else "Consultant",
        "total_patients": total_patients,
        "pending_ai_reviews": pending_reviews,
        "approved_reviews": completed_reviews,
        "scheduled_appointments_today": today_appointments,
        "priority_review_queue": [
            {
                "orchestration_id": o.id,
                "patient_id": o.patient_id,
                "patient_name": o.patient.user.full_name,
                "risk_level": o.overall_risk_level,
                "created_at": o.created_at.strftime("%Y-%m-%d %H:%M"),
                "status": o.doctor_review_status.value
            } for o in recent_pending_cases
        ]
    }

@router.get("/patients")
def list_patients(
    query: Optional[str] = None,
    risk_level: Optional[str] = None,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Retrieves all patients with search filtering and recent clinical status."""
    q = db.query(PatientProfile).join(User)
    
    if query:
        search = f"%{query}%"
        q = q.filter((User.full_name.ilike(search)) | (User.email.ilike(search)))
        
    patients = q.all()
    
    result = []
    for p in patients:
        latest_orch = (
            db.query(ClinicalOrchestration)
            .filter(ClinicalOrchestration.patient_id == p.id)
            .order_by(ClinicalOrchestration.created_at.desc())
            .first()
        )
        orch_risk = latest_orch.overall_risk_level if latest_orch else "NOT_ASSESSED"
        
        if risk_level and orch_risk.upper() != risk_level.upper():
            continue

        result.append({
            "patient_id": p.id,
            "user_id": p.user_id,
            "full_name": p.user.full_name,
            "email": p.user.email,
            "phone": p.user.phone,
            "gender": p.gender,
            "blood_group": p.blood_group,
            "date_of_birth": p.date_of_birth,
            "current_risk_tier": orch_risk,
            "allergies": p.allergies,
            "has_pending_review": latest_orch.doctor_review_status == ReviewStatus.PENDING if latest_orch else False
        })

    return result

@router.get("/patients/{patient_id}")
def get_patient_clinical_chart(
    patient_id: int,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Opens full consolidated clinical chart for a patient."""
    patient = db.query(PatientProfile).filter(PatientProfile.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found.")

    reports = db.query(MedicalReport).filter(MedicalReport.patient_id == patient_id).all()
    predictions = db.query(Prediction).filter(Prediction.patient_id == patient_id).all()
    labs = db.query(LabResult).filter(LabResult.patient_id == patient_id).all()
    notes = (
        db.query(ClinicalNote)
        .filter(ClinicalNote.patient_id == patient_id)
        .order_by(ClinicalNote.created_at.desc())
        .all()
    )
    orchestrations = (
        db.query(ClinicalOrchestration)
        .filter(ClinicalOrchestration.patient_id == patient_id)
        .order_by(ClinicalOrchestration.created_at.desc())
        .all()
    )

    log_audit_event(
        db, action="ACCESS_PATIENT_RECORD", resource_type="PatientProfile",
        resource_id=str(patient_id), user=current_user
    )

    return {
        "patient": {
            "id": patient.id,
            "name": patient.user.full_name,
            "email": patient.user.email,
            "phone": patient.user.phone,
            "gender": patient.gender,
            "blood_group": patient.blood_group,
            "height": patient.height,
            "weight": patient.weight,
            "allergies": patient.allergies,
            "emergency_contact": patient.emergency_contact,
            "history_summary": patient.medical_history_summary
        },
        "total_reports": len(reports),
        "reports": [
            {
                "id": r.id,
                "title": r.title,
                "type": r.report_type,
                "date": r.upload_date.strftime("%Y-%m-%d"),
                "status": r.status
            } for r in reports
        ],
        "lab_results": [
            {
                "parameter": l.parameter_name,
                "value": l.measured_value,
                "unit": l.unit,
                "ref_range": f"{l.reference_min} - {l.reference_max}",
                "is_abnormal": l.is_abnormal,
                "interpretation": l.interpretation,
                "date": l.test_date.strftime("%Y-%m-%d")
            } for l in labs
        ],
        "predictions": [
            {
                "id": p.id,
                "model": p.model_name,
                "label": p.prediction_label,
                "probability": p.probability,
                "urgency": p.clinical_urgency,
                "date": p.created_at.strftime("%Y-%m-%d")
            } for p in predictions
        ],
        "clinical_notes": [
            {
                "id": n.id,
                "type": n.note_type,
                "assessment": n.assessment,
                "plan": n.plan,
                "author": n.doctor.user.full_name if n.doctor else "Clinician",
                "date": n.created_at.strftime("%Y-%m-%d %H:%M")
            } for n in notes
        ],
        "orchestrations": [
            {
                "id": o.id,
                "risk_level": o.overall_risk_level,
                "review_status": o.doctor_review_status.value,
                "notes": o.doctor_decision_notes,
                "created_at": o.created_at.strftime("%Y-%m-%d %H:%M")
            } for o in orchestrations
        ]
    }

@router.post("/notes")
def add_clinical_note(
    note_in: ClinicalNoteCreate,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Creates a new signed SOAP clinical consultation note."""
    doc_id = current_user.doctor_profile.id if current_user.doctor_profile else None
    if not doc_id:
        raise HTTPException(status_code=400, detail="Doctor profile required to author clinical notes.")

    note = ClinicalNote(
        patient_id=note_in.patient_id,
        doctor_id=doc_id,
        note_type=note_in.note_type,
        subjective=note_in.subjective,
        objective=note_in.objective,
        assessment=note_in.assessment,
        plan=note_in.plan,
        is_signed=True,
        created_at=datetime.utcnow()
    )
    db.add(note)
    db.commit()
    db.refresh(note)

    log_audit_event(
        db, action="CREATE_CLINICAL_NOTE", resource_type="ClinicalNote",
        resource_id=str(note.id), user=current_user
    )

    return {"message": "Clinical note created and signed.", "note_id": note.id}

@router.post("/follow-ups")
def create_follow_up(
    follow_up_in: FollowUpCreate,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Schedules an outpatient follow-up monitoring milestone."""
    doc_id = current_user.doctor_profile.id if current_user.doctor_profile else None
    
    fu = FollowUp(
        patient_id=follow_up_in.patient_id,
        doctor_id=doc_id,
        target_date=follow_up_in.target_date,
        priority=follow_up_in.priority,
        plan_details=follow_up_in.plan_details,
        status="PENDING",
        created_at=datetime.utcnow()
    )
    db.add(fu)
    db.commit()
    db.refresh(fu)

    return {"message": "Follow-up schedule created.", "follow_up_id": fu.id}

@router.get("/follow-ups")
def get_follow_ups(
    patient_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Retrieves follow-up appointments with optional filtering."""
    doc_id = current_user.doctor_profile.id if current_user.doctor_profile else None
    
    q = db.query(FollowUp)
    
    # If doctor, only show their follow-ups; admins see all
    if current_user.role == UserRole.DOCTOR and doc_id:
        q = q.filter(FollowUp.doctor_id == doc_id)
    
    if patient_id:
        q = q.filter(FollowUp.patient_id == patient_id)
    
    if status:
        q = q.filter(FollowUp.status == status.upper())
    
    follow_ups = q.order_by(FollowUp.target_date.asc()).all()
    
    return [
        {
            "id": fu.id,
            "patient_id": fu.patient_id,
            "patient_name": fu.patient.user.full_name,
            "doctor_id": fu.doctor_id,
            "doctor_name": fu.doctor.user.full_name if fu.doctor else "Unassigned",
            "target_date": fu.target_date.strftime("%Y-%m-%d"),
            "priority": fu.priority.value if fu.priority else "ROUTINE",
            "plan_details": fu.plan_details,
            "status": fu.status,
            "completed_date": fu.completed_date.strftime("%Y-%m-%d") if fu.completed_date else None,
            "created_at": fu.created_at.strftime("%Y-%m-%d %H:%M")
        } for fu in follow_ups
    ]

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FollowUpUpdate(BaseModel):
    status: Optional[str] = None
    plan_details: Optional[str] = None
    completed_date: Optional[str] = None

@router.put("/follow-ups/{follow_up_id}")
def update_follow_up(
    follow_up_id: int,
    update_data: FollowUpUpdate,
    current_user: User = Depends(require_role([UserRole.DOCTOR, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Updates a follow-up appointment (status, plan details, completion)."""
    fu = db.query(FollowUp).filter(FollowUp.id == follow_up_id).first()
    if not fu:
        raise HTTPException(status_code=404, detail="Follow-up not found.")
    
    doc_id = current_user.doctor_profile.id if current_user.doctor_profile else None
    if current_user.role == UserRole.DOCTOR and fu.doctor_id != doc_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this follow-up.")
    
    if update_data.status:
        fu.status = update_data.status.upper()
    if update_data.plan_details:
        fu.plan_details = update_data.plan_details
    if update_data.completed_date:
        fu.completed_date = datetime.strptime(update_data.completed_date, "%Y-%m-%d")
        fu.status = "COMPLETED"
    elif update_data.status and update_data.status.upper() == "COMPLETED":
        fu.completed_date = datetime.utcnow()
    
    db.commit()
    db.refresh(fu)
    
    return {
        "message": "Follow-up updated.",
        "follow_up": {
            "id": fu.id,
            "patient_id": fu.patient_id,
            "patient_name": fu.patient.user.full_name,
            "doctor_id": fu.doctor_id,
            "target_date": fu.target_date.strftime("%Y-%m-%d"),
            "priority": fu.priority.value if fu.priority else "ROUTINE",
            "plan_details": fu.plan_details,
            "status": fu.status,
            "completed_date": fu.completed_date.strftime("%Y-%m-%d") if fu.completed_date else None
        }
    }
