# Test doctor workflow - review patient data and make clinical decisions
import requests
import json

BASE = 'http://localhost:8000/api/v1'

# 1. Login as doctor
print('=== 1. DOCTOR LOGIN ===')
r = requests.post(f'{BASE}/auth/login', json={'email': 'doctor@cois.health', 'password': 'Doctor123!'})
doctor_token = r.json()['access_token']
doctor_headers = {'Authorization': f'Bearer {doctor_token}'}
print(f'Doctor token: {doctor_token[:20]}...')

# 2. Doctor dashboard - see pending AI reviews
print('\n=== 2. DOCTOR DASHBOARD ===')
r = requests.get(f'{BASE}/doctors/dashboard', headers=doctor_headers)
print(f'Dashboard status: {r.status_code}')
if r.status_code == 200:
    dash = r.json()
    print(f'Doctor: {dash["doctor_name"]} ({dash["specialization"]})')
    print(f'Pending AI Reviews: {dash["pending_ai_reviews"]}')
    print(f'Priority Queue: {len(dash["priority_review_queue"])} cases')
    for case in dash['priority_review_queue']:
        print(f'  - Patient: {case["patient_name"]}, Risk: {case["risk_level"]}, Orch ID: {case["orchestration_id"]}')

# 3. Doctor views patient detail (patient 1 - Robert Miller)
print('\n=== 3. DOCTOR VIEWS PATIENT 1 DETAIL ===')
r = requests.get(f'{BASE}/doctors/patients/1', headers=doctor_headers)
print(f'Patient detail status: {r.status_code}')
if r.status_code == 200:
    patient = r.json()
    print(f'Patient: {patient["patient"]["name"]}')
    print(f'Lab Results: {len(patient["lab_results"])}')
    print(f'Predictions: {len(patient["predictions"])}')
    print(f'Orchestrations: {len(patient["orchestrations"])}')
    for pred in patient['predictions'][:3]:
        print(f'  - {pred["model"]}: {pred["label"]} ({pred["probability"]*100:.1f}%)')

# 4. Doctor runs orchestration for patient 1
print('\n=== 4. DOCTOR RUNS ORCHESTRATION FOR PATIENT 1 ===')
r = requests.post(f'{BASE}/orchestration/run', headers=doctor_headers, json={
    'patient_id': 1,
    'notes': 'Patient with elevated glucose, HbA1c, renal impairment - comprehensive assessment needed'
})
print(f'Orchestration status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    print(f'Orchestration ID: {result["orchestration_id"]}')
    print(f'Risk Level: {result["overall_risk_level"]}')
    print(f'SOAP Draft Generated: {result.get("soap_draft") is not None}')

# 5. Doctor views the orchestration with SOAP draft
orch_id = result['orchestration_id']
print(f'\n=== 5. DOCTOR VIEWS ORCHESTRATION {orch_id} ===')
r = requests.get(f'{BASE}/orchestration/{orch_id}', headers=doctor_headers)
print(f'Orchestration detail status: {r.status_code}')
if r.status_code == 200:
    orch = r.json()
    print(f'Risk: {orch["overall_risk_level"]}')
    print(f'SOAP Draft: {orch["soap_draft"] is not None}')
    if orch.get('soap_draft'):
        soap = orch['soap_draft']
        print(f'  Subjective: {soap.get("subjective", "")[:80]}...')
        print(f'  Objective: {soap.get("objective", "")[:80]}...')
        print(f'  Assessment: {soap.get("assessment", "")[:80]}...')
        print(f'  Plan: {soap.get("plan", "")[:80]}...')

# 6. Doctor signs off with commit_to_soap=true
print(f'\n=== 6. DOCTOR SIGNS OFF ORCHESTRATION {orch_id} (COMMIT TO SOAP) ===')
r = requests.post(f'{BASE}/orchestration/{orch_id}/sign-off', headers=doctor_headers, json={
    'orchestration_id': orch_id,
    'status': 'APPROVED',
    'doctor_decision_notes': 'Clinical assessment confirmed. Patient requires close glucose monitoring and renal function follow-up.',
    'commit_to_soap': True
})
print(f'Sign-off status: {r.status_code}')
if r.status_code == 200:
    result = r.json()
    print(f'Status: {result["status"]}')
    print(f'Committed SOAP: {result["committed_soap"]}')
    if result.get('created_records'):
        print(f'Clinical Note ID: {result["created_records"].get("clinical_note_id")}')
        print(f'Follow-up ID: {result["created_records"].get("followup_id")}')

# 7. Doctor checks follow-ups
print('\n=== 7. DOCTOR CHECKS FOLLOW-UPS ===')
r = requests.get(f'{BASE}/doctors/follow-ups', headers=doctor_headers)
print(f'Follow-ups status: {r.status_code}')
if r.status_code == 200:
    followups = r.json()
    print(f'Total Follow-ups: {len(followups)}')
    for fu in followups:
        print(f'  - Patient: {fu["patient_name"]}, Priority: {fu["priority"]}, Status: {fu["status"]}, Plan: {fu["plan_details"][:60]}...')

# 8. Doctor updates follow-up status
if followups:
    fu_id = followups[-1]['id']
    print(f'\n=== 8. DOCTOR UPDATES FOLLOW-UP {fu_id} TO COMPLETED ===')
    r = requests.put(f'{BASE}/doctors/follow-ups/{fu_id}', headers=doctor_headers, json={
        'status': 'COMPLETED',
        'completed_date': '2026-12-08'
    })
    print(f'Update status: {r.status_code}')
    if r.status_code == 200:
        result = r.json()
        print(f'Updated: {result["follow_up"]["status"]}, Completed: {result["follow_up"]["completed_date"]}')