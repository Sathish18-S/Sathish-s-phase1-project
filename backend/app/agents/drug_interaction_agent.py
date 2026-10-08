from typing import List, Dict, Any

class DrugInteractionAgent:
    """
    Agent 8: Drug Interaction Agent
    Evaluates pairwise and multi-drug combinations against clinically documented
    adverse pharmacology interactions, metabolic competition, and black-box warnings.
    """
    def __init__(self):
        self.name = "DrugInteractionAgent"
        self.version = "1.0.0"

        # Curated clinical pharmacology interaction knowledge base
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

    def check_interactions(self, medication_list: List[str]) -> Dict[str, Any]:
        """Evaluates all pairwise combinations of the patient's active medication list."""
        cleaned_meds = [m.strip().lower() for m in medication_list if m and m.strip()]
        detected_interactions = []

        n = len(cleaned_meds)
        for i in range(n):
            for j in range(i + 1, n):
                med_a = cleaned_meds[i]
                med_b = cleaned_meds[j]

                for item in self.known_interactions:
                    pair = item["pair"]
                    # Check if both drugs match (partial or full string match)
                    match_a = any(d in med_a for d in pair)
                    match_b = any(d in med_b for d in pair)

                    if match_a and match_b and med_a != med_b:
                        detected_interactions.append({
                            "drug_a": med_a.title(),
                            "drug_b": med_b.title(),
                            "severity": item["severity"],
                            "mechanism": item["mechanism"],
                            "clinical_recommendation": item["recommendation"]
                        })

        # Calculate safety risk score
        critical_count = sum(1 for d in detected_interactions if d["severity"] == "CRITICAL")
        major_count = sum(1 for d in detected_interactions if d["severity"] == "MAJOR")
        moderate_count = sum(1 for d in detected_interactions if d["severity"] == "MODERATE")

        safety_status = "SAFE"
        if critical_count > 0:
            safety_status = "CRITICAL_INTERACTION_FLAGGED"
        elif major_count > 0:
            safety_status = "MAJOR_WARNING"
        elif moderate_count > 0:
            safety_status = "CAUTION_ADVISED"

        return {
            "agent": self.name,
            "version": self.version,
            "total_medications_evaluated": len(cleaned_meds),
            "medications_list": [m.title() for m in cleaned_meds],
            "safety_status": safety_status,
            "interactions_found_count": len(detected_interactions),
            "interactions": detected_interactions,
            "summary": f"Identified {len(detected_interactions)} interaction(s) across {len(cleaned_meds)} evaluated medications.",
            "professional_warning": "Drug interaction screening support. Pharmacist or physician clinical confirmation required."
        }
