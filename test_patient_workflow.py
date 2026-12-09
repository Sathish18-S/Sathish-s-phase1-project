# Test full patient -> doctor workflow
import requests
import json
import io
import os

BASE = 'http://localhost:8000/api/v1'

# 1. Login as patient
print('=== 1. PATIENT LOGIN ===')
r = requests.post(f'{BASE}/auth/login', json={'email': 'patient@cois.health', 'password': 'Patient123!'})
patient_token = r.json()['access_token']
patient_headers = {'Authorization': f'Bearer {patient_token}'}
print(f'Patient token: {patient_token[:20]}...')

# 2. Patient uploads a lab report
print('\n=== 2. PATIENT UPLOADS LAB REPORT ===')
from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font('Arial', 'B', 16)
pdf.cell(40, 10, 'COMPREHENSIVE METABOLIC PANEL')
pdf.ln(15)
pdf.set_font('Arial', '', 12)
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
print(f'Upload status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    print(f'Extracted {result["analysis"]["total_parameters_extracted"]} biomarkers')
    print(f'Abnormal: {result["analysis"]["abnormal_count"]}')

# 3. Patient runs disease prediction
print('\n=== 3. PATIENT RUNS DIABETES PREDICTION ===')
r = requests.post(f'{BASE}/ai/predict', headers=patient_headers, json={
    'patient_id': 1,
    'disease_type': 'diabetes',
    'features': {
        'pregnancies': 6,
        'glucose': 185,
        'blood_pressure': 88,
        'skin_thickness': 29,
        'insulin': 0,
        'bmi': 31.2,
        'diabetes_pedigree_function': 0.47,
        'age': 54
    }
})
print(f'Prediction status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    pred = result['prediction']
    print(f'Diabetes Risk: {pred["prediction_label"]} ({pred["probability"]*100:.1f}%)')
    print(f'Urgency: {pred["clinical_urgency"]}')

# 4. Patient uploads X-ray
print('\n=== 4. PATIENT UPLOADS CHEST X-RAY ===')
xray_path = os.path.join(os.path.dirname(__file__), 'datasets', 'real', 'chest_xray', 'test', 'PNEUMONIA', 'test_pneumonia_00234.jpg')
if os.path.exists(xray_path):
    with open(xray_path, 'rb') as f:
        files = {'file': ('chest_xray.jpg', f, 'image/jpeg')}
        data = {'patient_id': '1'}
        r = requests.post(f'{BASE}/ai/xray', headers=patient_headers, files=files, data=data)
    print(f'X-ray status: {r.status_code}')
    if r.status_code == 200:
        result = r.json()
        print(f'X-ray Finding: {result["analysis"]["prediction_label"]} ({result["analysis"]["probability"]*100:.1f}%)')
else:
    print('X-ray test file not found')

# 5. Patient checks summary
print('\n=== 5. PATIENT SUMMARY ===')
r = requests.get(f'{BASE}/patients/summary', headers=patient_headers)
print(f'Summary status: {r.status_code}')
if r.status_code == 200:
    summary = r.json()
    print(f'Total Reports: {summary["total_reports"]}')
    print(f'Total Predictions: {summary["total_predictions"]}')
    print(f'Active Meds: {summary["active_medications_count"]}')
    print(f'Recent Predictions: {len(summary["recent_predictions"])}')