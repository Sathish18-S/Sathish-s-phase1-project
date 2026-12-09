import os
import shutil
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.config import settings
from app.database import get_db
from app.models import User, UserRole, MedicalReport, LabResult, PatientProfile
from app.agents.medical_report_agent import MedicalReportAgent
from app.security import get_current_user, require_role
from app.services.audit_service import log_audit_event
from app.services.notification_service import send_notification

router = APIRouter(prefix="/reports", tags=["Medical Reports"])

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}

@router.post("/upload")
async def upload_medical_report(
    file: UploadFile = File(...),
    title: str = Form(...),
    report_type: str = Form("LAB_PANEL"),
    patient_id: Optional[int] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Uploads a clinical document (PDF/Image), runs OCR entity extraction, and structures lab results."""
    # Determine target patient
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile:
            raise HTTPException(status_code=400, detail="Patient profile not initialized.")
        target_pid = current_user.patient_profile.id
    elif not target_pid:
        raise HTTPException(status_code=400, detail="patient_id is required for clinical uploads.")

    # Validate file extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{ext}'. Supported formats: PDF, PNG, JPG, JPEG"
        )

    # Secure file storage
    safe_filename = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create report record
    report = MedicalReport(
        patient_id=target_pid,
        title=title,
        report_type=report_type,
        file_path=file_path,
        file_type=ext.replace(".", ""),
        status="PENDING"
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    # Execute Medical Report Agent
    agent = MedicalReportAgent()
    agent_summary = agent.process_report(
        file_path=file_path,
        report_id=report.id,
        patient_id=target_pid,
        db=db
    )

    # Audit & Notification
    log_audit_event(
        db, action="REPORT_UPLOAD", resource_type="MedicalReport",
        resource_id=str(report.id), user=current_user,
        details={"filename": file.filename, "extracted_labs": agent_summary["total_parameters_extracted"], "extracted_meds": len(agent_summary.get("extracted_medications", []))}
    )

    send_notification(
        db, user_id=current_user.id,
        title="Medical Report Analyzed",
        message=f"Report '{title}' analyzed. {agent_summary['total_parameters_extracted']} biomarkers, {len(agent_summary.get('extracted_medications', []))} medications extracted.",
        category="REPORT",
        link=f"/reports/{report.id}"
    )

    return {
        "message": "Report uploaded and clinical parameters extracted successfully.",
        "report_id": report.id,
        "analysis": agent_summary
    }

@router.get("/")
def list_reports(
    patient_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lists medical reports for the current user or specified patient."""
    target_pid = patient_id
    if current_user.role == UserRole.PATIENT:
        target_pid = current_user.patient_profile.id if current_user.patient_profile else None

    q = db.query(MedicalReport)
    if target_pid:
        q = q.filter(MedicalReport.patient_id == target_pid)

    reports = q.order_by(MedicalReport.upload_date.desc()).all()
    return [
        {
            "id": r.id,
            "patient_id": r.patient_id,
            "patient_name": r.patient.user.full_name if r.patient else "Patient",
            "title": r.title,
            "report_type": r.report_type,
            "file_type": r.file_type,
            "upload_date": r.upload_date.strftime("%Y-%m-%d %H:%M"),
            "status": r.status,
            "lab_count": len(r.lab_results),
            "abnormal_count": sum(1 for l in r.lab_results if l.is_abnormal)
        } for r in reports
    ]

@router.get("/{report_id}")
def get_report_detail(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves full extracted clinical laboratory parameters for a report."""
    report = db.query(MedicalReport).filter(MedicalReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Medical report not found.")

    if current_user.role == UserRole.PATIENT:
        if not current_user.patient_profile or report.patient_id != current_user.patient_profile.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this report.")

    return {
        "id": report.id,
        "patient_id": report.patient_id,
        "patient_name": report.patient.user.full_name,
        "title": report.title,
        "report_type": report.report_type,
        "file_type": report.file_type,
        "upload_date": report.upload_date.strftime("%Y-%m-%d %H:%M"),
        "raw_text_snippet": (report.raw_text[:400] + "...") if report.raw_text else None,
        "lab_results": [
            {
                "id": l.id,
                "parameter_name": l.parameter_name,
                "measured_value": l.measured_value,
                "unit": l.unit,
                "reference_min": l.reference_min,
                "reference_max": l.reference_max,
                "is_abnormal": l.is_abnormal,
                "interpretation": l.interpretation
            } for l in report.lab_results
        ]
    }
