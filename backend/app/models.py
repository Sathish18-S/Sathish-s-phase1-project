import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, Float, DateTime, ForeignKey, 
    Text, Enum as SQLEnum, JSON
)
from sqlalchemy.orm import relationship
import enum
from app.database import Base

# --- Enums ---
class UserRole(str, enum.Enum):
    PATIENT = "PATIENT"
    DOCTOR = "DOCTOR"
    ADMIN = "ADMIN"

class AppointmentStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    RESCHEDULED = "RESCHEDULED"

class ReviewStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    MODIFIED = "MODIFIED"

class InteractionSeverity(str, enum.Enum):
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    MODERATE = "MODERATE"
    MINOR = "MINOR"

class FollowUpPriority(str, enum.Enum):
    ROUTINE = "ROUTINE"
    URGENT = "URGENT"
    CRITICAL = "CRITICAL"

# --- Core User & Profiles ---
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.PATIENT)
    phone = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    patient_profile = relationship("PatientProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    doctor_profile = relationship("DoctorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")

class PatientProfile(Base):
    __tablename__ = "patient_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    date_of_birth = Column(String(20), nullable=True)
    gender = Column(String(20), nullable=True)
    blood_group = Column(String(10), nullable=True)
    height = Column(Float, nullable=True) # in cm
    weight = Column(Float, nullable=True) # in kg
    emergency_contact = Column(String(100), nullable=True)
    medical_history_summary = Column(Text, nullable=True)
    allergies = Column(Text, nullable=True)

    user = relationship("User", back_populates="patient_profile")
    reports = relationship("MedicalReport", back_populates="patient", cascade="all, delete-orphan")
    images = relationship("MedicalImage", back_populates="patient", cascade="all, delete-orphan")
    lab_results = relationship("LabResult", back_populates="patient", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="patient", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    clinical_notes = relationship("ClinicalNote", back_populates="patient", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="patient", cascade="all, delete-orphan")
    follow_ups = relationship("FollowUp", back_populates="patient", cascade="all, delete-orphan")
    orchestrations = relationship("ClinicalOrchestration", back_populates="patient", cascade="all, delete-orphan")

class DoctorProfile(Base):
    __tablename__ = "doctor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    specialization = Column(String(150), nullable=False)
    license_number = Column(String(100), unique=True, nullable=False)
    hospital_affiliation = Column(String(200), nullable=True)
    department = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)

    user = relationship("User", back_populates="doctor_profile")
    appointments = relationship("Appointment", back_populates="doctor")
    clinical_notes = relationship("ClinicalNote", back_populates="doctor")
    prescriptions = relationship("Prescription", back_populates="doctor")
    follow_ups = relationship("FollowUp", back_populates="doctor")
    assigned_patients = relationship("PatientDoctorAssignment", back_populates="doctor")
    orchestrations = relationship("ClinicalOrchestration", back_populates="doctor")

class PatientDoctorAssignment(Base):
    __tablename__ = "patient_doctor_assignments"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id", ondelete="CASCADE"), nullable=False)
    assigned_at = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String(50), default="ACTIVE")

    doctor = relationship("DoctorProfile", back_populates="assigned_patients")

# --- Clinical Reports & Labs ---
class MedicalReport(Base):
    __tablename__ = "medical_reports"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    report_type = Column(String(100), default="LAB_PANEL")
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, png, jpg
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String(50), default="PROCESSED") # PENDING, PROCESSED, FAILED
    raw_text = Column(Text, nullable=True)
    ocr_engine = Column(String(100), default="Tesseract-OCR-v5+RuleParser")

    patient = relationship("PatientProfile", back_populates="reports")
    lab_results = relationship("LabResult", back_populates="report", cascade="all, delete-orphan")

class LabResult(Base):
    __tablename__ = "lab_results"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id", ondelete="SET NULL"), nullable=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    parameter_name = Column(String(150), nullable=False, index=True) # e.g. Glucose, HbA1c, Creatinine
    measured_value = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False)
    reference_min = Column(Float, nullable=True)
    reference_max = Column(Float, nullable=True)
    is_abnormal = Column(Boolean, default=False)
    interpretation = Column(String(255), nullable=True) # Normal, High, Low, Critical
    test_date = Column(DateTime, default=datetime.datetime.utcnow)

    report = relationship("MedicalReport", back_populates="lab_results")
    patient = relationship("PatientProfile", back_populates="lab_results")

# --- Medical Images & Grad-CAM ---
class MedicalImage(Base):
    __tablename__ = "medical_images"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    image_type = Column(String(100), default="CHEST_XRAY")
    file_path = Column(String(500), nullable=False)
    original_filename = Column(String(255), nullable=False)
    body_part = Column(String(100), default="Chest")
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("PatientProfile", back_populates="images")
    predictions = relationship("Prediction", back_populates="medical_image")

# --- Predictions, Explainability & AI Results ---
class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    image_id = Column(Integer, ForeignKey("medical_images.id", ondelete="SET NULL"), nullable=True)
    model_name = Column(String(100), nullable=False) # Diabetes, Heart, CKD, Liver, Pneumonia
    model_version = Column(String(50), nullable=False, default="v1.0.0")
    prediction_label = Column(String(100), nullable=False) # e.g., "High Risk", "Pneumonia Detected", "Normal"
    probability = Column(Float, nullable=False) # 0.0 to 1.0
    input_features = Column(JSON, nullable=True)
    clinical_urgency = Column(String(50), default="ROUTINE") # ROUTINE, ELEVATED, CRITICAL
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("PatientProfile", back_populates="predictions")
    medical_image = relationship("MedicalImage", back_populates="predictions")
    explanation = relationship("AIExplanation", back_populates="prediction", uselist=False, cascade="all, delete-orphan")

class AIExplanation(Base):
    __tablename__ = "ai_explanations"

    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("predictions.id", ondelete="CASCADE"), unique=True, nullable=False)
    explanation_type = Column(String(50), nullable=False) # SHAP, Grad-CAM, FeatureImportance
    visual_path = Column(String(500), nullable=True) # Path to Grad-CAM heatmap or SHAP plot
    feature_weights = Column(JSON, nullable=True) # Top contributing features and SHAP values
    explanation_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    prediction = relationship("Prediction", back_populates="explanation")

class AIResult(Base):
    """Generic multi-agent execution log for individual agents."""
    __tablename__ = "ai_results"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    agent_name = Column(String(100), nullable=False)
    status = Column(String(50), default="SUCCESS")
    summary = Column(Text, nullable=False)
    raw_output = Column(JSON, nullable=True)
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

# --- Model Registry & Version Tracking ---
class ModelRegistry(Base):
    __tablename__ = "model_registry"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False) # e.g. "Diabetes-Risk-XGBoost"
    category = Column(String(100), nullable=False) # Tabular-Disease, Vision-ChestXRay
    current_version = Column(String(50), default="v1.0.0")
    description = Column(Text, nullable=True)
    framework = Column(String(100), default="scikit-learn / PyTorch")
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    versions = relationship("ModelVersion", back_populates="model_registry", cascade="all, delete-orphan")

class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("model_registry.id", ondelete="CASCADE"), nullable=False)
    version_tag = Column(String(50), nullable=False)
    dataset_name = Column(String(150), nullable=False)
    training_date = Column(DateTime, default=datetime.datetime.utcnow)
    accuracy = Column(Float, nullable=False)
    precision = Column(Float, nullable=False)
    recall = Column(Float, nullable=False)
    f1_score = Column(Float, nullable=False)
    roc_auc = Column(Float, nullable=False)
    confusion_matrix = Column(JSON, nullable=True) # [[TN, FP], [FN, TP]]
    artifact_path = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)

    model_registry = relationship("ModelRegistry", back_populates="versions")

# --- Medications & Drug Interactions ---
class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    generic_name = Column(String(150), nullable=True)
    dosage_form = Column(String(100), nullable=True) # Tablet, Capsule, Injection
    standard_strength = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id", ondelete="SET NULL"), nullable=True)
    medication_name = Column(String(150), nullable=False)
    dosage = Column(String(100), nullable=False)
    frequency = Column(String(100), nullable=False)
    duration_days = Column(Integer, default=30)
    instructions = Column(Text, nullable=True)
    start_date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String(50), default="ACTIVE") # ACTIVE, DISCONTINUED, COMPLETED

    patient = relationship("PatientProfile", back_populates="prescriptions")
    doctor = relationship("DoctorProfile", back_populates="prescriptions")

class DrugInteraction(Base):
    __tablename__ = "drug_interactions"

    id = Column(Integer, primary_key=True, index=True)
    drug_a_name = Column(String(150), nullable=False, index=True)
    drug_b_name = Column(String(150), nullable=False, index=True)
    severity = Column(SQLEnum(InteractionSeverity), nullable=False)
    mechanism = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=False)

# --- Master Clinical Orchestration ---
class ClinicalOrchestration(Base):
    """Unified master clinical orchestration brief synthesizing all multi-agent outputs."""
    __tablename__ = "clinical_orchestrations"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id", ondelete="SET NULL"), nullable=True)
    
    overall_risk_level = Column(String(50), nullable=False) # LOW, MODERATE, HIGH, CRITICAL
    executive_summary = Column(Text, nullable=False)
    symptom_analysis = Column(JSON, nullable=True)
    abnormal_labs_summary = Column(JSON, nullable=True)
    disease_predictions_summary = Column(JSON, nullable=True)
    imaging_summary = Column(JSON, nullable=True)
    drug_interactions_flagged = Column(JSON, nullable=True)
    evidence_based_treatment_options = Column(JSON, nullable=True)
    follow_up_recommendations = Column(JSON, nullable=True)
    soap_draft = Column(JSON, nullable=True)  # Structured SOAP note draft
    
    # Doctor Governance & Sign-off
    doctor_review_status = Column(SQLEnum(ReviewStatus), default=ReviewStatus.PENDING)
    doctor_decision_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("PatientProfile", back_populates="orchestrations")
    doctor = relationship("DoctorProfile", back_populates="orchestrations")

# --- Appointments & Follow-ups ---
class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id", ondelete="CASCADE"), nullable=False)
    appointment_date = Column(DateTime, nullable=False)
    reason = Column(String(255), nullable=False)
    status = Column(SQLEnum(AppointmentStatus), default=AppointmentStatus.SCHEDULED)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("PatientProfile", back_populates="appointments")
    doctor = relationship("DoctorProfile", back_populates="appointments")

class FollowUp(Base):
    __tablename__ = "follow_ups"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id", ondelete="SET NULL"), nullable=True)
    target_date = Column(DateTime, nullable=False)
    status = Column(String(50), default="PENDING") # PENDING, ATTENDED, MISSED, OVERDUE
    priority = Column(SQLEnum(FollowUpPriority), default=FollowUpPriority.ROUTINE)
    plan_details = Column(Text, nullable=False)
    adherence_notes = Column(Text, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("PatientProfile", back_populates="follow_ups")
    doctor = relationship("DoctorProfile", back_populates="follow_ups")

# --- Notifications & Clinical Notes ---
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), default="GENERAL") # APPOINTMENT, REPORT, REVIEW, ALERT
    is_read = Column(Boolean, default=False)
    link = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="notifications")

class ClinicalNote(Base):
    __tablename__ = "clinical_notes"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patient_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctor_profiles.id", ondelete="CASCADE"), nullable=False)
    note_type = Column(String(50), default="SOAP") # SOAP, PROGRESS, CONSULTATION
    subjective = Column(Text, nullable=True)
    objective = Column(Text, nullable=True)
    assessment = Column(Text, nullable=True)
    plan = Column(Text, nullable=True)
    is_signed = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("PatientProfile", back_populates="clinical_notes")
    doctor = relationship("DoctorProfile", back_populates="clinical_notes")

# --- HIPAA & Security Audit Log ---
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    user_email = Column(String(255), nullable=True)
    role = Column(String(50), nullable=True)
    action = Column(String(100), nullable=False, index=True) # LOGIN, REPORT_UPLOAD, RUN_PREDICTION, REVIEW_SIGN_OFF
    resource_type = Column(String(100), nullable=False) # Report, Prediction, Orchestration, PatientRecord
    resource_id = Column(String(100), nullable=True)
    ip_address = Column(String(100), nullable=True)
    status = Column(String(50), default="SUCCESS") # SUCCESS, FAILED, UNAUTHORIZED
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    user = relationship("User", back_populates="audit_logs")
