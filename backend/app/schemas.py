from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models import UserRole, ReviewStatus, InteractionSeverity, FollowUpPriority, AppointmentStatus

# --- Authentication Schemas ---
class UserRegister(BaseModel):
    email: str
    password: str = Field(..., min_length=6)
    full_name: str
    role: UserRole = UserRole.PATIENT
    phone: Optional[str] = None
    # Patient profile fields
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    emergency_contact: Optional[str] = None
    # Doctor profile fields
    specialization: Optional[str] = None
    license_number: Optional[str] = None
    hospital_affiliation: Optional[str] = None
    department: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: UserRole
    phone: Optional[str]
    is_active: bool
    created_at: datetime
    patient_profile: Optional[Dict[str, Any]] = None
    doctor_profile: Optional[Dict[str, Any]] = None

# --- Patient & Doctor Profile Updates ---
class PatientProfileUpdate(BaseModel):
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    emergency_contact: Optional[str] = None
    medical_history_summary: Optional[str] = None
    allergies: Optional[str] = None

class DoctorProfileUpdate(BaseModel):
    specialization: Optional[str] = None
    hospital_affiliation: Optional[str] = None
    department: Optional[str] = None
    bio: Optional[str] = None

# --- Medical Report & Lab Result Schemas ---
class LabResultCreate(BaseModel):
    parameter_name: str
    measured_value: float
    unit: str
    reference_min: Optional[float] = None
    reference_max: Optional[float] = None
    is_abnormal: Optional[bool] = False
    interpretation: Optional[str] = None

class LabResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    parameter_name: str
    measured_value: float
    unit: str
    reference_min: Optional[float]
    reference_max: Optional[float]
    is_abnormal: bool
    interpretation: Optional[str]
    test_date: datetime

class MedicalReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    title: str
    report_type: str
    file_path: str
    file_type: str
    upload_date: datetime
    status: str
    raw_text: Optional[str]
    ocr_engine: Optional[str]
    lab_results: List[LabResultResponse] = []

# --- Disease Prediction Schemas ---
class DiseasePredictionRequest(BaseModel):
    patient_id: int
    disease_type: str  # "diabetes", "heart", "ckd", "liver"
    features: Dict[str, float]

class PredictionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    model_name: str
    model_version: str
    prediction_label: str
    probability: float
    clinical_urgency: str
    input_features: Optional[Dict[str, Any]]
    created_at: datetime
    explanation: Optional[Dict[str, Any]] = None

# --- Medical Image & X-Ray Schemas ---
class MedicalImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    image_type: str
    file_path: str
    original_filename: str
    upload_date: datetime
    prediction: Optional[Dict[str, Any]] = None

# --- Treatment Support & Drug Interaction ---
class TreatmentSupportRequest(BaseModel):
    patient_id: int
    condition: str
    symptoms: Optional[List[str]] = None
    lab_values: Optional[Dict[str, float]] = None

class DrugInteractionCheckRequest(BaseModel):
    patient_id: Optional[int] = None
    medications: List[str]

class DrugInteractionResponse(BaseModel):
    drug_a: str
    drug_b: str
    severity: str
    mechanism: str
    recommendation: str

# --- Master Clinical Orchestration Schemas ---
class OrchestrationRequest(BaseModel):
    patient_id: int
    notes: Optional[str] = None

class DoctorReviewSignOffRequest(BaseModel):
    orchestration_id: int
    status: ReviewStatus # APPROVED, REJECTED, MODIFIED
    doctor_decision_notes: str
    modified_plan: Optional[str] = None
    commit_to_soap: bool = False  # New field: create signed ClinicalNote and FollowUp

class ClinicalOrchestrationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: Optional[int]
    overall_risk_level: str
    executive_summary: str
    symptom_analysis: Optional[Dict[str, Any]]
    abnormal_labs_summary: Optional[List[Dict[str, Any]]]
    disease_predictions_summary: Optional[List[Dict[str, Any]]]
    imaging_summary: Optional[Dict[str, Any]]
    drug_interactions_flagged: Optional[List[Dict[str, Any]]]
    evidence_based_treatment_options: Optional[List[Dict[str, Any]]]
    follow_up_recommendations: Optional[List[Dict[str, Any]]]
    soap_draft: Optional[Dict[str, str]] = None  # New field
    doctor_review_status: ReviewStatus
    doctor_decision_notes: Optional[str]
    reviewed_at: Optional[datetime]
    created_at: datetime

# --- Appointments & Follow-ups ---
class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    appointment_date: datetime
    reason: str
    notes: Optional[str] = None

class AppointmentUpdateStatus(BaseModel):
    status: AppointmentStatus

class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: int
    appointment_date: datetime
    reason: str
    status: AppointmentStatus
    notes: Optional[str]
    created_at: datetime
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None

class FollowUpCreate(BaseModel):
    patient_id: int
    target_date: datetime
    priority: FollowUpPriority = FollowUpPriority.ROUTINE
    plan_details: str

class FollowUpResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: Optional[int]
    target_date: datetime
    status: str
    priority: FollowUpPriority
    plan_details: str
    adherence_notes: Optional[str]
    created_at: datetime

# --- Clinical Notes ---
class ClinicalNoteCreate(BaseModel):
    patient_id: int
    note_type: str = "SOAP"
    subjective: Optional[str] = None
    objective: Optional[str] = None
    assessment: Optional[str] = None
    plan: Optional[str] = None

class ClinicalNoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: int
    note_type: str
    subjective: Optional[str]
    objective: Optional[str]
    assessment: Optional[str]
    plan: Optional[str]
    is_signed: bool
    created_at: datetime
    doctor_name: Optional[str] = None

# --- Notifications ---
class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    message: str
    category: str
    is_read: bool
    link: Optional[str]
    created_at: datetime

# --- Audit Logs ---
class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[int]
    user_email: Optional[str]
    role: Optional[str]
    action: str
    resource_type: str
    resource_id: Optional[str]
    ip_address: Optional[str]
    status: str
    details: Optional[Dict[str, Any]]
    timestamp: datetime

# --- Model Registry ---
class ModelVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    version_tag: str
    dataset_name: str
    training_date: datetime
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    confusion_matrix: Optional[List[List[int]]]
    is_active: bool

class ModelRegistryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    current_version: str
    description: Optional[str]
    framework: str
    versions: List[ModelVersionResponse] = []
