from typing import Dict, Any, List

class ClinicalGuideService:
    """
    Step-by-Step Clinical Decision Guidance, Diagnostic Pathway & Hospital Resource Roster.
    Guides doctors with clear bedside checklists, stat diagnostic protocols, and targeted therapeutics.
    """
    def __init__(self):
        # Doctor Availability Roster
        self.doctors_roster = [
            {
                "id": 1,
                "name": "Dr. Sarah Rodriguez, MD",
                "specialty": "Cardiovascular & Intensive Care",
                "status": "AVAILABLE", # AVAILABLE | IN_CONSULTATION | IN_SURGERY | OFF_DUTY
                "current_patient": None,
                "ward": "Critical Care Unit",
                "phone": "Ext. 4102",
                "active_patients_count": 2
            },
            {
                "id": 2,
                "name": "Dr. Alex Chen, MD",
                "specialty": "Pulmonology & Respiratory Care",
                "status": "IN_CONSULTATION",
                "current_patient": "Eleanor Vance (Bed 4D)",
                "ward": "Pulmonology Intermediate",
                "phone": "Ext. 4108",
                "active_patients_count": 2
            },
            {
                "id": 3,
                "name": "Dr. Michael Patel, MD",
                "specialty": "Internal Medicine & Endocrinology",
                "status": "AVAILABLE",
                "current_patient": None,
                "ward": "Medical Observation Unit",
                "phone": "Ext. 4115",
                "active_patients_count": 2
            },
            {
                "id": 4,
                "name": "Dr. Elena Rostova, MD",
                "specialty": "Emergency Medicine Trauma",
                "status": "IN_SURGERY",
                "current_patient": "Trauma OR-2",
                "ward": "Emergency Department",
                "phone": "Ext. 4199",
                "active_patients_count": 3
            }
        ]

        # Hospital Critical Care Resources
        self.resources = {
            "icu_beds": {"total": 8, "occupied": 6, "available": 2},
            "stepdown_beds": {"total": 14, "occupied": 11, "available": 3},
            "ventilators": {"total": 6, "in_use": 4, "available": 2},
            "high_flow_cannulas": {"total": 10, "in_use": 6, "available": 4},
            "infusion_pumps": {"total": 24, "in_use": 18, "available": 6}
        }

        # Protocol checklist states per patient
        self.patient_actions_state = {}

    def get_clinical_pathway(self, syndrome: str, patient_name: str, news2_score: int) -> Dict[str, Any]:
        """Generates evidence-based, step-by-step physician decision guide tailored to the patient's acute syndrome."""
        if syndrome == "SEPTIC_SHOCK":
            return {
                "syndrome_title": "Septic Shock / Severe Bacterial Sepsis Protocol (Surviving Sepsis Bundle)",
                "acuity_alert": f"CRITICAL PHYSIOLOGICAL DECOMPENSATION (NEWS2: {news2_score}). Blood pressure < 90/60 mmHg with hyperthermia and tachycardia.",
                "immediate_bedside_actions": [
                    {"id": "act_1", "text": "Establish 2 large-bore peripheral IV access lines (16G or 18G) immediately", "urgency": "STAT", "done": False},
                    {"id": "act_2", "text": "Administer 30 mL/kg IV crystalloid bolus (Plasma-Lyte or Normal Saline) within first 60 mins", "urgency": "STAT", "done": False},
                    {"id": "act_3", "text": "Apply supplemental Oxygen via non-rebreather mask to titrate SpO2 >= 94%", "urgency": "HIGH", "done": False},
                    {"id": "act_4", "text": "Insert indwelling Foley catheter for strict hourly urinary output monitoring (> 0.5 mL/kg/h)", "urgency": "HIGH", "done": False}
                ],
                "stat_diagnostic_orders": [
                    {"code": "LAB_BC", "test": "Blood Cultures x 2 sets (prior to antibiotic initiation)", "priority": "STAT"},
                    {"code": "LAB_LACT", "test": "Point-of-Care Serum Lactate & Arterial Blood Gas (ABG)", "priority": "STAT"},
                    {"code": "LAB_CBC_CMP", "test": "CBC with Differential, Comprehensive Metabolic Panel, Coagulation (PT/INR/aPTT)", "priority": "STAT"},
                    {"code": "IMG_CXR", "test": "Portable Bedside Chest Radiograph (evaluate pulmonary septic focus)", "priority": "URGENT"}
                ],
                "pharmacotherapy": [
                    {
                        "drug": "Piperacillin-Tazobactam (Zosyn)",
                        "dosage": "4.5g IV piggyback every 6 hours",
                        "indication": "Broad-spectrum empiric coverage (start within 60 mins of triage)",
                        "safety_warning": "Dose adjustment required if eGFR < 50 mL/min."
                    },
                    {
                        "drug": "Norepinephrine (Levophed) Infusion",
                        "dosage": "0.05–0.3 mcg/kg/min IV infusion",
                        "indication": "First-line vasopressor if Mean Arterial Pressure (MAP) < 65 mmHg post-fluid challenge",
                        "safety_warning": "Central venous line preferred to avoid peripheral extravasation necrosis."
                    }
                ],
                "escalation_criteria": "If Mean Arterial Pressure (MAP) remains < 65 mmHg or Serum Lactate > 4.0 mmol/L after 30 mL/kg fluids, activate IMMEDIATE Medical ICU transfer & Arterial Line placement."
            }
        elif syndrome == "CARDIOGENIC_PULMONARY_EDEMA":
            return {
                "syndrome_title": "Acute Decompensated Heart Failure & Hypertensive Pulmonary Edema Pathway",
                "acuity_alert": f"HIGH RISK CARDIOPULMONARY OVERLOAD (NEWS2: {news2_score}). Tachypnea with elevated systemic vascular resistance (BP > 160/95 mmHg).",
                "immediate_bedside_actions": [
                    {"id": "act_1", "text": "Position patient in upright High-Fowler's position with legs dependent to reduce venous return", "urgency": "STAT", "done": False},
                    {"id": "act_2", "text": "Initiate non-invasive positive pressure ventilation (CPAP 5–10 cmH2O or BiPAP) to reduce work of breathing", "urgency": "STAT", "done": False},
                    {"id": "act_3", "text": "Continuous cardiac telemetry and automated BP cycling every 5 minutes", "urgency": "HIGH", "done": False}
                ],
                "stat_diagnostic_orders": [
                    {"code": "LAB_TROP", "test": "High-Sensitivity Cardiac Troponin-I (serial 0h, 2h)", "priority": "STAT"},
                    {"code": "LAB_BNP", "test": "NT-proBNP / B-Type Natriuretic Peptide", "priority": "STAT"},
                    {"code": "ECG_12", "test": "Stat 12-Lead Electrocardiogram (screen for acute ST-elevation or ischemia)", "priority": "STAT"},
                    {"code": "ECHO_POCUS", "test": "Bedside Cardiac & Lung POCUS (evaluate LVEF & B-lines / pulmonary edema)", "priority": "URGENT"}
                ],
                "pharmacotherapy": [
                    {
                        "drug": "IV Furosemide (Lasix)",
                        "dosage": "40–80 mg IV push slowly over 2 minutes",
                        "indication": "Rapid venous dilation and loop diuresis to relieve pulmonary congestion",
                        "safety_warning": "Check baseline potassium and renal creatinine before escalating."
                    },
                    {
                        "drug": "Sublingual Nitroglycerin / IV Infusion",
                        "dosage": "0.4 mg SL every 5 min or 10–100 mcg/min IV",
                        "indication": "Peripheral preload and afterload reduction in hypertensive crisis",
                        "safety_warning": "Hold if Systolic BP drops below 110 mmHg or recent PDE5 inhibitor use."
                    }
                ],
                "escalation_criteria": "If refractory hypoxemia (SpO2 < 90% on BiPAP) or cardiogenic shock ensues, prepare for endotracheal intubation and ICU transfer."
            }
        elif syndrome == "ACUTE_RESPIRATORY_FAILURE":
            return {
                "syndrome_title": "Severe COPD Exacerbation with Hypercapnic Respiratory Compromise",
                "acuity_alert": f"RESPIRATORY FATIGUE DETECTED (NEWS2: {news2_score}). Hypoxemia (SpO2 88%) with accessory muscle breathing and tachypnea.",
                "immediate_bedside_actions": [
                    {"id": "act_1", "text": "Controlled Oxygen therapy via Venturi mask targeted to strict SpO2 88–92% (avoid hyperoxic hypercapnia)", "urgency": "STAT", "done": False},
                    {"id": "act_2", "text": "Initiate early Non-Invasive Ventilation (NIV / BiPAP: IPAP 12 cmH2O, EPAP 4 cmH2O)", "urgency": "STAT", "done": False},
                    {"id": "act_3", "text": "Continuous capnography (EtCO2) and continuous pulse oximetry", "urgency": "HIGH", "done": False}
                ],
                "stat_diagnostic_orders": [
                    {"code": "LAB_ABG", "test": "Arterial Blood Gas (ABG) to evaluate pH and PaCO2 for acute respiratory acidosis", "priority": "STAT"},
                    {"code": "IMG_CXR", "test": "Portable Chest X-Ray (exclude pneumothorax, focal pneumonia, and pleural effusion)", "priority": "STAT"},
                    {"code": "LAB_SCL", "test": "Sputum Culture & Viral Respiratory Panel (Influenza, RSV, SARS-CoV-2)", "priority": "ROUTINE"}
                ],
                "pharmacotherapy": [
                    {
                        "drug": "Nebulized Ipratropium / Albuterol (Combivent / DuoNeb)",
                        "dosage": "0.5mg / 2.5mg nebulized with compressed air every 20 mins x 3 doses",
                        "indication": "Intensive dual bronchodilation",
                        "safety_warning": "Drive nebulizer with compressed medical air, NOT 100% O2."
                    },
                    {
                        "drug": "IV Methylprednisolone (Solu-Medrol)",
                        "dosage": "60 mg IV every 6 hours",
                        "indication": "Systemic corticosteroid anti-inflammatory therapy to reduce airway edema",
                        "safety_warning": "Monitor for acute hyperglycemia in diabetic patients."
                    }
                ],
                "escalation_criteria": "If pH < 7.25 or PaCO2 continues rising despite 1 hour of BiPAP, trigger Immediate Anesthesiology / ICU Intubation consult."
            }
        else:
            return {
                "syndrome_title": "Inpatient Clinical Pathway & Observation Protocol",
                "acuity_alert": f"HEMODYNAMICALLY STABLE (NEWS2: {news2_score}). Standard clinical monitoring active.",
                "immediate_bedside_actions": [
                    {"id": "act_1", "text": "Confirm vital signs stability and oral medication tolerance", "urgency": "ROUTINE", "done": True},
                    {"id": "act_2", "text": "Maintain IV maintenance hydration as clinically indicated", "urgency": "ROUTINE", "done": False},
                    {"id": "act_3", "text": "Assess surgical wound site / pain score on 1-10 numerical scale", "urgency": "ROUTINE", "done": False}
                ],
                "stat_diagnostic_orders": [
                    {"code": "LAB_ROUTINE", "test": "Morning Basic Metabolic Panel (electrolytes, BUN, Creatinine)", "priority": "ROUTINE"},
                    {"code": "LAB_CBC", "test": "Complete Blood Count post-op review", "priority": "ROUTINE"}
                ],
                "pharmacotherapy": [
                    {
                        "drug": "Paracetamol (Acetaminophen) IV/Oral",
                        "dosage": "1000 mg every 6 hours PRN mild-moderate pain",
                        "indication": "First-line multimodal analgesia",
                        "safety_warning": "Max 4000 mg/24h. Adjust down in hepatic impairment."
                    }
                ],
                "escalation_criteria": "Escalate to attending physician if NEWS2 increases by >= 2 points or patient reports sudden chest pain or dyspnea."
            }

    def update_action_status(self, patient_id: int, action_id: str, done: bool):
        key = f"{patient_id}_{action_id}"
        self.patient_actions_state[key] = done
        return True

    def get_doctor_roster(self) -> List[Dict[str, Any]]:
        return self.doctors_roster

    def set_doctor_status(self, doctor_id: int, new_status: str):
        for doc in self.doctors_roster:
            if doc["id"] == doctor_id:
                doc["status"] = new_status
                return doc
        return None

    def get_resource_availability(self) -> Dict[str, Any]:
        return self.resources

clinical_guide_service = ClinicalGuideService()
