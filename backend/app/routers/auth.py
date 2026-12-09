from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import User, UserRole, PatientProfile, DoctorProfile
from app.schemas import UserRegister, UserLogin, TokenResponse, UserResponse
from app.security import verify_password, get_password_hash, create_access_token, get_current_user
from app.services.audit_service import log_audit_event
from app.services.notification_service import send_notification

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=TokenResponse)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Registers a new user (Patient or Doctor) and creates corresponding profile."""
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    hashed_pw = get_password_hash(user_data.password)
    user = User(
        email=user_data.email,
        hashed_password=hashed_pw,
        full_name=user_data.full_name,
        role=user_data.role,
        phone=user_data.phone,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Attach profile based on role
    patient_profile_id = None
    doctor_profile_id = None
    if user.role == UserRole.PATIENT:
        profile = PatientProfile(
            user_id=user.id,
            date_of_birth=user_data.date_of_birth,
            gender=user_data.gender,
            blood_group=user_data.blood_group,
            height=user_data.height,
            weight=user_data.weight,
            emergency_contact=user_data.emergency_contact
        )
        db.add(profile)
        db.flush()
        patient_profile_id = profile.id
    elif user.role == UserRole.DOCTOR:
        profile = DoctorProfile(
            user_id=user.id,
            specialization=user_data.specialization or "General Medicine",
            license_number=user_data.license_number or f"MED-{user.id:04d}",
            hospital_affiliation=user_data.hospital_affiliation or "Metropolitan Medical Center",
            department=user_data.department or "Internal Medicine"
        )
        db.add(profile)
        db.flush()
        doctor_profile_id = profile.id
    
    db.commit()

    # Welcome notification & audit log
    send_notification(
        db, user.id, 
        "Welcome to COIS", 
        f"Your account as {user.role.value} has been created successfully.",
        category="ALERT"
    )
    log_audit_event(
        db, action="REGISTER", resource_type="User", resource_id=str(user.id),
        user=user, status="SUCCESS"
    )

    access_token = create_access_token(data={"sub": user.email, "role": user.role.value, "id": user.id})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "patient_profile_id": patient_profile_id,
            "doctor_profile_id": doctor_profile_id
        }
    }

@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Authenticates user credentials and returns JWT bearer token."""
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        log_audit_event(
            db, action="LOGIN_FAILED", resource_type="User",
            user=None, status="FAILED", details={"attempted_email": credentials.email}
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account has been suspended."
        )

    log_audit_event(
        db, action="LOGIN", resource_type="User", resource_id=str(user.id),
        user=user, status="SUCCESS"
    )

    access_token = create_access_token(data={"sub": user.email, "role": user.role.value, "id": user.id})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "patient_profile_id": user.patient_profile.id if user.patient_profile else None,
            "doctor_profile_id": user.doctor_profile.id if user.doctor_profile else None
        }
    }

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    """Returns the authenticated user's profile and permissions."""
    profile_data = None
    if current_user.role == UserRole.PATIENT and current_user.patient_profile:
        p = current_user.patient_profile
        profile_data = {
            "patient_id": p.id,
            "date_of_birth": p.date_of_birth,
            "gender": p.gender,
            "blood_group": p.blood_group,
            "height": p.height,
            "weight": p.weight,
            "emergency_contact": p.emergency_contact,
            "medical_history_summary": p.medical_history_summary,
            "allergies": p.allergies
        }
    elif current_user.role == UserRole.DOCTOR and current_user.doctor_profile:
        d = current_user.doctor_profile
        profile_data = {
            "doctor_id": d.id,
            "specialization": d.specialization,
            "license_number": d.license_number,
            "hospital_affiliation": d.hospital_affiliation,
            "department": d.department,
            "bio": d.bio
        }

    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "phone": current_user.phone,
        "patient_profile_id": current_user.patient_profile.id if current_user.patient_profile else None,
        "doctor_profile_id": current_user.doctor_profile.id if current_user.doctor_profile else None,
        "profile": profile_data
    }
