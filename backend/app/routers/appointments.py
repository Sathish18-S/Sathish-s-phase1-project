from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional

from app.database import get_db
from app.models import Appointment, AppointmentStatus, User, UserRole, DoctorProfile, PatientProfile
from app.schemas import AppointmentCreate, AppointmentUpdateStatus, AppointmentResponse
from app.security import get_current_user
from app.services.audit_service import log_audit_event
from app.services.notification_service import send_notification

router = APIRouter(prefix="/appointments", tags=["Appointments"])

@router.get("/doctors")
def list_available_doctors(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lists active physicians available for appointment scheduling."""
    doctors = db.query(DoctorProfile).join(User).filter(User.is_active == True).all()
    return [
        {
            "id": d.id,
            "full_name": d.user.full_name,
            "specialization": d.specialization,
            "department": d.department,
            "hospital_affiliation": d.hospital_affiliation
        }
        for d in doctors
    ]

@router.post("/", response_model=AppointmentResponse)
def create_appointment(
    appt_in: AppointmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Schedules a new clinical consultation appointment."""
    target_pid = appt_in.patient_id
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile:
            raise HTTPException(status_code=400, detail="Patient profile not initialized.")
        target_pid = current_user.patient_profile.id

    patient = db.query(PatientProfile).filter(PatientProfile.id == target_pid).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found.")

    doctor = db.query(DoctorProfile).filter(DoctorProfile.id == appt_in.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found.")

    appt = Appointment(
        patient_id=target_pid,
        doctor_id=appt_in.doctor_id,
        appointment_date=appt_in.appointment_date,
        reason=appt_in.reason,
        notes=appt_in.notes,
        status=AppointmentStatus.SCHEDULED,
        created_at=datetime.utcnow()
    )
    db.add(appt)
    db.commit()
    db.refresh(appt)

    # Notifications
    doc_user = appt.doctor.user if appt.doctor else None
    pat_user = appt.patient.user if appt.patient else None

    if doc_user:
        send_notification(
            db, user_id=doc_user.id,
            title="New Appointment Booked",
            message=f"Patient {pat_user.full_name if pat_user else ''} scheduled an appointment for {appt.appointment_date.strftime('%Y-%m-%d %H:%M')}.",
            category="APPOINTMENT"
        )
    if pat_user:
        send_notification(
            db, user_id=pat_user.id,
            title="Appointment Confirmed",
            message=f"Your consultation with {doc_user.full_name if doc_user else ''} is confirmed for {appt.appointment_date.strftime('%Y-%m-%d %H:%M')}.",
            category="APPOINTMENT"
        )

    log_audit_event(
        db, action="CREATE_APPOINTMENT", resource_type="Appointment",
        resource_id=str(appt.id), user=current_user
    )

    if pat_user:
        appt.patient_name = pat_user.full_name
    if doc_user:
        appt.doctor_name = doc_user.full_name

    return appt

@router.get("/", response_model=List[AppointmentResponse])
def get_appointments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lists appointments filtered by authenticated user role."""
    q = db.query(Appointment)
    if current_user.role == UserRole.PATIENT and current_user.patient_profile:
        q = q.filter(Appointment.patient_id == current_user.patient_profile.id)
    elif current_user.role == UserRole.DOCTOR and current_user.doctor_profile:
        q = q.filter(Appointment.doctor_id == current_user.doctor_profile.id)

    appts = q.order_by(Appointment.appointment_date.asc()).all()
    for a in appts:
        if a.patient and a.patient.user:
            a.patient_name = a.patient.user.full_name
        if a.doctor and a.doctor.user:
            a.doctor_name = a.doctor.user.full_name
            
    return appts

@router.put("/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    status_update: AppointmentUpdateStatus,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Updates appointment status (SCHEDULED, COMPLETED, CANCELLED, RESCHEDULED)."""
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found.")

    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile or appt.patient_id != current_user.patient_profile.id:
            raise HTTPException(status_code=403, detail="Not authorized to modify this appointment.")

    appt.status = status_update.status
    db.commit()

    log_audit_event(
        db, action="UPDATE_APPOINTMENT_STATUS", resource_type="Appointment",
        resource_id=str(appt.id), user=current_user,
        details={"new_status": status_update.status.value}
    )

    return {"message": f"Appointment status updated to {status_update.status.value}."}
