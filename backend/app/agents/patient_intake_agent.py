from typing import Dict, Any, List

class PatientIntakeAgent:
    """
    Agent 1: Patient Intake Agent
    Validates, structures, and computes baseline physical/demographic metrics
    such as BMI, BSA, risk predisposition flags, and profile completeness.
    """
    def __init__(self):
        self.name = "PatientIntakeAgent"
        self.version = "1.0.0"

    def process(self, intake_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes raw patient intake.
        Expected fields: full_name, age/date_of_birth, gender, height (cm), weight (kg), allergies, history
        """
        height = intake_data.get("height")
        weight = intake_data.get("weight")
        
        bmi = None
        bmi_category = "Unknown"
        if height and weight and height > 0:
            height_m = height / 100.0
            bmi = round(weight / (height_m ** 2), 2)
            if bmi < 18.5:
                bmi_category = "Underweight"
            elif bmi < 25.0:
                bmi_category = "Normal weight"
            elif bmi < 30.0:
                bmi_category = "Overweight"
            else:
                bmi_category = "Obesity (Elevated cardiovascular/metabolic risk)"

        allergies = intake_data.get("allergies", "")
        allergy_list = [a.strip() for a in allergies.split(",") if a.strip()] if isinstance(allergies, str) else []

        history = intake_data.get("medical_history_summary", "")
        predispositions = []
        hist_lower = (history or "").lower()
        if "diabet" in hist_lower:
            predispositions.append("Metabolic/Type 2 Diabetes")
        if "hypertens" in hist_lower or "bp" in hist_lower:
            predispositions.append("Cardiovascular/Hypertension")
        if "kidney" in hist_lower or "renal" in hist_lower:
            predispositions.append("Renal/CKD")
        if "asthma" in hist_lower or "copd" in hist_lower or "smok" in hist_lower:
            predispositions.append("Pulmonary vulnerability")

        completeness_fields = ["full_name", "date_of_birth", "gender", "height", "weight", "emergency_contact"]
        completed_count = sum(1 for f in completeness_fields if intake_data.get(f))
        completeness_pct = round((completed_count / len(completeness_fields)) * 100, 1)

        return {
            "agent": self.name,
            "version": self.version,
            "status": "VALIDATED",
            "structured_intake": {
                "full_name": intake_data.get("full_name"),
                "gender": intake_data.get("gender"),
                "date_of_birth": intake_data.get("date_of_birth"),
                "height_cm": height,
                "weight_kg": weight,
                "bmi": bmi,
                "bmi_category": bmi_category,
                "documented_allergies": allergy_list,
                "identified_predispositions": predispositions,
                "profile_completeness_percent": completeness_pct,
                "emergency_contact_verified": bool(intake_data.get("emergency_contact"))
            },
            "clinical_notes": f"Intake normalized. BMI: {bmi or 'N/A'} ({bmi_category}). Allergies flagged: {len(allergy_list)}."
        }
