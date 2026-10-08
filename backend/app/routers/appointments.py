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

@router.post("/", response_model=AppointmentResponse)
def create_appointment(
    appt_in: AppointmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Schedules a new clinical consultation appointment."""
    appt = Appointment(
        patient_id=appt_in.patient_id,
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
            message=f"Your consultation with Dr. {doc_user.full_name if doc_user else ''} is confirmed for {appt.appointment_date.strftime('%Y-%m-%d %H:%M')}.",
            category="APPOINTMENT"
        )

    log_audit_event(
        db, action="CREATE_APPOINTMENT", resource_type="Appointment",
        resource_id=str(appt.id), user=current_user
    )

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

    appt.status = status_update.status
    db.commit()

    log_audit_event(
        db, action="UPDATE_APPOINTMENT_STATUS", resource_type="Appointment",
        resource_id=str(appt.id), user=current_user,
        details={"new_status": status_update.status.value}
    )

    return {"message": f"Appointment status updated to {status_update.status.value}."}
