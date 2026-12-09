from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models import DrugInteraction, PatientProfile, InteractionSeverity

class DrugInteractionAgent:
    """
    Agent 8: Drug Interaction Agent
    Evaluates pairwise and multi-drug combinations against clinically documented
    adverse pharmacology interactions, metabolic competition, and black-box warnings.
    Supports database-backed interactions with patient allergy and renal safety checks.
    """
    def __init__(self):
        self.name = "DrugInteractionAgent"
        self.version = "2.0.0"

        # Curated clinical pharmacology interaction knowledge base (fallback)
        self.known_interactions = [
            {
                "pair": {"warfarin", "aspirin"},
                "severity": "CRITICAL",
                "mechanism": "Synergistic antithrombotic and anticoagulant pharmacodynamics significantly impair platelet aggregation and coagulation cascade.",
                "recommendation": "High risk of life-threatening gastrointestinal or intracranial bleeding. Co-administration requires strict clinical justification, INR monitoring, and PPI gastroprotection."
            },
            {
                "pair": {"lisinopril", "spironolactone"},
                "severity": "MAJOR",
                "mechanism": "Concurrent ACE inhibition and aldosterone blockade inhibit renal potassium excretion.",
                "recommendation": "Severe risk of life-threatening hyperkalemia. Regularly monitor serum potassium and renal function (BUN/creatinine)."
            },
            {
                "pair": {"lisinopril", "ibuprofen"},
                "severity": "MAJOR",
                "mechanism": "NSAID inhibition of vasodilatory prostaglandins diminishes the antihypertensive effect of ACE inhibitors and precipitates acute renal failure.",
                "recommendation": "Avoid chronic co-administration. Consider alternative analgesia (e.g. Acetaminophen). Monitor BP and renal function."
            },
            {
                "pair": {"metformin", "furosemide"},
                "severity": "MODERATE",
                "mechanism": "Furosemide may increase metformin blood levels and alter glycemic control; potential risk of lactic acidosis.",
                "recommendation": "Monitor blood glucose and renal parameters closely; observe for signs of lactic acidosis (muscle pain, malaise, severe fatigue)."
            },
            {
                "pair": {"simvastatin", "clarithromycin"},
                "severity": "CRITICAL",
                "mechanism": "Potent CYP3A4 inhibition by clarithromycin substantially increases serum concentrations of simvastatin.",
                "recommendation": "Severe risk of rhabdomyolysis and acute renal failure. Suspend simvastatin during clarithromycin therapy or use azithromycin."
            },
            {
                "pair": {"fluoxetine", "tramadol"},
                "severity": "CRITICAL",
                "mechanism": "Dual serotonergic stimulation and CYP2D6 metabolic competition.",
                "recommendation": "High risk of serotonin syndrome (hyperthermia, clonus, delirium) and decreased seizure threshold. Discontinue or switch agent."
            },
            {
                "pair": {"amlodipine", "simvastatin"},
                "severity": "MODERATE",
                "mechanism": "Amlodipine increases systemic exposure to simvastatin via CYP3A4 inhibition.",
                "recommendation": "Limit simvastatin dosage to a maximum of 20 mg daily when co-administered with amlodipine."
            },
            {
                "pair": {"ciprofloxacin", "theophylline"},
                "severity": "MAJOR",
                "mechanism": "CYP1A2 inhibition elevates theophylline levels to toxic range.",
                "recommendation": "Reduce theophylline dosage by 30-50% and monitor serum levels or select an alternative antibiotic."
            },
            {
                "pair": {"levothyroxine", "calcium carbonate"},
                "severity": "MODERATE",
                "mechanism": "Calcium binds levothyroxine in the GI tract, reducing its systemic absorption.",
                "recommendation": "Administer levothyroxine and calcium supplements at least 4 hours apart."
            },
            {
                "pair": {"atorvastatin", "gemfibrozil"},
                "severity": "MAJOR",
                "mechanism": "Gemfibrozil inhibits glucuronidation of statins, elevating plasma concentrations.",
                "recommendation": "Marked increase in myopathy and rhabdomyolysis risk. Fenofibrate is preferred over gemfibrozil if combining with statins."
            }
        ]

    def _load_db_interactions(self, db: Optional[Session]) -> List[Dict[str, Any]]:
        """Load interactions from database if session provided."""
        if db is None:
            return []
        
        interactions = db.query(DrugInteraction).all()
        return [
            {
                "drug_a": i.drug_a_name.lower(),
                "drug_b": i.drug_b_name.lower(),
                "severity": i.severity.value,
                "mechanism": i.mechanism,
                "recommendation": i.recommendation
            }
            for i in interactions
        ]

    def check_interactions(
        self, 
        medication_list: List[str], 
        db: Optional[Session] = None,
        patient_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Evaluates all pairwise combinations of the patient's active medication list.
        
        Args:
            medication_list: List of medication names
            db: Optional database session for DB-backed interactions
            patient_id: Optional patient ID for allergy and renal safety checks
        """
        cleaned_meds = [m.strip().lower() for m in medication_list if m and m.strip()]
        detected_interactions = []

        # Load interactions from database if available
        db_interactions = self._load_db_interactions(db)
        all_interactions = db_interactions + self.known_interactions

        n = len(cleaned_meds)
        for i in range(n):
            for j in range(i + 1, n):
                med_a = cleaned_meds[i]
                med_b = cleaned_meds[j]

                for item in all_interactions:
                    # DB interactions have drug_a/drug_b, fallback has pair
                    if "drug_a" in item:
                        pair = {item["drug_a"], item["drug_b"]}
                        severity = item["severity"]
                        mechanism = item["mechanism"]
                        recommendation = item["recommendation"]
                    else:
                        pair = item["pair"]
                        severity = item["severity"]
                        mechanism = item["mechanism"]
                        recommendation = item["recommendation"]

                    # Check if both drugs match (partial or full string match)
                    match_a = any(d in med_a for d in pair)
                    match_b = any(d in med_b for d in pair)

                    if match_a and match_b and med_a != med_b:
                        detected_interactions.append({
                            "drug_a": med_a.title(),
                            "drug_b": med_b.title(),
                            "severity": severity,
                            "mechanism": mechanism,
                            "clinical_recommendation": recommendation
                        })

        # Patient-specific safety checks
        allergy_warnings = []
        renal_warnings = []
        
        if patient_id and db:
            patient = db.query(PatientProfile).filter(PatientProfile.id == patient_id).first()
            if patient:
                # Allergy checks
                if patient.allergies:
                    allergy_list = [a.strip().lower() for a in patient.allergies.split(",")]
                    for med in cleaned_meds:
                        for allergy in allergy_list:
                            if allergy and allergy in med:
                                allergy_warnings.append({
                                    "medication": med.title(),
                                    "allergy": allergy.title(),
                                    "severity": "CRITICAL",
                                    "message": f"Patient has documented {allergy} allergy. {med.title()} may trigger allergic reaction."
                                })
                
                # Renal safety checks - check latest creatinine/eGFR labs
                from app.models import LabResult
                latest_creat = db.query(LabResult).filter(
                    LabResult.patient_id == patient_id,
                    LabResult.parameter_name.ilike("%creatinine%")
                ).order_by(LabResult.test_date.desc()).first()
                
                latest_egfr = db.query(LabResult).filter(
                    LabResult.patient_id == patient_id,
                    LabResult.parameter_name.ilike("%egfr%")
                ).order_by(LabResult.test_date.desc()).first()
                
                creatinine = latest_creat.measured_value if latest_creat else None
                egfr = latest_egfr.measured_value if latest_egfr else None
                
                # Flag nephrotoxic medications if renal impairment
                nephrotoxic_meds = {
                    "metformin": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "Lactic acidosis risk with renal impairment"},
                    "ibuprofen": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "NSAID nephrotoxicity, acute kidney injury"},
                    "naproxen": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "NSAID nephrotoxicity, acute kidney injury"},
                    "gentamicin": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "Aminoglycoside nephrotoxicity"},
                    "vancomycin": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "Nephrotoxicity, monitor trough levels"},
                    "ace inhibitor": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "ACEi/ARB may worsen renal function in bilateral renal artery stenosis"},
                    "lisinopril": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "ACEi may worsen renal function"},
                    "losartan": {"creat_threshold": 1.4, "egfr_threshold": 45, "risk": "ARB may worsen renal function"}
                }
                
                for med in cleaned_meds:
                    for nephro_med, thresholds in nephrotoxic_meds.items():
                        if nephro_med in med:
                            creat_flag = creatinine and creatinine > thresholds["creat_threshold"]
                            egfr_flag = egfr and egfr < thresholds["egfr_threshold"]
                            if creat_flag or egfr_flag:
                                renal_warnings.append({
                                    "medication": med.title(),
                                    "creatinine": creatinine,
                                    "egfr": egfr,
                                    "severity": "MAJOR",
                                    "message": f"Renal impairment detected (Creatinine: {creatinine}, eGFR: {egfr}). {nephro_med.title()}: {thresholds['risk']}"
                                })

        # Calculate safety risk score
        critical_count = sum(1 for d in detected_interactions if d["severity"] == "CRITICAL")
        major_count = sum(1 for d in detected_interactions if d["severity"] == "MAJOR")
        moderate_count = sum(1 for d in detected_interactions if d["severity"] == "MODERATE")

        safety_status = "SAFE"
        if critical_count > 0 or allergy_warnings:
            safety_status = "CRITICAL_INTERACTION_FLAGGED"
        elif major_count > 0:
            safety_status = "MAJOR_WARNING"
        elif moderate_count > 0 or renal_warnings:
            safety_status = "CAUTION_ADVISED"

        return {
            "agent": self.name,
            "version": self.version,
            "total_medications_evaluated": len(cleaned_meds),
            "medications_list": [m.title() for m in cleaned_meds],
            "safety_status": safety_status,
            "interactions_found_count": len(detected_interactions),
            "interactions": detected_interactions,
            "allergy_warnings": allergy_warnings,
            "renal_warnings": renal_warnings,
            "summary": f"Identified {len(detected_interactions)} interaction(s), {len(allergy_warnings)} allergy warning(s), {len(renal_warnings)} renal safety warning(s) across {len(cleaned_meds)} evaluated medications.",
            "professional_warning": "Drug interaction screening support. Pharmacist or physician clinical confirmation required."
        }
