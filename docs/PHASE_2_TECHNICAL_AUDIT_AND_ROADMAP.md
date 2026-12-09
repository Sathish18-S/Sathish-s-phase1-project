# COIS — Honest Technical Audit: Real Processing vs. Simulated/Synthetic Components & Phase 2 Roadmap

> **Purpose of This Document:** Provide a transparent, code-verified breakdown of what the **Clinical Orchestration Intelligence System (COIS)** actually computes today versus what uses synthetic data, rule engines, or simulation—and map out the exact engineering steps needed to align your **Phase 2 implementation & report** with your **Phase 1 report** (`PROJECT_REPORT_ABSTRACT_AND_INTRODUCTION.md` and `PROJECT_REPORT_CHAPTER_3_SYSTEM_ANALYSIS.md`).

---

## 1. Is It Real or Fake? — Component-by-Component Truth Table

**Short answer:** The software architecture, API, database persistence, authentication/RBAC, ML inference, and Grad-CAM gradient computation are **real working code**, **NOT** fake hardcoded UI responses. **However**, the *training datasets* behind the ML models are **synthetic** (generated from mathematical clinical formulas), **Tesseract OCR** is not installed on this machine's PATH (so image OCR falls back unless Tesseract is installed), and the **live ICU telemetry ward** uses simulated vital-sign micro-fluctuations around fixed baseline patients.

| Module / Feature | What It Really Runs Today | Real vs. Synthetic / Rule-Based | Source Files |
| :--- | :--- | :--- | :--- |
| **4 Tabular Disease Predictors** (Diabetes, Heart, CKD, Liver) | Loads real `StandardScaler` + `RandomForestClassifier` (`.joblib`) artifacts and runs `predict()` & `predict_proba()` on user inputs; persists `Prediction` & `AIExplanation` to SQLite/PostgreSQL. | **Real ML inference**, trained on **synthetic CSV datasets** (`n=1000–1200`) generated via Gaussian/exponential sampling and logistic (`logit`) probability formulas in `train_disease_models.py`. | `scripts/train_disease_models.py`, `datasets/*.csv`, `backend/app/agents/disease_prediction_agent.py` |
| **Chest X-Ray Pneumonia CNN + Grad-CAM** | Runs a real PyTorch `ResNet18` (`pneumonia_resnet18.pt`) forward pass, computes `layer4` activations and backward gradients (`output[:, 1].backward()`), and overlays an OpenCV `COLORMAP_JET` heatmap onto the uploaded radiograph. | **Real PyTorch inference + real Grad-CAM math**, trained on **500 synthetic X-ray-like numpy images** (bright squares + dark patches), not real NIH/Kermany hospital radiographs. | `scripts/train_pneumonia_model.py`, `backend/app/imaging/xray_model.py`, `backend/app/agents/medical_image_agent.py` |
| **Tabular XAI (Explainability Agent)** | Reads `feature_importances` from `*_metrics.json` and scales them by a simple threshold (`1.2` if `val > 100` else `0.8`), labeling them `"SHAP-Equivalent"`. | **Heuristic feature weighting** (not true Shapley/TreeSHAP per-sample values). | `backend/app/agents/explainability_agent.py` |
| **Medical Report OCR & Parser** | Extracts embedded text from text-based PDFs using `PyPDF2`, attempts `pytesseract.image_to_string()` on images, and parses 16 biomarkers via regex against adult reference intervals. | **Real PDF text extraction + regex parser**, **but** `tesseract.exe` is **not installed** on this system (`shutil.which("tesseract") == None`). Scanned image uploads (`.png`/`.jpg`) hit the fallback string unless Tesseract is installed; also no OpenCV deskewing/binarization is applied yet. | `backend/app/nlp/report_parser.py` |
| **Symptom Analysis Agent (Agent 2)** | Matches free-text/lists against 7 emergency red-flag phrases and 5 specialty keyword dictionaries to compute urgency tier and score (`1.0–9.5`). | **Deterministic keyword/rule engine** (not an NLP/transformer model). | `backend/app/agents/symptom_analysis_agent.py` |
| **Drug Interaction Agent (Agent 8)** | Performs pairwise substring matching against 10 curated clinical drug-drug interaction pairs (`CRITICAL`, `MAJOR`, `MODERATE`). | **Curated rule lookup** (10 pairs in memory; the `DrugInteraction` / `Medication` DB tables are not queried yet). | `backend/app/agents/drug_interaction_agent.py` |
| **Treatment Support & Health Chat** | `TreatmentSupportAgent` returns static consensus guideline dictionaries (ADA, ACC/AHA, KDIGO, IDSA, AASLD). `/ai/chat` uses keyword checks (`chest pain`, `diabetes`, `blood pressure`, `pneumonia`, `kidney`) + generic fallback. | **Static guideline lookup & rule-based chatbot** (no LLM or RAG yet). | `backend/app/agents/treatment_support_agent.py`, `backend/app/routers/ai.py` |
| **Master Clinical Orchestration (Agent 10)** | Queries real DB records (`PatientProfile`, `LabResult`, `Prediction`, `MedicalImage`, `Prescription`), runs Agents 1, 2, 7, 8, 9, computes additive risk tier, and saves `ClinicalOrchestration` for mandatory Doctor sign-off (`APPROVED`/`REJECTED`/`MODIFIED`). | **Real multi-agent DB pipeline + real workflow**, using rule-based risk aggregation (`risk_score`). | `backend/app/agents/clinical_orchestration_agent.py`, `backend/app/routers/orchestration.py` |
| **Live Bedside Telemetry & Clinical Decision Guide** | Computes **real Royal College of Physicians NEWS2 scores** on vital signs, tracks action checklists and doctor roster status in memory. | **Simulated patient vital streams** (6 hardcoded in-memory patients in `MonitoringService` with random micro-fluctuations; resets on server restart). | `backend/app/services/monitoring_service.py`, `backend/app/services/clinical_guide_service.py` |
| **Auth, RBAC, Audit Trail, Notifications** | Real bcrypt password hashing, JWT tokens, role guards (`PATIENT`, `DOCTOR`, `ADMIN`), patient data isolation, and immutable DB `AuditLog` entries. | **100% Real** production-style backend engineering. | `backend/app/security.py`, `backend/app/services/audit_service.py`, `backend/app/routers/*.py` |

---

## 2. Dataset Check & Cleanup Already Performed

During verification of `datasets/`:
- `datasets/diabetes_dataset.csv`: 1,200 synthetic rows (`glucose, blood_pressure, skin_thickness, insulin, bmi, dpf, age, outcome`)
- `datasets/heart_disease_dataset.csv`: 1,200 synthetic rows (`age, sex, chest_pain_type, resting_bp, cholesterol, fasting_bs, resting_ecg, max_hr, exercise_angina, oldpeak, st_slope, target`)
- `datasets/ckd_dataset.csv`: 1,000 synthetic rows (`age, blood_pressure, specific_gravity, albumin, sugar, blood_glucose_random, blood_urea, serum_creatinine, sodium, potassium, hemoglobin, classification`)
- `datasets/liver_dataset.csv`: 1,100 synthetic rows — **fixed a corrupted first column header** (`check whether everything is working perfectly...` -> `age`).

> **Important note on accuracy claims:** Because the current tabular models were trained on synthetic logit-generated data (`roc_auc` ~0.97–0.985) and ResNet18 was trained on synthetic rectangles (`accuracy: 1.0`), those metrics **only reflect synthetic data**, NOT real hospital clinical performance. You should state this clearly in your defense/viva and retrain on real public benchmark datasets for Phase 2.

---

## 3. Gaps Between Your Phase 1 Report and Current Code

Comparing your Phase 1 chapters (`PROJECT_REPORT_ABSTRACT_AND_INTRODUCTION.md` and `PROJECT_REPORT_CHAPTER_3_SYSTEM_ANALYSIS.md`) against the current codebase highlights 7 specific gaps:

1. **Real Benchmark Datasets vs. Synthetic Generators**
   - *Phase 1 claim:* Models trained on verified clinical benchmark datasets (PIMA, Cleveland, UCI CKD, ILPD, Chest X-Ray Pneumonia).
   - *Current code:* Trained on synthetic CSVs/images generated in `scripts/`.
2. **True SHAP Explainability vs. Heuristic Multiplier**
   - *Phase 1 / Overview claim:* SHAP-equivalent feature attribution showing positive/negative feature contributions.
   - *Current code:* `ExplainabilityAgent` multiplies global `feature_importances` by `1.2` or `0.8` depending on whether `val > 100` (which breaks for low-scale features like `creatinine = 3.5` or `hba1c = 8.5`).
3. **OCR Image Preprocessing & Tesseract Dependency**
   - *Phase 1 claim:* Computer vision preprocessing pipeline (deskewing, noise filtering, adaptive binarization) + Tesseract OCR on scanned physical lab reports and prescriptions.
   - *Current code:* `report_parser.py` calls `pytesseract` directly without OpenCV preprocessing, and `tesseract.exe` is not installed on Windows PATH. Also, medication names are not yet extracted from prescription images.
4. **Automated SOAP Note Generation from Orchestration Briefs**
   - *Phase 1 claim:* *"Automated clinical synthesis module that transforms multi-modal agent outputs into standard Subjective, Objective, Assessment, and Plan (SOAP) clinical briefs."*
   - *Current code:* `ClinicalNote` (SOAP) exists in DB and Doctors can manually write SOAP notes in `PatientDetailView.jsx`, **but** Agent 10 generates an `executive_summary` text block rather than auto-populating a structured SOAP draft (`Subjective`, `Objective`, `Assessment`, `Plan`) for one-click physician review/signing.
5. **Agent Count Consistency in Documentation**
   - *Phase 1 report:* Chapter 1 & 3 mention **5** specialized agents (`Symptom`, `Disease`, `DDI`, `Treatment`, `Follow-Up`) + OCR + Grad-CAM.
   - *Actual codebase & Overview:* Implements **10** agents (`PatientIntakeAgent`, `SymptomAnalysisAgent`, `MedicalReportAgent`, `DiseasePredictionAgent`, `MedicalImageAgent`, `ExplainabilityAgent`, `TreatmentSupportAgent`, `DrugInteractionAgent`, `FollowUpAgent`, `ClinicalOrchestrationAgent`). Update your Phase 2 chapters so the report matches the 10-agent implementation!
6. **Drug Interaction Database Integration**
   - *Current code:* `DrugInteractionAgent` only checks 10 hardcoded pairs in Python instead of querying the `DrugInteraction` table or checking patient allergies / renal contraindications (e.g., Penicillin allergy or high Creatinine + Metformin/NSAIDs).
7. **Persistent Ward Telemetry & Clinical Guide State**
   - *Current code:* `MonitoringService` and `ClinicalGuideService` store beds, vitals, doctor roster statuses, and bedside checklists in Python memory, not in SQLite/PostgreSQL.

---

## 4. Prioritized Phase 2 Action Plan (What You Should Do Next)

### Priority 1 — Retrain on Real Public Medical Datasets (Crucial for Academic Credibility)
1. **Tabular Datasets (UCI / Kaggle):**
   - Download real CSVs into `datasets/real/`:
     - PIMA Indians Diabetes (`diabetes.csv`, 768 rows)
     - Cleveland Heart Disease (`heart.csv`, 303 rows)
     - UCI Chronic Kidney Disease (`kidney_disease.csv`, 400 rows — handle missing values with `SimpleImputer`)
     - Indian Liver Patient Dataset (`indian_liver_patient.csv`, 583 rows)
   - Update `scripts/train_disease_models.py` to load real CSVs, run 5-fold Stratified Cross-Validation, handle class imbalance (`class_weight="balanced"`), and save real test-set metrics & confusion matrices to `backend/ml_artifacts/*_metrics.json`.
2. **Chest X-Ray Pneumonia Dataset (Kaggle / Kermany):**
   - Download the **Chest X-Ray Images (Pneumonia)** dataset (`5,856` real pediatric AP chest radiographs: `NORMAL` vs `PNEUMONIA`).
   - Update `scripts/train_pneumonia_model.py` to load `ImageFolder` from the real train/val/test directories, unfreeze `layer4` + `fc` for fine-tuning, train with `CrossEntropyLoss` (with class weights), and save genuine test ROC-AUC, sensitivity, specificity, and confusion matrix to `pneumonia_metrics.json`.

### Priority 2 — Upgrade XAI to Real `shap.TreeExplainer`
- Add `shap` to `backend/requirements.txt`.
- In `backend/app/agents/explainability_agent.py`, replace the `val > 100` heuristic with `shap.TreeExplainer(model).shap_values(X_scaled)` for the specific patient sample!
- Return exact signed per-feature SHAP contributions (`+` increases risk, `-` lowers risk) and display a true waterfall/bar chart in `DiseasePredictionView.jsx`.

### Priority 3 — Make OCR Work Reliably on Scanned Images & Prescriptions
1. Install **Tesseract OCR** (`tesseract-ocr` for Windows + add to `PATH`, and `apt-get install -y tesseract-ocr poppler-utils` inside `docker/Dockerfile.backend`).
2. Add OpenCV preprocessing in `backend/app/nlp/report_parser.py` (grayscale conversion, Gaussian/median denoising, deskewing, CLAHE/adaptive thresholding) before calling `pytesseract.image_to_string()`.
3. Add scanned-PDF rasterization (`pdf2image` or `pypdfium2`) so image-only PDFs are OCR'd automatically when `PyPDF2` returns empty text.
4. Add prescription medication extraction regex/lexicon matching so uploaded prescriptions auto-populate medications for `DrugInteractionAgent`.

### Priority 4 — Auto-Generate Structured SOAP Drafts & Allergy/Renal-Aware DDI
1. In `ClinicalOrchestrationAgent` (`clinical_orchestration_agent.py`), auto-generate structured `soap_draft` (`subjective`, `objective`, `assessment`, `plan`) from the 9 upstream agents and allow the Doctor to review/edit/sign it directly into `ClinicalNote` from `AIReviewQueue.jsx` or `PatientDetailView.jsx`.
2. Upgrade `DrugInteractionAgent` to seed and query the SQLAlchemy `DrugInteraction` table (~50–100 clinically verified pairs) and cross-check `PatientProfile.allergies` + abnormal `Creatinine`/`eGFR` values.

### Priority 5 — Align Phase 2 Report Documentation
- Update your final project report chapters (System Design, Implementation, Results & Discussion) to:
  - Present the **10-agent architecture** consistently.
  - Show **real-dataset evaluation tables** (Accuracy, Precision, Recall, Specificity, F1, ROC-AUC, Confusion Matrices) and **before/after Grad-CAM examples** on real `NORMAL` vs. `PNEUMONIA` radiographs.
  - Document **OCR extraction accuracy** tested on sample PDF and photographed lab reports.
  - Include screenshots of the Patient, Doctor (Bedside Telemetry, Acuity Triage, Clinical Decision Guide, AI Review Queue), and Admin portals.
