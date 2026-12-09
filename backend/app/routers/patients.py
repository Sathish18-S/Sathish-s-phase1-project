from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime

from app.database import get_db
from app.models import User, UserRole, PatientProfile, LabResult, Prediction, MedicalReport, Prescription, Appointment, FollowUp, FollowUpPriority
from app.schemas import PatientProfileUpdate
from app.security import get_current_user, require_role

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("/profile")
def get_my_patient_profile(
    current_user: User = Depends(require_role([UserRole.PATIENT])),
    db: Session = Depends(get_db)
):
    """Retrieves current logged-in patient's full medical profile."""
    profile = current_user.patient_profile
    if not profile:
        raise HTTPException(status_code=404, detail="Patient profile not found.")
    
    return {
        "user_id": current_user.id,
        "patient_id": profile.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "phone": current_user.phone,
        "date_of_birth": profile.date_of_birth,
        "gender": profile.gender,
        "blood_group": profile.blood_group,
        "height": profile.height,
        "weight": profile.weight,
        "emergency_contact": profile.emergency_contact,
        "allergies": profile.allergies,
        "medical_history_summary": profile.medical_history_summary
    }

@router.put("/profile")
def update_my_patient_profile(
    update_data: PatientProfileUpdate,
    current_user: User = Depends(require_role([UserRole.PATIENT])),
    db: Session = Depends(get_db)
):
    """Updates the patient's personal and clinical demographic details."""
    profile = current_user.patient_profile
    if not profile:
        raise HTTPException(status_code=404, detail="Patient profile not found.")

    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return {"message": "Profile updated successfully.", "patient_id": profile.id}

@router.get("/trends")
def get_patient_health_trends(
    patient_id: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns longitudinal laboratory and vital sign time-series data for charting:
    - Fasting Blood Glucose trends
    - Systolic & Diastolic Blood Pressure trends
    - Serum Creatinine trends
    - HbA1c trends
    - Total Cholesterol trends
    """
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        target_pid = current_user.patient_profile.id if current_user.patient_profile else None
    
    if not target_pid:
        raise HTTPException(status_code=400, detail="Patient ID is required.")

    labs = (
        db.query(LabResult)
        .filter(LabResult.patient_id == target_pid)
        .order_by(LabResult.test_date.asc())
        .all()
    )

    # Group by parameter
    grouped_trends: Dict[str, List[Dict[str, Any]]] = {}
    for lab in labs:
        param = lab.parameter_name
        if param not in grouped_trends:
            grouped_trends[param] = []
        grouped_trends[param].append({
            "date": lab.test_date.strftime("%Y-%m-%d"),
            "value": lab.measured_value,
            "unit": lab.unit,
            "ref_min": lab.reference_min,
            "ref_max": lab.reference_max,
            "is_abnormal": lab.is_abnormal
        })

    return {
        "patient_id": target_pid,
        "available_parameters": list(grouped_trends.keys()),
        "trends": grouped_trends
    }

@router.get("/summary")
def get_patient_overview(
    patient_id: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Provides high-level dashboard metrics for the patient portal."""
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        target_pid = current_user.patient_profile.id if current_user.patient_profile else None
        
    if not target_pid:
        raise HTTPException(status_code=400, detail="Patient ID is required.")

    report_count = db.query(MedicalReport).filter(MedicalReport.patient_id == target_pid).count()
    prediction_count = db.query(Prediction).filter(Prediction.patient_id == target_pid).count()
    prescriptions = db.query(Prescription).filter(Prescription.patient_id == target_pid, Prescription.status == "ACTIVE").all()
    upcoming_appointments = (
        db.query(Appointment)
        .filter(Appointment.patient_id == target_pid, Appointment.status == "SCHEDULED")
        .order_by(Appointment.appointment_date.asc())
        .limit(3)
        .all()
    )

    recent_predictions = (
        db.query(Prediction)
        .filter(Prediction.patient_id == target_pid)
        .order_by(Prediction.created_at.desc())
        .limit(4)
        .all()
    )

    return {
        "patient_id": target_pid,
        "total_reports": report_count,
        "total_predictions": prediction_count,
        "active_medications_count": len(prescriptions),
        "active_medications": [{"name": p.medication_name, "dosage": p.dosage, "freq": p.frequency} for p in prescriptions],
        "upcoming_appointments": [
            {
                "id": a.id,
                "doctor_name": a.doctor.user.full_name if a.doctor else "Attending Specialist",
                "date": a.appointment_date.strftime("%Y-%m-%d %H:%M"),
                "reason": a.reason
            } for a in upcoming_appointments
        ],
        "recent_predictions": [
            {
                "id": p.id,
                "model_name": p.model_name,
                "label": p.prediction_label,
                "probability": p.probability,
                "urgency": p.clinical_urgency,
                "date": p.created_at.strftime("%Y-%m-%d")
            } for p in recent_predictions
        ]
    }

@router.get("/follow-ups")
def get_my_follow_ups(
    current_user: User = Depends(require_role([UserRole.PATIENT])),
    db: Session = Depends(get_db)
):
    """Retrieves follow-up appointments for the current patient."""
    profile = current_user.patient_profile
    if not profile:
        raise HTTPException(status_code=404, detail="Patient profile not found.")
    
    follow_ups = (
        db.query(FollowUp)
        .filter(FollowUp.patient_id == profile.id)
        .order_by(FollowUp.target_date.asc())
        .all()
    )
    
    return [
        {
            "id": fu.id,
            "patient_id": fu.patient_id,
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
