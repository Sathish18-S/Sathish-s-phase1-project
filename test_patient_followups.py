import requests
BASE = 'http://localhost:8000/api/v1'

# Patient login
r = requests.post(f'{BASE}/auth/login', json={'email': 'patient@cois.health', 'password': 'Patient123!'})
token = r.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Patient checks follow-ups
r = requests.get(f'{BASE}/patients/follow-ups', headers=headers)
print(f'Follow-ups status: {r.status_code}')
if r.status_code == 200:
    followups = r.json()
    print(f'Patient Follow-ups: {len(followups)}')
    for fu in followups:
        print(f'  - Priority: {fu["priority"]}, Status: {fu["status"]}, Plan: {fu["plan_details"][:60]}...')
        print(f'    Completed: {fu["completed_date"]}')

# Patient summary
r = requests.get(f'{BASE}/patients/summary', headers=headers)
print(f'\nSummary status: {r.status_code}')
if r.status_code == 200:
    summary = r.json()
    print(f'Total Reports: {summary["total_reports"]}')
    print(f'Total Predictions: {summary["total_predictions"]}')
    print(f'Recent Predictions: {len(summary["recent_predictions"])}')