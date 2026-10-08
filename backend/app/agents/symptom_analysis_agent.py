import re
from typing import Dict, Any, List

class SymptomAnalysisAgent:
    """
    Agent 2: Symptom Analysis Agent
    Extracts structured symptoms from clinical narratives, detects red-flag emergency symptoms,
    assigns clinical urgency scores, and maps to medical specialties without making definitive diagnoses.
    """
    def __init__(self):
        self.name = "SymptomAnalysisAgent"
        self.version = "1.0.0"

        # Red flags requiring immediate triage
        self.red_flags = [
            ("crushing chest pain", "Cardiovascular emergency / Acute Coronary Syndrome"),
            ("radiating pain to left arm", "Myocardial infarction concern"),
            ("shortness of breath at rest", "Acute respiratory compromise"),
            ("sudden numbness", "Cerebrovascular event / Stroke indicator"),
            ("coughing blood", "Pulmonary hemorrhage"),
            ("unresponsive", "Altered mental status / Critical"),
            ("anaphylaxis", "Severe allergic reaction")
        ]

        # Symptom-to-Specialty mapping
        self.specialty_rules = {
            "Cardiology": ["chest pain", "palpitations", "angina", "irregular heartbeat", "high blood pressure", "edema"],
            "Pulmonology": ["cough", "wheezing", "shortness of breath", "dyspnea", "sputum", "fever with chills"],
            "Endocrinology": ["excessive thirst", "frequent urination", "polydipsia", "polyuria", "unexplained weight loss", "fatigue"],
            "Nephrology": ["foamy urine", "decreased urine output", "swollen ankles", "flank pain", "hematuria"],
            "Gastroenterology / Hepatology": ["jaundice", "yellowing of eyes", "abdominal pain", "dark urine", "nausea", "ascites"]
        }

    def analyze(self, text_or_list: Any) -> Dict[str, Any]:
        """Analyzes symptoms provided as a list or raw string."""
        if isinstance(text_or_list, list):
            raw_text = " ".join(str(s) for s in text_or_list)
            symptom_items = [str(s).strip() for s in text_or_list if str(s).strip()]
        else:
            raw_text = str(text_or_list or "")
            # Split commas, periods, newlines
            symptom_items = [s.strip() for s in re.split(r"[,;\n\.]+", raw_text) if len(s.strip()) > 2]

        text_lower = raw_text.lower()
        
        # 1. Red Flag Detection
        identified_red_flags = []
        for phrase, concern in self.red_flags:
            if phrase in text_lower:
                identified_red_flags.append({"phrase": phrase, "clinical_concern": concern})

        # 2. Specialty Mapping
        matched_specialties = {}
        for specialty, keywords in self.specialty_rules.items():
            matches = [k for k in keywords if k in text_lower]
            if matches:
                matched_specialties[specialty] = matches

        # 3. Urgency Stratification
        if identified_red_flags:
            urgency = "CRITICAL_EMERGENCY"
            urgency_score = 9.5
        elif len(matched_specialties) >= 2 or len(symptom_items) >= 4:
            urgency = "URGENT"
            urgency_score = 7.0
        elif len(symptom_items) > 0:
            urgency = "ELEVATED"
            urgency_score = 4.5
        else:
            urgency = "ROUTINE"
            urgency_score = 1.0

        return {
            "agent": self.name,
            "version": self.version,
            "extracted_symptoms": symptom_items,
            "red_flags": identified_red_flags,
            "urgency_tier": urgency,
            "urgency_score_10": urgency_score,
            "recommended_specialties": list(matched_specialties.keys()),
            "specialty_evidence": matched_specialties,
            "disclaimer": "Decision support observation only – requires qualified doctor evaluation."
        }


if __name__ == "__main__":
    import json
    agent = SymptomAnalysisAgent()

    test_cases = [
        "Patient presents with crushing chest pain and shortness of breath at rest.",
        "Experiencing frequent urination, excessive thirst, and unexplained weight loss for 3 weeks.",
        "Mild fatigue with slight headache and sore throat."
    ]

    print("=" * 60)
    print("  COIS - Symptom Analysis Agent Execution")
    print("=" * 60)
    for i, case in enumerate(test_cases, 1):
        print(f"\n--- Case {i}: \"{case}\" ---")
        result = agent.analyze(case)
        print(json.dumps(result, indent=2))

