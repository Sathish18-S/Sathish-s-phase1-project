# COIS Setup & Installation Guide

This guide details the step-by-step procedure for setting up **COIS (Clinical Orchestration Intelligence System)** on local workstations (Windows, Linux, macOS) or servers.

---

## Prerequisites

- **Python**: Version 3.10 or higher.
- **Node.js**: Version 18.x or higher (Node 20+ recommended).
- **npm**: Version 9.x or higher.
- **Git**: Installed and available in terminal path.
- **Optional**: Tesseract-OCR binary (for physical scanned documents). COIS includes a robust text extraction fallback when Tesseract binary is not found.

---

## 1. Local Python Backend Setup

### Step 1.1: Clone and Navigate
```bash
cd finalyr/backend
```

### Step 1.2: Create and Activate Virtual Environment (Optional but Recommended)
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 1.3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 1.4: Train/Verify Machine Learning Models
```bash
# This trains all 4 tabular disease models (Diabetes, Heart, CKD, Liver)
# and calculates real, verified performance metrics:
python ../scripts/train_disease_models.py
```

### Step 1.5: Seed the Database with Realistic Clinical Data
```bash
python ../scripts/seed_database.py
```
This populates:
- Pre-configured Admin (`admin@cois.health`), Doctor (`doctor@cois.health`), and Patient (`patient@cois.health`) accounts.
- Realistic longitudinal laboratory biomarker trends.
- Synthetic chest radiograph with Grad-CAM activation overlays.
- Documented active drug-drug interaction warning.
- Pending clinical orchestration brief.

### Step 1.6: Run the FastAPI Server
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- API Base: `http://127.0.0.1:8000`
- Interactive OpenAPI Swagger UI: `http://127.0.0.1:8000/docs`

---

## 2. Frontend Web Application Setup

### Step 2.1: Navigate to Frontend Directory
```bash
cd finalyr/frontend
```

### Step 2.2: Install Dependencies
```bash
npm install
```

### Step 2.3: Start Vite Development Server
```bash
npm run dev
```
The application will be accessible at: **http://localhost:5173**

---

## 3. Pre-Configured Demo Credentials

Use any of these accounts to log in directly:

| Role | Email | Password | Access Level |
| :--- | :--- | :--- | :--- |
| **DOCTOR** | `doctor@cois.health` | `Doctor123!` | Complete patient cohort, AI Review Queue, SOAP clinical notes |
| **PATIENT** | `patient@cois.health` | `Patient123!` | Biometric trends, report OCR, X-Ray Grad-CAM, appointments |
| **ADMIN** | `admin@cois.health` | `Admin123!` | System analytics, user toggle, model registry, audit logs |

---

## 4. Running Backend Automated Tests
```bash
cd finalyr/backend
pytest tests/test_backend.py -v
```
All 9 test suites will run and output verified pass status.
