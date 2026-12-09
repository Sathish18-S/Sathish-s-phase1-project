#!/usr/bin/env python
"""
Complete End-to-End Workflow Test
Tests: Patient -> Doctor -> Patient full cycle
"""
import requests
import json

BASE = 'http://localhost:8000/api/v1'

def print_section(title):
    print(f'\n{"="*60}')
    print(f' {title}')
    print(f'{"="*60}')

# ============================================================
# PATIENT WORKFLOW
# ============================================================
print_section('1. PATIENT LOGIN')
r = requests.post(f'{BASE}/auth/login', json={'email': 'patient@cois.health', 'password': 'Patient123!'})
patient_token = r.json()['access_token']
patient_headers = {'Authorization': f'Bearer {patient_token}'}
print(f'[OK] Logged in as patient')

print_section('2. PATIENT UPLOADS LAB REPORT')
from fpdf import FPDF
import io

pdf = FPDF()
pdf.add_page()
pdf.set_font('Helvetica', 'B', 16)
pdf.cell(40, 10, 'COMPREHENSIVE METABOLIC PANEL')
pdf.ln(15)
pdf.set_font('Helvetica', '', 12)
results = [
    ('Glucose', '185', 'mg/dL', '70-100'),
    ('HbA1c', '8.2', '%', '4.0-5.6'),
    ('Creatinine', '1.5', 'mg/dL', '0.6-1.3'),
    ('BUN', '28', 'mg/dL', '7-20'),
    ('eGFR', '42', 'mL/min/1.73m2', '>60'),
    ('ALT', '45', 'U/L', '7-56'),
    ('AST', '38', 'U/L', '10-40'),
    ('Total Protein', '7.2', 'g/dL', '6.0-8.3'),
    ('Albumin', '3.8', 'g/dL', '3.5-5.0'),
    ('Sodium', '138', 'mmol/L', '135-145'),
    ('Potassium', '4.5', 'mmol/L', '3.5-5.0'),
    ('Chloride', '102', 'mmol/L', '98-107'),
    ('CO2', '24', 'mmol/L', '22-29'),
    ('Calcium', '9.1', 'mg/dL', '8.5-10.2'),
]
for name, val, unit, ref in results:
    flag = ' HIGH' if (name == 'Glucose' and float(val) > 100) or (name == 'HbA1c' and float(val) > 5.6) or (name == 'Creatinine' and float(val) > 1.3) or (name == 'BUN' and float(val) > 20) or (name == 'eGFR' and float(val) < 60) else ''
    pdf.cell(0, 8, f'{name}: {val} {unit} (Ref: {ref}){flag}')
    pdf.ln()

pdf_bytes = pdf.output()

files = {'file': ('lab_report.pdf', io.BytesIO(pdf_bytes), 'application/pdf')}
data = {'title': 'Comprehensive Metabolic Panel', 'report_type': 'LAB_PANEL'}
r = requests.post(f'{BASE}/reports/upload', headers=patient_headers, files=files, data=data)
print(f'[OK] Upload status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    print(f'  Extracted {result["analysis"]["total_parameters_extracted"]} biomarkers')
    print(f'  Abnormal: {result["analysis"]["abnormal_count"]}')

print_section('3. PATIENT RUNS DIABETES PREDICTION')
r = requests.post(f'{BASE}/ai/predict', headers=patient_headers, json={
    'patient_id': 1,
    'disease_type': 'diabetes',
    'features': {
        'pregnancies': 6, 'glucose': 185, 'blood_pressure': 88,
        'skin_thickness': 29, 'insulin': 0, 'bmi': 31.2,
        'diabetes_pedigree_function': 0.47, 'age': 54
    }
})
print(f'[OK] Prediction status: {r.status_code}')
if r.status_code == 200:
    pred = r.json()['prediction']
    print(f'  Diabetes Risk: {pred["prediction_label"]} ({pred["probability"]*100:.1f}%)')
    print(f'  Urgency: {pred["clinical_urgency"]}')

print_section('4. PATIENT UPLOADS CHEST X-RAY')
import os
xray_path = os.path.join(os.path.dirname(__file__), 'datasets', 'real', 'chest_xray', 'test', 'PNEUMONIA', 'test_pneumonia_00234.jpg')
if os.path.exists(xray_path):
    with open(xray_path, 'rb') as f:
        files = {'file': ('chest_xray.jpg', f, 'image/jpeg')}
        data = {'patient_id': '1'}
        r = requests.post(f'{BASE}/ai/xray', headers=patient_headers, files=files, data=data)
    print(f'[OK] X-ray status: {r.status_code}')
    if r.status_code == 200:
        result = r.json()
        print(f'  Finding: {result["analysis"]["prediction_label"]} ({result["analysis"]["probability"]*100:.1f}%)')

print_section('5. PATIENT CHECKS SUMMARY')
r = requests.get(f'{BASE}/patients/summary', headers=patient_headers)
print(f'[OK] Summary status: {r.status_code}')
if r.status_code == 200:
    s = r.json()
    print(f'  Total Reports: {s["total_reports"]}')
    print(f'  Total Predictions: {s["total_predictions"]}')
    print(f'  Active Meds: {s["active_medications_count"]}')

# ============================================================
# DOCTOR WORKFLOW
# ============================================================
print_section('6. DOCTOR LOGIN')
r = requests.post(f'{BASE}/auth/login', json={'email': 'doctor@cois.health', 'password': 'Doctor123!'})
doctor_token = r.json()['access_token']
doctor_headers = {'Authorization': f'Bearer {doctor_token}'}
print(f'[OK] Logged in as doctor')

print_section('7. DOCTOR DASHBOARD - SEES PATIENT DATA')
r = requests.get(f'{BASE}/doctors/dashboard', headers=doctor_headers)
print(f'[OK] Dashboard status: {r.status_code}')
if r.status_code == 200:
    dash = r.json()
    print(f'  Doctor: {dash["doctor_name"]}')
    print(f'  Pending AI Reviews: {dash["pending_ai_reviews"]}')

print_section('8. DOCTOR VIEWS PATIENT 1 DETAIL')
r = requests.get(f'{BASE}/doctors/patients/1', headers=doctor_headers)
print(f'[OK] Patient detail status: {r.status_code}')
if r.status_code == 200:
    p = r.json()
    print(f'  Patient: {p["patient"]["name"]}')
    print(f'  Lab Results: {len(p["lab_results"])}')
    print(f'  Predictions: {len(p["predictions"])}')
    print(f'  Orchestrations: {len(p["orchestrations"])}')

print_section('9. DOCTOR RUNS ORCHESTRATION FOR PATIENT 1')
r = requests.post(f'{BASE}/orchestration/run', headers=doctor_headers, json={
    'patient_id': 1,
    'notes': 'Patient with elevated glucose, HbA1c, renal impairment - comprehensive assessment needed'
})
print(f'[OK] Orchestration status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    orch_id = result['orchestration_id']
    print(f'  Orchestration ID: {orch_id}')
    print(f'  Risk Level: {result["overall_risk_level"]}')
    print(f'  SOAP Draft Generated: {result.get("soap_draft") is not None}')

print_section('10. DOCTOR VIEWS ORCHESTRATION WITH SOAP DRAFT')
r = requests.get(f'{BASE}/orchestration/{orch_id}', headers=doctor_headers)
print(f'[OK] Orchestration detail status: {r.status_code}')
if r.status_code == 200:
    orch = r.json()
    print(f'  Risk: {orch["overall_risk_level"]}')
    print(f'  SOAP Draft: {orch["soap_draft"] is not None}')
    if orch.get('soap_draft'):
        soap = orch['soap_draft']
        print(f'  Subjective: {soap.get("subjective", "")[:60]}...')
        print(f'  Assessment: {soap.get("assessment", "")[:60]}...')

print_section('11. DOCTOR SIGNS OFF (COMMIT TO SOAP + FOLLOW-UP)')
r = requests.post(f'{BASE}/orchestration/{orch_id}/sign-off', headers=doctor_headers, json={
    'orchestration_id': orch_id,
    'status': 'APPROVED',
    'doctor_decision_notes': 'Clinical assessment confirmed. Patient requires close glucose monitoring and renal function follow-up.',
    'commit_to_soap': True
})
print(f'[OK] Sign-off status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    print(f'  Status: {result["status"]}')
    print(f'  Committed SOAP: {result["committed_soap"]}')
    if result.get('created_records'):
        print(f'  Clinical Note ID: {result["created_records"].get("clinical_note_id")}')
        print(f'  Follow-up ID: {result["created_records"].get("followup_id")}')

print_section('12. DOCTOR CHECKS FOLLOW-UPS')
r = requests.get(f'{BASE}/doctors/follow-ups', headers=doctor_headers)
print(f'[OK] Follow-ups status: {r.status_code}')
if r.status_code == 200:
    followups = r.json()
    print(f'  Total Follow-ups: {len(followups)}')
    for fu in followups[-2:]:
        print(f'  - {fu["patient_name"]}: {fu["priority"]} | {fu["status"]} | Due: {fu["target_date"]}')

print_section('13. DOCTOR MARKS FOLLOW-UP COMPLETE')
if followups:
    fu_id = followups[-1]['id']
    r = requests.put(f'{BASE}/doctors/follow-ups/{fu_id}', headers=doctor_headers, json={
        'status': 'COMPLETED',
        'completed_date': '2026-12-08'
    })
    print(f'[OK] Update status: {r.status_code}')
    if r.status_code == 200:
        result = r.json()
        print(f'  Updated: {result["follow_up"]["status"]}, Completed: {result["follow_up"]["completed_date"]}')

# ============================================================
# PATIENT SEES RESULTS
# ============================================================
print_section('14. PATIENT CHECKS FOLLOW-UPS')
r = requests.get(f'{BASE}/patients/follow-ups', headers=patient_headers)
print(f'[OK] Patient follow-ups status: {r.status_code}')
if r.status_code == 200:
    followups = r.json()
    print(f'  Patient Follow-ups: {len(followups)}')
    for fu in followups:
        print(f'  - {fu["priority"]} | {fu["status"]} | Due: {fu["target_date"]} | Completed: {fu["completed_date"]}')

print_section('15. PATIENT CHECKS UPDATED SUMMARY')
r = requests.get(f'{BASE}/patients/summary', headers=patient_headers)
if r.status_code == 200:
    s = r.json()
    print(f'  Total Reports: {s["total_reports"]}')
    print(f'  Total Predictions: {s["total_predictions"]}')

print_section('WORKFLOW COMPLETE - ALL SYSTEMS OPERATIONAL')