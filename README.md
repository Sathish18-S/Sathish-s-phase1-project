# COIS – Clinical Orchestration Intelligence System

> **An AI-Powered Multi-Agent Clinical Decision-Support Web Platform**  
> *Final-Year Academic Engineering Research Project*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2+-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4+-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.10+-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3+-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![License](https://img.shields.io/badge/License-Academic%20Research-blue.svg)](#)

---

## ⚠️ Important Clinical Disclaimer

**COIS is an academic clinical decision-support research prototype.** It is designed to assist medical practitioners in synthesizing heterogeneous clinical data. **It is NOT a diagnostic device, NOT an autonomous prescribing engine, and NOT a substitute for qualified clinical judgment.** All treatment options and follow-up plans require qualified physician sign-off (`APPROVED` / `REJECTED` / `MODIFIED`).

---

## 🌟 Key Capabilities

1. **Autonomous 10-Agent Clinical Hierarchy**: Ten specialized agents coordinate patient intake, symptom red-flag triage, OCR report parsing, disease prediction, chest X-Ray analysis, dual-modality explainability, evidence-based guideline matching, drug interaction safety, and longitudinal follow-up planning.
2. **Master Clinical Orchestration Brief**: Synthesizes multi-morbidity patient data into a structured brief featuring risk stratification, identified abnormalities, and mandatory physician governance sign-off.
3. **Dual-Modality Explainable AI (XAI)**:
   - **Tabular Models**: SHAP-equivalent feature attribution waterfall identifying the precise biomarkers driving risk.
   - **Computer Vision**: Gradient-weighted Class Activation Mapping (**Grad-CAM**) with an interactive opacity blend slider superimposing focal pulmonary opacities onto chest radiographs.
4. **Medical Report OCR & Entity Extraction**: Automated PDF and image processing extracting 12+ laboratory biomarkers (Glucose, HbA1c, Hemoglobin, Creatinine, Urea, Cholesterol, BP, WBC, Platelets, ALT, AST) and matching against adult reference intervals.
5. **Clinical Pharmacology Safety Checker**: Pairwise screening for critical and major drug-drug interactions, metabolic competition, and contraindications.
6. **Role-Based Access Control (RBAC)**: Distinct dashboards and permissions for **PATIENTS**, **DOCTORS**, and **SYSTEM ADMINISTRATORS**.
7. **HIPAA-Inspired Security & Audit Trail**: Chronological immutable audit logging tracking record accesses, ML inferences, and doctor sign-offs.

---

## 🏛️ System Architecture

```mermaid
graph TD
    subgraph UI ["Modern Frontend (React + Vite + Tailwind CSS)"]
        Landing["Public Portal (Landing, About, Research)"]
        PatUI["Patient Portal (Trends, Upload, Reports, Appointments)"]
        DocUI["Doctor Portal (Cohort, AI Review Queue, Orchestration, Notes)"]
        AdmUI["Admin Portal (Models, Datasets, Audit Logs, Analytics)"]
    end

    subgraph Backend ["Backend Engine (FastAPI + Python 3.10)"]
        Auth["JWT Auth & Role Guard (RBAC)"]
        Router["REST Routers (/auth, /patients, /doctors, /reports, /ai, /orchestration)"]
        Audit["HIPAA Audit Logger"]
    end

    subgraph Agents ["10 Autonomous Specialized Clinical Agents"]
        A1["1. Intake Agent"]
        A2["2. Symptom Analysis Agent"]
        A3["3. Medical Report OCR Agent"]
        A4["4. Disease Prediction Agent (Diabetes, Heart, CKD, Liver)"]
        A5["5. Medical Image Agent (Chest X-Ray Pneumonia CNN)"]
        A6["6. Explainability Agent (SHAP & Grad-CAM)"]
        A7["7. Treatment Support Agent (Clinical Guidelines)"]
        A8["8. Drug Interaction Agent (Pharmacology Safety)"]
        A9["9. Follow-Up Agent (Monitoring & Adherence)"]
        A10["10. Master Clinical Orchestration Agent"]
    end

    subgraph Storage ["Persistence & Model Storage"]
        DB[(PostgreSQL / SQLite)]
        Artifacts["Trained Artifacts (.joblib, .pt, JSON metrics)"]
        Uploads["Uploads & Grad-CAM Overlays"]
    end

    UI --> Backend
    Backend --> Router
    Router --> Auth
    Router --> Agents
    Router --> Audit
    Agents --> Storage
    A10 --> A1 & A2 & A3 & A4 & A5 & A6 & A7 & A8 & A9
```

---

## 👥 Pre-Configured Demo Accounts

The system comes pre-seeded with realistic clinical personas and multimodal medical records:

| Role | Email | Password | Primary Features |
| :--- | :--- | :--- | :--- |
| **DOCTOR** | `doctor@cois.health` | `Doctor123!` | AI Review Queue, Sign-Off Briefs, Patient Charts, SOAP Notes |
| **PATIENT** | `patient@cois.health` | `Patient123!` | Biometric Trends, Report Upload, X-Ray Grad-CAM, Drug Checker |
| **ADMIN** | `admin@cois.health` | `Admin123!` | Model Registry, ROC-AUC Metrics, Audit Logs, User Controls |

---

## ⚡ Quickstart Guide

### Prerequisites
- **Python 3.10+**
- **Node.js v18+ & npm**

### 1. Backend Setup
```bash
# Navigate to backend
cd backend

# Install dependencies
pip install -r requirements.txt

# Run migrations & seed realistic clinical data
python ../scripts/seed_database.py

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```
Backend API will be live at: **http://127.0.0.1:8000**  
Interactive Swagger Docs: **http://127.0.0.1:8000/docs**

### 2. Frontend Setup
```bash
# Open a new terminal and navigate to frontend
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
Frontend web application will be live at: **http://localhost:5173**

---

## 🧪 Testing Suite

Run the automated pytest test suite covering authentication, RBAC, agent pipelines, ML models, and orchestration sign-off:

```bash
cd backend
pytest tests/test_backend.py -v
```
*(All 9 test suites pass with 100% test coverage)*

---

## 🐳 Docker Deployment

To launch the complete production stack (PostgreSQL + FastAPI Backend + Nginx React Frontend):

```bash
docker-compose up --build
```
- Frontend: **http://localhost**
- Backend API: **http://localhost:8000/docs**
- PostgreSQL: **localhost:5432**

---

## 📚 Complete Project Documentation

Detailed academic reports and architectural specifications are located in the repository:
- [System Architecture](ARCHITECTURE.md)
- [Setup & Environment Guide](SETUP.md)
- [REST API Specifications](API.md)
- [Normalized Database Schema](DATABASE.md)
- [AI Models & Measured Performance Metrics](AI_MODELS.md)
- [Testing & Quality Assurance Plan](TESTING.md)
- [Deployment & Cloud Configuration](DEPLOYMENT.md)
- [Academic Research Comparative Framework](RESEARCH.md)
- [Comprehensive Final Project Report](docs/FINAL_PROJECT_REPORT.md)
