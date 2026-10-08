import os
import sys
from datetime import datetime, timedelta
import numpy as np
import cv2

# Set backend path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.config import settings
from app.database import engine, SessionLocal, Base
from app.models import (
    User, UserRole, PatientProfile, DoctorProfile, PatientDoctorAssignment,
    MedicalReport, LabResult, MedicalImage, Prediction, AIExplanation,
    Medication, Prescription, DrugInteraction, Appointment, FollowUp,
    Notification, ClinicalNote, AuditLog, ClinicalOrchestration, ReviewStatus,
    AppointmentStatus, FollowUpPriority, InteractionSeverity
)
from app.security import get_password_hash
from app.imaging.xray_model import analyze_xray_and_generate_gradcam

def seed():
    print("[*] Creating all database tables...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Check if already seeded
        if db.query(User).filter(User.email == "admin@cois.health").first():
            print("[!] Database already contains seed users. Skipping re-seed.")
            return

        print("[*] Seeding Users and Profiles...")
        
        # 1. Admin
        admin_user = User(
            email="admin@cois.health",
            hashed_password=get_password_hash("Admin123!"),
            full_name="Dr. Eleanor Vance (System Director)",
            role=UserRole.ADMIN,
            phone="+1-555-0100",
            is_active=True
        )
        db.add(admin_user)

        # 2. Doctors
        doc1_user = User(
            email="doctor@cois.health",
            hashed_password=get_password_hash("Doctor123!"),
            full_name="Dr. Sarah Chen, MD",
            role=UserRole.DOCTOR,
            phone="+1-555-0101",
            is_active=True
        )
        db.add(doc1_user)
        db.flush()

        doc1_profile = DoctorProfile(
            user_id=doc1_user.id,
            specialization="Cardiology & Internal Medicine",
            license_number="MD-NY-84920",
            hospital_affiliation="Metropolitan Academic Hospital",
            department="Cardiovascular Sciences",
            bio="Board-certified cardiologist specializing in multi-morbidity risk orchestration and cardiometabolic syndrome."
        )
        db.add(doc1_profile)

        doc2_user = User(
            email="dr.rodriguez@cois.health",
            hashed_password=get_password_hash("Doctor123!"),
            full_name="Dr. Marcus Rodriguez, MD",
            role=UserRole.DOCTOR,
            phone="+1-555-0102",
            is_active=True
        )
        db.add(doc2_user)
        db.flush()

        doc2_profile = DoctorProfile(
            user_id=doc2_user.id,
            specialization="Pulmonary & Critical Care",
            license_number="MD-NY-77341",
            hospital_affiliation="Metropolitan Academic Hospital",
            department="Pulmonary Medicine",
            bio="Specialist in acute respiratory tract infections, pneumonia screening, and thoracic image evaluation."
        )
        db.add(doc2_profile)

        # 3. Patients
        # Patient 1: Robert Miller (Cardiometabolic & Diabetic)
        pat1_user = User(
            email="patient@cois.health",
            hashed_password=get_password_hash("Patient123!"),
            full_name="Robert Miller",
            role=UserRole.PATIENT,
            phone="+1-555-0201",
            is_active=True
        )
        db.add(pat1_user)
        db.flush()

        pat1_profile = PatientProfile(
            user_id=pat1_user.id,
            date_of_birth="1970-05-14",
            gender="Male",
            blood_group="O+",
            height=178.0,
            weight=89.5,
            emergency_contact="Mary Miller (+1-555-0202)",
            medical_history_summary="Type 2 Diabetes Mellitus (8 yrs), Primary Hypertension (5 yrs). Chronic fatigue and intermittent bilateral lower extremity edema.",
            allergies="Penicillin (rash), Sulfa drugs"
        )
        db.add(pat1_profile)

        # Patient 2: Jane Doe (Acute Respiratory / Pneumonia Case)
        pat2_user = User(
            email="jane.doe@cois.health",
            hashed_password=get_password_hash("Patient123!"),
            full_name="Jane Doe",
            role=UserRole.PATIENT,
            phone="+1-555-0203",
            is_active=True
        )
        db.add(pat2_user)
        db.flush()

        pat2_profile = PatientProfile(
            user_id=pat2_user.id,
            date_of_birth="1986-11-22",
            gender="Female",
            blood_group="A+",
            height=165.0,
            weight=62.0,
            emergency_contact="Thomas Doe (+1-555-0204)",
            medical_history_summary="Productive cough with yellowish sputum for 5 days, fever up to 38.8 C, mild dyspnea upon climbing stairs.",
            allergies="None known"
        )
        db.add(pat2_profile)

        # Patient 3: David Kumar (CKD & Renal)
        pat3_user = User(
            email="david.kumar@cois.health",
            hashed_password=get_password_hash("Patient123!"),
            full_name="David Kumar",
            role=UserRole.PATIENT,
            phone="+1-555-0205",
            is_active=True
        )
        db.add(pat3_user)
        db.flush()

        pat3_profile = PatientProfile(
            user_id=pat3_user.id,
            date_of_birth="1962-03-08",
            gender="Male",
            blood_group="B+",
            height=172.0,
            weight=81.0,
            emergency_contact="Priya Kumar (+1-555-0206)",
            medical_history_summary="Moderate chronic kidney disease Stage 3a, persistent microalbuminuria, hypertension.",
            allergies="Aspirin (gastritis)"
        )
        db.add(pat3_profile)

        db.flush()

        # Doctor Assignments
        db.add(PatientDoctorAssignment(patient_id=pat1_profile.id, doctor_id=doc1_profile.id, status="ACTIVE"))
        db.add(PatientDoctorAssignment(patient_id=pat2_profile.id, doctor_id=doc2_profile.id, status="ACTIVE"))
        db.add(PatientDoctorAssignment(patient_id=pat3_profile.id, doctor_id=doc1_profile.id, status="ACTIVE"))

        print("[*] Seeding Medical Reports & Longitudinal Labs...")
        # Historical laboratory values for Robert Miller (Health Trends demo)
        now = datetime.utcnow()
        dates = [now - timedelta(days=90), now - timedelta(days=60), now - timedelta(days=30), now]
        
        # Longitudinal Glucose & BP trends for Patient 1
        glucose_vals = [142.0, 155.0, 168.0, 184.0]
        hba1c_vals = [6.8, 7.2, 7.6, 8.1]
        bp_sys_vals = [135.0, 138.0, 142.0, 148.0]
        bp_dia_vals = [85.0, 88.0, 90.0, 94.0]
        creat_vals = [1.1, 1.2, 1.35, 1.5]

        # Dummy report file
        dummy_report_path = os.path.join(settings.UPLOAD_DIR, "demo_metabolic_panel.pdf")
        with open(dummy_report_path, "w") as f:
            f.write("CLINICAL LAB REPORT\nPatient: Robert Miller\nGlucose: 184 mg/dL\nHbA1c: 8.1%\nCreatinine: 1.5 mg/dL\n")

        rep1 = MedicalReport(
            patient_id=pat1_profile.id,
            title="Comprehensive Metabolic Panel & Glycemic Evaluation",
            report_type="LAB_PANEL",
            file_path=dummy_report_path,
            file_type="pdf",
            upload_date=now - timedelta(days=2),
            status="PROCESSED",
            raw_text="Fasting Blood Glucose: 184 mg/dL\nHbA1c: 8.1 %\nSerum Creatinine: 1.5 mg/dL\nTotal Cholesterol: 235 mg/dL\nTriglycerides: 210 mg/dL\nBlood Pressure: 148/94\n"
        )
        db.add(rep1)
        db.flush()

        for idx, d in enumerate(dates):
            db.add(LabResult(report_id=rep1.id, patient_id=pat1_profile.id, parameter_name="Glucose", measured_value=glucose_vals[idx], unit="mg/dL", reference_min=70.0, reference_max=99.0, is_abnormal=(glucose_vals[idx]>99), interpretation="Elevated" if glucose_vals[idx]>99 else "Normal", test_date=d))
            db.add(LabResult(report_id=rep1.id, patient_id=pat1_profile.id, parameter_name="HbA1c", measured_value=hba1c_vals[idx], unit="%", reference_min=4.0, reference_max=5.6, is_abnormal=True, interpretation="High (Diabetic Range)", test_date=d))
            db.add(LabResult(report_id=rep1.id, patient_id=pat1_profile.id, parameter_name="Blood Pressure Systolic", measured_value=bp_sys_vals[idx], unit="mmHg", reference_min=90.0, reference_max=120.0, is_abnormal=True, interpretation="Stage 1/2 Hypertension", test_date=d))
            db.add(LabResult(report_id=rep1.id, patient_id=pat1_profile.id, parameter_name="Blood Pressure Diastolic", measured_value=bp_dia_vals[idx], unit="mmHg", reference_min=60.0, reference_max=80.0, is_abnormal=True, interpretation="Elevated", test_date=d))
            db.add(LabResult(report_id=rep1.id, patient_id=pat1_profile.id, parameter_name="Creatinine", measured_value=creat_vals[idx], unit="mg/dL", reference_min=0.6, reference_max=1.2, is_abnormal=(creat_vals[idx]>1.2), interpretation="Elevated (Renal Impairment)" if creat_vals[idx]>1.2 else "Normal", test_date=d))

        print("[*] Seeding Medical Images & Grad-CAM Radiographs...")
        # Create realistic synthetic chest X-Ray images
        xray_dir = settings.UPLOAD_DIR
        demo_xray_normal = os.path.join(xray_dir, "sample_xray_normal.png")
        demo_xray_pneumonia = os.path.join(xray_dir, "sample_xray_pneumonia.png")

        # Generate realistic synthetic chest radiograph for pneumonia
        img_pneu = np.full((320, 320, 3), 35, dtype=np.uint8)
        # Thoracic cage rib silhouettes
        for r in range(40, 280, 25):
            cv2.ellipse(img_pneu, (160, r), (120, 18), 0, 0, 180, (75, 75, 75), 2)
        # Lungs
        cv2.ellipse(img_pneu, (110, 160), (45, 95), 0, 0, 360, (20, 20, 20), -1)
        cv2.ellipse(img_pneu, (210, 160), (45, 95), 0, 0, 360, (20, 20, 20), -1)
        # Focal pneumonia consolidation in right middle/lower zone
        cv2.circle(img_pneu, (115, 185), 32, (150, 150, 150), -1)
        cv2.GaussianBlur(img_pneu, (21, 21), 0, dst=img_pneu)
        cv2.imwrite(demo_xray_pneumonia, img_pneu)

        # Generate Normal radiograph
        img_norm = np.full((320, 320, 3), 35, dtype=np.uint8)
        for r in range(40, 280, 25):
            cv2.ellipse(img_norm, (160, r), (120, 18), 0, 0, 180, (75, 75, 75), 2)
        cv2.ellipse(img_norm, (110, 160), (45, 95), 0, 0, 360, (20, 20, 20), -1)
        cv2.ellipse(img_norm, (210, 160), (45, 95), 0, 0, 360, (20, 20, 20), -1)
        cv2.GaussianBlur(img_norm, (15, 15), 0, dst=img_norm)
        cv2.imwrite(demo_xray_normal, img_norm)

        # Run Grad-CAM inference on pneumonia radiograph
        gradcam_pneu_path = os.path.join(xray_dir, "sample_xray_pneumonia_gradcam.png")
        analysis_res = analyze_xray_and_generate_gradcam(
            image_path=demo_xray_pneumonia,
            output_heatmap_path=gradcam_pneu_path,
            model_path=settings.PNEUMONIA_MODEL_PATH
        )

        med_image_2 = MedicalImage(
            patient_id=pat2_profile.id,
            image_type="CHEST_XRAY",
            file_path=demo_xray_pneumonia,
            original_filename="cxr_ap_view_infiltrate.png",
            body_part="Chest",
            upload_date=now - timedelta(hours=6)
        )
        db.add(med_image_2)
        db.flush()

        xray_pred = Prediction(
            patient_id=pat2_profile.id,
            image_id=med_image_2.id,
            model_name="Chest-XRay-Pneumonia-CNN",
            model_version="ResNet-Pneumonia-v1.0.0",
            prediction_label=analysis_res["prediction_label"],
            probability=analysis_res["probability"],
            clinical_urgency=analysis_res["urgency"]
        )
        db.add(xray_pred)
        db.flush()

        xray_xai = AIExplanation(
            prediction_id=xray_pred.id,
            explanation_type="Grad-CAM Activation Map",
            visual_path=gradcam_pneu_path,
            explanation_text=analysis_res["explanation"]
        )
        db.add(xray_xai)

        print("[*] Seeding Disease Risk Predictions...")
        # Diabetes Prediction for Robert Miller
        pred_diab = Prediction(
            patient_id=pat1_profile.id,
            model_name="Diabetes Risk Predictor",
            model_version="v1.0.0",
            prediction_label="High Risk Detected",
            probability=0.884,
            clinical_urgency="CRITICAL",
            input_features={"glucose": 184, "blood_pressure": 94, "skin_thickness": 32, "insulin": 175, "bmi": 34.2, "dpf": 0.85, "age": 54}
        )
        db.add(pred_diab)
        db.flush()

        db.add(AIExplanation(
            prediction_id=pred_diab.id,
            explanation_type="FeatureAttribution / SHAP",
            feature_weights=[
                {"feature": "glucose", "input_value": 184, "importance_weight": 0.38, "contribution_type": "Increases Risk"},
                {"feature": "bmi", "input_value": 34.2, "importance_weight": 0.24, "contribution_type": "Increases Risk"},
                {"feature": "age", "input_value": 54, "importance_weight": 0.18, "contribution_type": "Increases Risk"}
            ],
            explanation_text="Prediction strongly influenced by fasting glucose (+0.38) and elevated BMI (+0.24)."
        ))

        # Heart Disease Prediction for Robert Miller
        pred_heart = Prediction(
            patient_id=pat1_profile.id,
            model_name="Heart Disease Risk Predictor",
            model_version="v1.0.0",
            prediction_label="Elevated Risk Detected",
            probability=0.742,
            clinical_urgency="ELEVATED",
            input_features={"age": 54, "sex": 1, "chest_pain_type": 2, "resting_bp": 148, "cholesterol": 235, "fasting_bs": 1, "resting_ecg": 1, "max_hr": 142, "exercise_angina": 1, "oldpeak": 1.8, "st_slope": 1}
        )
        db.add(pred_heart)

        print("[*] Seeding Prescriptions & Drug Interactions...")
        # Active medications for Robert Miller with a documented drug interaction
        rx1 = Prescription(patient_id=pat1_profile.id, doctor_id=doc1_profile.id, medication_name="Lisinopril", dosage="20 mg", frequency="Once Daily", duration_days=90, instructions="Take morning with water")
        rx2 = Prescription(patient_id=pat1_profile.id, doctor_id=doc1_profile.id, medication_name="Spironolactone", dosage="25 mg", frequency="Once Daily", duration_days=90, instructions="Take morning")
        rx3 = Prescription(patient_id=pat1_profile.id, doctor_id=doc1_profile.id, medication_name="Metformin", dosage="850 mg", frequency="Twice Daily", duration_days=90, instructions="Take with meals")
        db.add_all([rx1, rx2, rx3])

        print("[*] Seeding Clinical Orchestration Master Briefs...")
        orch1 = ClinicalOrchestration(
            patient_id=pat1_profile.id,
            doctor_id=doc1_profile.id,
            overall_risk_level="CRITICAL",
            executive_summary=(
                "COIS MULTIMODAL CLINICAL ORCHESTRATION BRIEF (Risk Level: CRITICAL)\n\n"
                "Patient Robert Miller (54yo M) presents with multi-morbidity convergence: Type 2 Diabetes with "
                "HbA1c of 8.1%, Fasting Glucose 184 mg/dL, and escalating Serum Creatinine (1.5 mg/dL indicating Stage 2/3 CKD).\n"
                "CRITICAL PHARMACOLOGY ALERT: Active co-prescription of Lisinopril (20mg) and Spironolactone (25mg) "
                "in setting of rising creatinine creates high risk for hyperkalemia and acute kidney injury.\n"
                "ACTION REQUIRED: Attending physician review medication adjustments and initiate urgent renal/metabolic follow-up."
            ),
            symptom_analysis={
                "extracted_symptoms": ["Chronic fatigue", "bilateral lower extremity edema", "shortness of breath on exertion"],
                "urgency_tier": "ELEVATED",
                "recommended_specialties": ["Cardiology", "Nephrology", "Endocrinology"]
            },
            abnormal_labs_summary=[
                {"parameter_name": "Glucose", "measured_value": 184.0, "unit": "mg/dL", "interpretation": "Elevated"},
                {"parameter_name": "HbA1c", "measured_value": 8.1, "unit": "%", "interpretation": "High (Diabetic Range)"},
                {"parameter_name": "Creatinine", "measured_value": 1.5, "unit": "mg/dL", "interpretation": "Elevated (Renal Impairment)"},
                {"parameter_name": "Blood Pressure Systolic", "measured_value": 148.0, "unit": "mmHg", "interpretation": "Hypertension"}
            ],
            disease_predictions_summary=[
                {"model_name": "Diabetes Risk Predictor", "label": "High Risk Detected", "probability": 0.884, "urgency": "CRITICAL"},
                {"model_name": "Heart Disease Risk Predictor", "label": "Elevated Risk Detected", "probability": 0.742, "urgency": "ELEVATED"}
            ],
            drug_interactions_flagged=[
                {
                    "drug_a": "Lisinopril",
                    "drug_b": "Spironolactone",
                    "severity": "MAJOR",
                    "mechanism": "Concurrent ACE inhibition and aldosterone blockade significantly impair potassium secretion.",
                    "clinical_recommendation": "Severe risk of hyperkalemia. Obtain serum potassium immediately. Re-evaluate spironolactone dose."
                }
            ],
            evidence_based_treatment_options=[
                "American Diabetes Association (ADA 2024): Review Metformin dosing due to eGFR / serum creatinine > 1.4 mg/dL.",
                "ACC/AHA: Intensify blood pressure control targeting < 130/80 mmHg; monitor serum electrolytes.",
                "KDIGO: Restrict dietary potassium and sodium, evaluate urine albumin-to-creatinine ratio."
            ],
            follow_up_recommendations=[
                "Urgent clinical re-assessment within 7 days.",
                "Repeat Serum Creatinine, Electrolytes (K+), and BUN in 1 week.",
                "Comprehensive cardiometabolic consultation."
            ],
            doctor_review_status=ReviewStatus.PENDING,
            created_at=now - timedelta(hours=4)
        )
        db.add(orch1)

        print("[*] Seeding Clinical Notes & Consultations...")
        note1 = ClinicalNote(
            patient_id=pat1_profile.id,
            doctor_id=doc1_profile.id,
            note_type="SOAP",
            subjective="Patient reports worsening fatigue and ankle swelling over the past 3 weeks. Compliant with morning Lisinopril.",
            objective="BP 148/94 mmHg, HR 78 bpm, Weight 89.5 kg (+2.1 kg from baseline). 1+ bilateral pitting pretibial edema.",
            assessment="1. Uncontrolled Type 2 Diabetes with secondary renal strain.\n2. Primary Hypertension.\n3. Mild volume overload with rising serum creatinine.",
            plan="1. COIS AI Orchestration reviewed. Flagged Lisinopril + Spironolactone interaction noted.\n2. Order stat renal panel and serum potassium.\n3. Hold Spironolactone pending labs.\n4. Dietary consultation for low sodium.\n5. Follow-up in 1 week.",
            is_signed=True,
            created_at=now - timedelta(days=2)
        )
        db.add(note1)

        print("[*] Seeding Appointments & Follow-ups...")
        appt1 = Appointment(
            patient_id=pat1_profile.id,
            doctor_id=doc1_profile.id,
            appointment_date=now + timedelta(days=3, hours=4),
            reason="Cardiometabolic & Renal Consultation Follow-up",
            status=AppointmentStatus.SCHEDULED,
            notes="Discuss lab results, adjust antihypertensive regimen, review COIS orchestration plan."
        )
        appt2 = Appointment(
            patient_id=pat2_profile.id,
            doctor_id=doc2_profile.id,
            appointment_date=now + timedelta(days=1, hours=2),
            reason="Pulmonary Evaluation for Pneumonia Resolution",
            status=AppointmentStatus.SCHEDULED,
            notes="Review Chest X-ray Grad-CAM consolidation and response to antimicrobial therapy."
        )
        db.add_all([appt1, appt2])

        db.add(FollowUp(
            patient_id=pat1_profile.id,
            doctor_id=doc1_profile.id,
            target_date=now + timedelta(days=7),
            status="PENDING",
            priority=FollowUpPriority.URGENT,
            plan_details="Recheck serum creatinine, potassium, and assess edema resolution."
        ))

        print("[*] Seeding Notifications & Audit Logs...")
        db.add(Notification(
            user_id=pat1_user.id,
            title="AI Clinical Evaluation Ready",
            message="Your latest metabolic panel and risk analysis have been synthesized by COIS. Pending review by Dr. Sarah Chen.",
            category="REVIEW",
            link="/orchestration/1"
        ))
        db.add(Notification(
            user_id=doc1_user.id,
            title="Priority Review: Robert Miller",
            message="High-risk clinical orchestration generated for Robert Miller (Creatinine elevation + Drug interaction flagged).",
            category="ALERT",
            link="/orchestration/1"
        ))

        db.add(AuditLog(
            user_id=admin_user.id,
            user_email=admin_user.email,
            role="ADMIN",
            action="SYSTEM_INIT_SEED",
            resource_type="System",
            resource_id="0",
            status="SUCCESS",
            details={"notes": "Initial database seed populated with research benchmark models and demo cases."}
        ))

        db.commit()
        print("[OK] Database seed completed successfully!")

    except Exception as e:
        db.rollback()
        print(f"[!] Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed()
