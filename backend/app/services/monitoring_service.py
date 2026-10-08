import random
import time
from typing import Dict, Any, List
from datetime import datetime

class MonitoringService:
    """
    Hospital Patient Telemetry, NEWS2 Early Warning & Deterioration Prediction Engine.
    Simulates live multi-parameter ICU/Ward bedside monitoring with realistic physiological dynamics.
    """
    def __init__(self):
        # In-memory realistic patient ward states
        self.patients = {
            1: {
                "id": 1,
                "name": "Robert Miller",
                "age": 62,
                "gender": "Male",
                "bed": "ICU Bed 01",
                "ward": "Critical Care Unit",
                "admit_diagnosis": "Severe Sepsis secondary to Pyelonephritis",
                "assigned_doctor": "Dr. Sarah Rodriguez, MD",
                "base_vitals": {"hr": 118, "spo2": 91, "sbp": 88, "dbp": 54, "rr": 26, "temp": 39.2, "o2_sup": True},
                "deterioration_risk": 88,
                "trend": "DETERIORATING",
                "syndrome": "SEPTIC_SHOCK"
            },
            2: {
                "id": 2,
                "name": "Jane Doe",
                "age": 54,
                "gender": "Female",
                "bed": "Ward 4 Bed A",
                "ward": "Cardiology Step-Down",
                "admit_diagnosis": "Acute Decompensated Heart Failure (NYHA Class III)",
                "assigned_doctor": "Dr. Sarah Rodriguez, MD",
                "base_vitals": {"hr": 104, "spo2": 93, "sbp": 166, "dbp": 98, "rr": 23, "temp": 37.1, "o2_sup": True},
                "deterioration_risk": 64,
                "trend": "ELEVATED",
                "syndrome": "CARDIOGENIC_PULMONARY_EDEMA"
            },
            3: {
                "id": 3,
                "name": "David Kumar",
                "age": 47,
                "gender": "Male",
                "bed": "Ward 2 Bed C",
                "ward": "Post-Surgical Inpatient",
                "admit_diagnosis": "Post-Op Day 2 Laparoscopic Cholecystectomy",
                "assigned_doctor": "Dr. Alex Chen, MD",
                "base_vitals": {"hr": 78, "spo2": 98, "sbp": 122, "dbp": 76, "rr": 16, "temp": 37.0, "o2_sup": False},
                "deterioration_risk": 12,
                "trend": "STABLE",
                "syndrome": "POST_OP_STABLE"
            },
            4: {
                "id": 4,
                "name": "Eleanor Vance",
                "age": 71,
                "gender": "Female",
                "bed": "Ward 4 Bed D",
                "ward": "Pulmonology Intermediate",
                "admit_diagnosis": "Acute Exacerbation of Severe COPD with Hypercapnia",
                "assigned_doctor": "Dr. Alex Chen, MD",
                "base_vitals": {"hr": 96, "spo2": 88, "sbp": 136, "dbp": 84, "rr": 25, "temp": 37.8, "o2_sup": True},
                "deterioration_risk": 72,
                "trend": "DETERIORATING",
                "syndrome": "ACUTE_RESPIRATORY_FAILURE"
            },
            5: {
                "id": 5,
                "name": "Marcus Sterling",
                "age": 39,
                "gender": "Male",
                "bed": "ICU Bed 03",
                "ward": "Critical Care Unit",
                "admit_diagnosis": "Diabetic Ketoacidosis (DKA) with severe dehydration",
                "assigned_doctor": "Dr. Michael Patel, MD",
                "base_vitals": {"hr": 112, "spo2": 96, "sbp": 98, "dbp": 62, "rr": 27, "temp": 37.6, "o2_sup": False},
                "deterioration_risk": 58,
                "trend": "ELEVATED",
                "syndrome": "METABOLIC_ACIDOSIS"
            },
            6: {
                "id": 6,
                "name": "Sarah Jenkins",
                "age": 28,
                "gender": "Female",
                "bed": "Ward 1 Bed B",
                "ward": "Medical Observation Unit",
                "admit_diagnosis": "Moderate Asthma Exacerbation (Resolved post-bronchodilator)",
                "assigned_doctor": "Dr. Michael Patel, MD",
                "base_vitals": {"hr": 74, "spo2": 99, "sbp": 116, "dbp": 72, "rr": 14, "temp": 36.8, "o2_sup": False},
                "deterioration_risk": 8,
                "trend": "IMPROVING",
                "syndrome": "ASTHMA_RECOVERING"
            }
        }

    def _apply_micro_fluctuations(self, base: Dict[str, Any]) -> Dict[str, Any]:
        """Adds natural physiological variability to simulate active patient monitors."""
        hr = int(base["hr"] + random.choice([-2, -1, 0, 1, 2]))
        spo2 = min(100, max(70, int(base["spo2"] + random.choice([-1, 0, 0, 1]))))
        sbp = int(base["sbp"] + random.choice([-3, -1, 0, 2, 4]))
        dbp = int(base["dbp"] + random.choice([-2, -1, 0, 1, 3]))
        rr = max(8, int(base["rr"] + random.choice([-1, 0, 1])))
        temp = round(base["temp"] + random.choice([-0.1, 0.0, 0.1]), 1)
        
        return {
            "hr": hr,
            "spo2": spo2,
            "sbp": sbp,
            "dbp": dbp,
            "rr": rr,
            "temp": temp,
            "o2_sup": base["o2_sup"]
        }

    def calculate_news2(self, vitals: Dict[str, Any]) -> Dict[str, Any]:
        """
        Computes the National Early Warning Score (NEWS2) according to the
        Royal College of Physicians standard scoring rubric.
        """
        score = 0
        breakdown = {}

        # Respiration rate
        rr = vitals["rr"]
        if rr <= 8 or rr >= 25:
            s_rr = 3
        elif 21 <= rr <= 24:
            s_rr = 2
        elif 9 <= rr <= 11:
            s_rr = 1
        else:
            s_rr = 0
        score += s_rr
        breakdown["respiration_rate"] = s_rr

        # SpO2
        spo2 = vitals["spo2"]
        if spo2 <= 91:
            s_spo2 = 3
        elif 92 <= spo2 <= 93:
            s_spo2 = 2
        elif 94 <= spo2 <= 95:
            s_spo2 = 1
        else:
            s_spo2 = 0
        score += s_spo2
        breakdown["spo2"] = s_spo2

        # Supplemental Oxygen
        s_o2 = 2 if vitals.get("o2_sup") else 0
        score += s_o2
        breakdown["supplemental_o2"] = s_o2

        # Systolic BP
        sbp = vitals["sbp"]
        if sbp <= 90:
            s_sbp = 3
        elif 91 <= sbp <= 100:
            s_sbp = 2
        elif 101 <= sbp <= 110:
            s_sbp = 1
        elif sbp >= 220:
            s_sbp = 3
        else:
            s_sbp = 0
        score += s_sbp
        breakdown["systolic_bp"] = s_sbp

        # Pulse / HR
        hr = vitals["hr"]
        if hr <= 40 or hr >= 131:
            s_hr = 3
        elif 111 <= hr <= 130:
            s_hr = 2
        elif 41 <= hr <= 50 or 91 <= hr <= 110:
            s_hr = 1
        else:
            s_hr = 0
        score += s_hr
        breakdown["heart_rate"] = s_hr

        # Temperature
        temp = vitals["temp"]
        if temp <= 35.0:
            s_t = 3
        elif temp >= 39.1:
            s_t = 2
        elif 35.1 <= temp <= 36.0 or 38.1 <= temp <= 39.0:
            s_t = 1
        else:
            s_t = 0
        score += s_t
        breakdown["temperature"] = s_t

        # Acuity Tier
        if score >= 7 or vitals["sbp"] < 90 or vitals["spo2"] < 90:
            acuity = "CRITICAL"
            color = "red"
            recommended_response = "Immediate emergency bedside response by Critical Care / Rapid Response Team (RRT)."
        elif score >= 5 or any(v == 3 for v in breakdown.values()):
            acuity = "HIGH"
            color = "orange"
            recommended_response = "Urgent clinical review by attending physician within 15–30 minutes."
        elif score >= 3:
            acuity = "MODERATE"
            color = "yellow"
            recommended_response = "Re-assess vitals hourly; notify primary nurse of elevated clinical trajectory."
        else:
            acuity = "STABLE"
            color = "green"
            recommended_response = "Routine clinical observation; standard 4–6 hour vital sign frequency."

        return {
            "score": score,
            "acuity_tier": acuity,
            "color": color,
            "recommended_response": recommended_response,
            "breakdown": breakdown
        }

    def get_ward_telemetry(self) -> List[Dict[str, Any]]:
        """Returns live multi-bed ward telemetry with prioritized sorting."""
        board = []
        for pid, p in self.patients.items():
            current_vitals = self._apply_micro_fluctuations(p["base_vitals"])
            news2 = self.calculate_news2(current_vitals)

            # Acuity sorting rank: CRITICAL (0), HIGH (1), MODERATE (2), STABLE (3)
            rank_map = {"CRITICAL": 0, "HIGH": 1, "MODERATE": 2, "STABLE": 3}
            rank = rank_map.get(news2["acuity_tier"], 4)

            board.append({
                "patient_id": p["id"],
                "name": p["name"],
                "age": p["age"],
                "gender": p["gender"],
                "bed": p["bed"],
                "ward": p["ward"],
                "admit_diagnosis": p["admit_diagnosis"],
                "assigned_doctor": p["assigned_doctor"],
                "vitals": current_vitals,
                "news2": news2,
                "acuity_tier": news2["acuity_tier"],
                "acuity_rank": rank,
                "deterioration_risk_percent": p["deterioration_risk"],
                "trend": p["trend"],
                "syndrome": p["syndrome"],
                "last_updated": datetime.now().strftime("%H:%M:%S")
            })

        # Sort dynamically by Acuity Rank (Critical first), then by NEWS2 score descending
        board.sort(key=lambda x: (x["acuity_rank"], -x["news2"]["score"], -x["deterioration_risk_percent"]))
        return board

    def get_patient_live_telemetry(self, patient_id: int) -> Dict[str, Any]:
        """Returns high-resolution telemetry stream for single patient bedside monitor."""
        p = self.patients.get(patient_id)
        if not p:
            raise ValueError(f"Patient with ID {patient_id} not found in telemetry registry.")

        current_vitals = self._apply_micro_fluctuations(p["base_vitals"])
        news2 = self.calculate_news2(current_vitals)

        # Generate realistic 10-point historical trend for charting
        now_ts = int(time.time())
        history = []
        for i in range(12, 0, -1):
            t_str = datetime.fromtimestamp(now_ts - i * 300).strftime("%H:%M")
            noise_hr = random.randint(-4, 4)
            noise_spo2 = random.randint(-1, 1)
            noise_sbp = random.randint(-6, 6)
            history.append({
                "time": t_str,
                "hr": max(45, p["base_vitals"]["hr"] + noise_hr),
                "spo2": min(100, max(80, p["base_vitals"]["spo2"] + noise_spo2)),
                "sbp": max(70, p["base_vitals"]["sbp"] + noise_sbp),
                "dbp": max(40, p["base_vitals"]["dbp"] + noise_sbp // 2),
                "rr": max(10, p["base_vitals"]["rr"] + random.randint(-2, 2)),
            })

        # Add current tick
        history.append({
            "time": "Now",
            "hr": current_vitals["hr"],
            "spo2": current_vitals["spo2"],
            "sbp": current_vitals["sbp"],
            "dbp": current_vitals["dbp"],
            "rr": current_vitals["rr"]
        })

        return {
            "patient_id": p["id"],
            "name": p["name"],
            "age": p["age"],
            "gender": p["gender"],
            "bed": p["bed"],
            "ward": p["ward"],
            "admit_diagnosis": p["admit_diagnosis"],
            "assigned_doctor": p["assigned_doctor"],
            "current_vitals": current_vitals,
            "news2": news2,
            "deterioration_risk_percent": p["deterioration_risk"],
            "syndrome": p["syndrome"],
            "trend": p["trend"],
            "telemetry_history": history,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    def assign_doctor(self, patient_id: int, doctor_name: str):
        if patient_id in self.patients:
            self.patients[patient_id]["assigned_doctor"] = doctor_name
            return True
        return False

monitoring_service = MonitoringService()
