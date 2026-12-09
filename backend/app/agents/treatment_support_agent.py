from typing import Dict, Any, List, Optional

class TreatmentSupportAgent:
    """
    Agent 7: Treatment Support Agent
    Provides evidence-aligned clinical management guidelines (ADA, ACC/AHA, KDIGO, GOLD)
    strictly framed as physician-reviewed clinical decision support.
    """ 
    def __init__(self):
        self.name = "TreatmentSupportAgent"
        self.version = "1.0.0"

        # Evidence-based guideline repository
        self.guidelines = {
            "diabetes": {
                "organization": "American Diabetes Association (ADA 2024 Standards of Care)",
                "first_line_considerations": [
                    "Lifestyle modifications: individualized medical nutrition therapy, 150 min/week aerobic exercise",
                    "Pharmacotherapy evaluation: Metformin as initial oral agent unless eGFR < 30 mL/min/1.73m²",
                    "Cardio-renal risk reduction: SGLT2 inhibitors or GLP-1 receptor agonists if ASCVD or CKD present"
                ],
                "monitoring_targets": "HbA1c < 7.0% for most non-pregnant adults; Fasting BG 80-130 mg/dL",
                "contraindication_alerts": "Review renal clearance before continuing Metformin if Serum Creatinine > 1.4 mg/dL"
            },
            "heart": {
                "organization": "American College of Cardiology / AHA Guidelines",
                "first_line_considerations": [
                    "Cardiovascular risk assessment & lipid-lowering therapy (moderate-to-high intensity statin)",
                    "Blood pressure optimization: ACE inhibitors, ARBs, or DHP Calcium Channel Blockers",
                    "Antiplatelet strategy: Low-dose Aspirin (81mg) if established CAD under clinician supervision",
                    "Dietary modification: Low-sodium DASH diet, smoking cessation, stress reduction"
                ],
                "monitoring_targets": "Target BP < 130/80 mmHg; LDL-C < 70 mg/dL in high-risk patients",
                "contraindication_alerts": "Monitor potassium and renal function with ACEi/ARB therapy"
            },
            "ckd": {
                "organization": "Kidney Disease: Improving Global Outcomes (KDIGO Guidelines)",
                "first_line_considerations": [
                    "Renin-angiotensin system blockade (ACEi or ARB) titrated to maximum tolerated dose for albuminuria",
                    "SGLT2 inhibitors to delay progression of chronic kidney disease",
                    "Dietary protein restriction (0.8 g/kg/day) in non-dialysis dependent CKD",
                    "Avoidance of nephrotoxic medications (NSAIDs, aminoglycosides, IV radiocontrast when possible)"
                ],
                "monitoring_targets": "eGFR and urine albumin-to-creatinine ratio every 3-6 months; Serum K+ monitoring",
                "contraindication_alerts": "Avoid NSAIDs (Ibuprofen, Naproxen); adjust drug dosages for reduced GFR"
            },
            "pneumonia": {
                "organization": "Infectious Diseases Society of America (IDSA/ATS Community-Acquired Pneumonia)",
                "first_line_considerations": [
                    "Evaluation for outpatient vs. inpatient admission using CURB-65 or Pneumonia Severity Index (PSI)",
                    "Empirical antimicrobial therapy tailored to local antibiogram (e.g. Amoxicillin/Clavulanate + Macrolide)",
                    "Supportive respiratory therapy: supplemental oxygen if SpO2 < 92%, hydration, antipyretics",
                    "Vaccination update (Pneumococcal conjugate, Influenza) post-resolution"
                ],
                "monitoring_targets": "Re-evaluation within 48-72 hours for clinical stabilization (defervescence, respiratory rate)",
                "contraindication_alerts": "Check for beta-lactam allergy before administering penicillin derivatives"
            },
            "liver": {
                "organization": "American Association for the Study of Liver Diseases (AASLD)",
                "first_line_considerations": [
                    "Complete cessation of alcohol consumption and hepatotoxic substances",
                    "Screening for viral hepatitis (HCV, HBV antibodies)",
                    "Review of all current prescription and OTC medications for hepatic metabolism",
                    "Abdominal ultrasound to evaluate hepatic parenchyma, biliary tree, and portal flow"
                ],
                "monitoring_targets": "Hepatic enzyme panel (ALT, AST, Total Bilirubin, Albumin, INR) monthly",
                "contraindication_alerts": "Limit Acetaminophen to < 2000mg/day or avoid completely in decompensated states"
            }
        }

    def generate_recommendations(
        self,
        condition: str,
        patient_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Synthesizes clinical guideline management recommendations."""
        cond_key = condition.lower()
        matched = self.guidelines.get(cond_key, self.guidelines.get("diabetes"))

        return {
            "agent": self.name,
            "version": self.version,
            "condition_evaluated": condition,
            "guideline_source": matched["organization"],
            "first_line_considerations": matched["first_line_considerations"],
            "monitoring_targets": matched["monitoring_targets"],
            "contraindication_alerts": matched["contraindication_alerts"],
            "mandatory_disclaimer": "Decision support only – requires qualified clinician review. Never autonomously prescribe."
        }
