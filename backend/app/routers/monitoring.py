from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, Dict, Any
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.security import get_current_user
from app.models import User
from app.database import get_db
from app.services.monitoring_service import monitoring_service
from app.services.clinical_guide_service import clinical_guide_service

router = APIRouter(prefix="/monitoring", tags=["Real-Time Patient Monitoring & Clinical Guide"])

class DoctorStatusUpdate(BaseModel):
    status: str # AVAILABLE | IN_CONSULTATION | IN_SURGERY | OFF_DUTY

class DoctorAssignRequest(BaseModel):
    patient_id: int
    doctor_name: str

class ActionStatusRequest(BaseModel):
    patient_id: int
    action_id: str
    done: bool

@router.get("/ward")
def get_ward_monitoring_board(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns live multi-bed ward telemetry with prioritized sorting.
    Real-time streaming Heart Rate, SpO2, Blood Pressure, Respiration Rate, Temp, and NEWS2 score.
    """
    return monitoring_service.get_ward_telemetry(db)

@router.get("/patient/{patient_id}/telemetry")
def get_patient_live_telemetry(
    patient_id: int, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns high-resolution telemetry stream and recent biometric trend for a single bedside monitor.
    """
    try:
        return monitoring_service.get_patient_live_telemetry(patient_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/patient/{patient_id}/guide")
def get_doctor_clinical_guide(
    patient_id: int, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Step-by-step Clinical Decision Guide:
    - Immediate bedside actions (checklist)
    - Stat diagnostic test orders
    - Targeted pharmacotherapy & dosing
    - Escalation / ICU transfer thresholds
    """
    try:
        telem = monitoring_service.get_patient_live_telemetry(patient_id, db)
        syndrome = telem.get("syndrome", "DEFAULT")
        name = telem.get("name", "Patient")
        news2 = telem.get("news2", {}).get("score", 0)

        guide = clinical_guide_service.get_clinical_pathway(syndrome, name, news2)

        return {
            "patient_id": patient_id,
            "patient_name": name,
            "bed": telem.get("bed"),
            "admit_diagnosis": telem.get("admit_diagnosis"),
            "acuity_tier": telem.get("news2", {}).get("acuity_tier"),
            "news2_score": news2,
            "assigned_doctor": telem.get("assigned_doctor"),
            "guide": guide
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/doctors/availability")
def get_doctor_roster(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns real-time doctor on-duty availability roster and active patient caseload."""
    return clinical_guide_service.get_doctor_roster(db)

@router.put("/doctors/{doctor_id}/status")
def update_doctor_duty_status(
    doctor_id: int, 
    req: DoctorStatusUpdate, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Updates a doctor's availability status (AVAILABLE, IN_CONSULTATION, IN_SURGERY, OFF_DUTY)."""
    updated = clinical_guide_service.set_doctor_status(doctor_id, req.status.upper(), db)
    if not updated:
        raise HTTPException(status_code=404, detail="Doctor not found in roster.")
    return updated

@router.get("/resources")
def get_hospital_resources(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns ICU bed, Step-down bed, and Ventilator occupancy metrics."""
    return clinical_guide_service.get_resource_availability(db)
