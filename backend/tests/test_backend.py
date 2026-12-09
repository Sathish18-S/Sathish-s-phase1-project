import os
import sys
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app
from app.database import Base, get_db
from app.models import User, UserRole, PatientProfile, DoctorProfile
from app.security import get_password_hash, create_access_token
from app.agents import (
    PatientIntakeAgent, SymptomAnalysisAgent, DiseasePredictionAgent,
    DrugInteractionAgent, TreatmentSupportAgent, FollowUpAgent
)

client = TestClient(app)

def test_health_and_root():
    res = client.get("/", headers={"Accept": "application/json"})
    assert res.status_code == 200
    assert "COIS" in res.json()["system"]

    res_api = client.get("/api")
    assert res_api.status_code == 200
    assert "COIS" in res_api.json()["system"]

    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "healthy"

def test_user_login():
    # Login as seed admin
    res = client.post("/api/v1/auth/login", json={
        "email": "admin@cois.health",
        "password": "Admin123!"
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["role"] == "ADMIN"

    # Login as seed doctor
    res_doc = client.post("/api/v1/auth/login", json={
        "email": "doctor@cois.health",
        "password": "Doctor123!"
    })
    assert res_doc.status_code == 200
    assert res_doc.json()["user"]["role"] == "DOCTOR"

    # Login as seed patient
    res_pat = client.post("/api/v1/auth/login", json={
        "email": "patient@cois.health",
        "password": "Patient123!"
    })
    assert res_pat.status_code == 200
    assert res_pat.json()["user"]["role"] == "PATIENT"

def test_rbac_access_control():
    # Get patient token
    res_pat = client.post("/api/v1/auth/login", json={
        "email": "patient@cois.health",
        "password": "Patient123!"
    })
    pat_token = res_pat.json()["access_token"]
    headers = {"Authorization": f"Bearer {pat_token}"}

    # Patient attempting to access admin analytics should be 403 Forbidden
    res_admin = client.get("/api/v1/admin/analytics", headers=headers)
    assert res_admin.status_code == 403

    # Patient accessing patient trends should be 200 OK
    res_trends = client.get("/api/v1/patients/trends", headers=headers)
    assert res_trends.status_code == 200

def test_symptom_analysis_agent():
    agent = SymptomAnalysisAgent()
    
    # Test red flag
    result = agent.analyze("Patient has crushing chest pain and shortness of breath at rest")
    assert result["urgency_tier"] == "CRITICAL_EMERGENCY"
    assert len(result["red_flags"]) >= 1
    assert "Cardiology" in result["recommended_specialties"]

    # Test routine
    res_routine = agent.analyze("Mild seasonal dry cough for two days")
    assert res_routine["urgency_tier"] in ["ELEVATED", "ROUTINE"]
    assert "Pulmonology" in res_routine["recommended_specialties"]

def test_disease_prediction_agent():
    agent = DiseasePredictionAgent()
    
    # Test diabetes model
    diab_features = {
        "glucose": 190.0, "blood_pressure": 95.0, "skin_thickness": 35.0,
        "insulin": 180.0, "bmi": 36.5, "dpf": 0.95, "age": 52.0
    }
    diab_res = agent.predict("diabetes", diab_features)
    assert "probability" in diab_res
    assert diab_res["probability"] > 0.60
    assert diab_res["clinical_urgency"] in ["CRITICAL", "ELEVATED"]

    # Test heart disease model
    heart_features = {
        "age": 60, "sex": 1, "chest_pain_type": 2, "resting_bp": 150,
        "cholesterol": 260, "fasting_bs": 1, "resting_ecg": 1,
        "max_hr": 130, "exercise_angina": 1, "oldpeak": 2.5, "st_slope": 1
    }
    heart_res = agent.predict("heart", heart_features)
    assert "probability" in heart_res
    assert heart_res["probability"] > 0.50

def test_drug_interaction_agent():
    agent = DrugInteractionAgent()
    
    # Lisinopril + Spironolactone (seeded combination)
    check = agent.check_interactions(["Lisinopril 20mg", "Spironolactone 25mg", "Metformin 500mg"])
    assert check["safety_status"] == "MAJOR_WARNING"
    assert len(check["interactions"]) >= 1
    assert any("Spironolactone" in d["drug_b"] for d in check["interactions"])

def test_treatment_support_agent():
    agent = TreatmentSupportAgent()
    res = agent.generate_recommendations("diabetes")
    assert "ADA" in res["guideline_source"]
    assert len(res["first_line_considerations"]) >= 2
    assert "Decision support only" in res["mandatory_disclaimer"]

def test_follow_up_agent():
    agent = FollowUpAgent()
    res = agent.evaluate_follow_up_need(
        overall_risk_level="CRITICAL",
        abnormal_labs=[{"parameter_name": "Creatinine", "measured_value": 1.5, "unit": "mg/dL"}]
    )
    assert res["priority"] == "URGENT"
    assert res["recommended_interval_days"] <= 14
    assert "Creatinine" in res["recommended_retest_parameters"]

def test_clinical_orchestration_api():
    # Login as doctor
    res_doc = client.post("/api/v1/auth/login", json={
        "email": "doctor@cois.health",
        "password": "Doctor123!"
    })
    doc_token = res_doc.json()["access_token"]
    headers = {"Authorization": f"Bearer {doc_token}"}

    # Fetch orchestration brief
    res_brief = client.get("/api/v1/orchestration/1", headers=headers)
    assert res_brief.status_code == 200
    brief_data = res_brief.json()
    assert brief_data["patient_name"] == "Robert Miller"
    assert brief_data["overall_risk_level"] == "CRITICAL"
    assert len(brief_data["abnormal_labs"]) >= 1

    # Doctor sign-off
    res_sign = client.post("/api/v1/orchestration/1/sign-off", headers=headers, json={
        "orchestration_id": 1,
        "status": "APPROVED",
        "doctor_decision_notes": "Reviewed and concurred with COIS findings. Spironolactone held pending stat renal electrolytes."
    })
    assert res_sign.status_code == 200
    assert res_sign.json()["status"] == "APPROVED"

def test_orchestration_queue_and_listing():
    # Login as doctor
    res_doc = client.post("/api/v1/auth/login", json={
        "email": "doctor@cois.health",
        "password": "Doctor123!"
    })
    doc_token = res_doc.json()["access_token"]
    headers = {"Authorization": f"Bearer {doc_token}"}

    # Test listing orchestrations
    res_list = client.get("/api/v1/orchestration/", headers=headers)
    assert res_list.status_code == 200
    items = res_list.json()
    assert isinstance(items, list)
    assert len(items) >= 1

    # Test physician review queue
    res_queue = client.get("/api/v1/orchestration/queue", headers=headers)
    assert res_queue.status_code == 200
    queue_data = res_queue.json()
    assert "pending_count" in queue_data
    assert "pending_queue" in queue_data
    assert "all_cases" in queue_data

    # Test latest patient orchestration
    res_latest = client.get("/api/v1/orchestration/patient/1/latest", headers=headers)
    assert res_latest.status_code == 200
    latest_brief = res_latest.json()
    assert latest_brief["patient_id"] == 1
    assert latest_brief["overall_risk_level"] in ["LOW", "MODERATE", "HIGH", "CRITICAL"]

def test_patient_monitoring_and_decision_guide():
    # Login as doctor
    res_doc = client.post("/api/v1/auth/login", json={
        "email": "doctor@cois.health",
        "password": "Doctor123!"
    })
    doc_token = res_doc.json()["access_token"]
    headers = {"Authorization": f"Bearer {doc_token}"}

    # 1. Test ward monitoring board
    res_ward = client.get("/api/v1/monitoring/ward", headers=headers)
    assert res_ward.status_code == 200
    ward_beds = res_ward.json()
    # Database-backed: expect at least the seed patients (3)
    assert len(ward_beds) >= 3
    first_bed = ward_beds[0]
    assert "news2" in first_bed
    assert "acuity_tier" in first_bed
    assert "vitals" in first_bed
    assert first_bed["acuity_tier"] in ["CRITICAL", "HIGH", "MODERATE", "STABLE"]

    # 2. Test single patient telemetry
    res_telem = client.get("/api/v1/monitoring/patient/1/telemetry", headers=headers)
    assert res_telem.status_code == 200
    telem = res_telem.json()
    assert telem["patient_id"] == 1
    assert "current_vitals" in telem
    assert "telemetry_history" in telem

    # 3. Test doctor step-by-step clinical decision guide
    res_guide = client.get("/api/v1/monitoring/patient/1/guide", headers=headers)
    assert res_guide.status_code == 200
    guide_data = res_guide.json()
    assert "guide" in guide_data
    g = guide_data["guide"]
    assert "immediate_bedside_actions" in g
    assert "stat_diagnostic_orders" in g
    assert "pharmacotherapy" in g
    assert len(g["immediate_bedside_actions"]) >= 1

    # 4. Test doctor availability roster
    res_roster = client.get("/api/v1/monitoring/doctors/availability", headers=headers)
    assert res_roster.status_code == 200
    roster = res_roster.json()
    # Database-backed: expect at least the seed doctors (2)
    assert len(roster) >= 2

    # 5. Test hospital resources
    res_res = client.get("/api/v1/monitoring/resources", headers=headers)
    assert res_res.status_code == 200
    resources = res_res.json()
    assert "icu_beds" in resources
    assert "ventilators" in resources

def test_auth_me_and_patient_isolation():
    res_pat = client.post("/api/v1/auth/login", json={
        "email": "patient@cois.health",
        "password": "Patient123!"
    })
    assert res_pat.status_code == 200
    pat_token = res_pat.json()["access_token"]
    headers = {"Authorization": f"Bearer {pat_token}"}

    # /auth/me must expose top-level patient_profile_id
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["patient_profile_id"] == 1

    # Patient 1 cannot fetch Patient 2's latest orchestration
    forbidden_orch = client.get("/api/v1/orchestration/patient/2/latest", headers=headers)
    assert forbidden_orch.status_code == 403

def test_appointments_doctors_and_ai_history_and_models():
    res_pat = client.post("/api/v1/auth/login", json={
        "email": "patient@cois.health",
        "password": "Patient123!"
    })
    pat_headers = {"Authorization": f"Bearer {res_pat.json()['access_token']}"}

    # Doctors list for appointment booking
    docs = client.get("/api/v1/appointments/doctors", headers=pat_headers)
    assert docs.status_code == 200
    assert len(docs.json()) >= 2

    # Run prediction & verify history
    pred = client.post("/api/v1/ai/predict", headers=pat_headers, json={
        "patient_id": 1,
        "disease_type": "diabetes",
        "features": {
            "glucose": 155, "blood_pressure": 82, "skin_thickness": 28,
            "insulin": 130, "bmi": 31.2, "dpf": 0.62, "age": 49
        }
    })
    assert pred.status_code == 200
    assert "explainability" in pred.json()

    hist = client.get("/api/v1/ai/predictions/history", headers=pat_headers)
    assert hist.status_code == 200
    assert len(hist.json()) >= 1

    xray_hist = client.get("/api/v1/ai/xray/history", headers=pat_headers)
    assert xray_hist.status_code == 200
    assert isinstance(xray_hist.json(), list)

    # Admin models endpoint includes 5 models with Pneumonia metrics
    res_adm = client.post("/api/v1/auth/login", json={
        "email": "admin@cois.health",
        "password": "Admin123!"
    })
    adm_headers = {"Authorization": f"Bearer {res_adm.json()['access_token']}"}
    models_res = client.get("/api/v1/admin/models", headers=adm_headers)
    assert models_res.status_code == 200
    assert len(models_res.json()) == 5
    assert any("Pneumonia" in m["model_name"] for m in models_res.json())
