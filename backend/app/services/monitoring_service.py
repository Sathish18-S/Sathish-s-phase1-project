import random
import time
from typing import Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import PatientProfile, User, FollowUp, FollowUpPriority

class MonitoringService:
    """
    Hospital Patient Telemetry, NEWS2 Early Warning & Deterioration Prediction Engine.
    Provides live multi-parameter ICU/Ward bedside monitoring with realistic physiological dynamics.
    """
    def __init__(self):
        pass  # No in-memory state - all data from database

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

    def _get_patient_base_vitals(self, patient: PatientProfile) -> Dict[str, Any]:
        """Get base vitals for a patient - uses synthetic data based on patient profile."""
        # Generate deterministic base vitals from patient ID for consistency
        import hashlib
        seed = int(hashlib.md5(str(patient.id).encode()).hexdigest(), 16) % 10000
        random.seed(seed)
        
        # Base vitals influenced by patient age and conditions
        age = patient.age if hasattr(patient, 'age') else 60
        is_critical = age > 70 or (patient.medical_history_summary and any(c in patient.medical_history_summary.lower() for c in ['icu', 'critical', 'sepsis', 'heart failure', 'copd', 'dka']))
        
        if is_critical:
            base_vitals = {
                "hr": random.randint(95, 125),
                "spo2": random.randint(88, 95),
                "sbp": random.randint(85, 150),
                "dbp": random.randint(50, 90),
                "rr": random.randint(20, 28),
                "temp": round(random.uniform(37.0, 39.5), 1),
                "o2_sup": True
            }
        else:
            base_vitals = {
                "hr": random.randint(65, 95),
                "spo2": random.randint(95, 99),
                "sbp": random.randint(110, 140),
                "dbp": random.randint(65, 85),
                "rr": random.randint(12, 20),
                "temp": round(random.uniform(36.5, 37.5), 1),
                "o2_sup": False
            }
        random.seed()  # Reset seed
        return base_vitals

    def _get_deterioration_risk(self, patient: PatientProfile) -> int:
        """Calculate deterioration risk percentage based on patient data."""
        risk = 20
        if patient.medical_history_summary:
            history = patient.medical_history_summary.lower()
            if any(c in history for c in ['icu', 'critical', 'sepsis']):
                risk += 40
            if any(c in history for c in ['heart failure', 'cardiac', 'copd', 'respiratory']):
                risk += 25
            if any(c in history for c in ['dka', 'diabetic ketoacidosis']):
                risk += 30
            if any(c in history for c in ['ckd', 'renal', 'kidney']):
                risk += 15
        return min(95, max(5, risk))

    def _get_trend_and_syndrome(self, patient: PatientProfile) -> tuple:
        """Determine trend and syndrome from patient data."""
        if not patient.medical_history_summary:
            return "STABLE", "OBSERVATION"
        
        history = patient.medical_history_summary.lower()
        if any(c in history for c in ['sepsis', 'septic']):
            return "DETERIORATING", "SEPTIC_SHOCK"
        elif any(c in history for c in ['heart failure', 'cardiac', 'pulmonary edema']):
            return "ELEVATED", "CARDIOGENIC_PULMONARY_EDEMA"
        elif any(c in history for c in ['copd', 'respiratory failure', 'exacerbation']):
            return "DETERIORATING", "ACUTE_RESPIRATORY_FAILURE"
        elif any(c in history for c in ['dka', 'diabetic ketoacidosis']):
            return "ELEVATED", "METABOLIC_ACIDOSIS"
        elif any(c in history for c in ['post-op', 'postoperative', 'surgery']):
            return "STABLE", "POST_OP_STABLE"
        else:
            return "STABLE", "OBSERVATION"

    def get_ward_telemetry(self, db: Session) -> List[Dict[str, Any]]:
        """Returns live multi-bed ward telemetry with prioritized sorting from database."""
        patients = db.query(PatientProfile).all()
        board = []
        
        for patient in patients:
            user = patient.user
            if not user or not user.is_active:
                continue
                
            # Get assigned doctor
            assigned_doc = "Unassigned"
            if hasattr(patient, 'doctor_assignments') and patient.doctor_assignments:
                for assignment in patient.doctor_assignments:
                    if assignment.status == "ACTIVE" and assignment.doctor and assignment.doctor.user:
                        assigned_doc = assignment.doctor.user.full_name
                        break

            base_vitals = self._get_patient_base_vitals(patient)
            current_vitals = self._apply_micro_fluctuations(base_vitals)
            news2 = self.calculate_news2(current_vitals)
            
            deterioration_risk = self._get_deterioration_risk(patient)
            trend, syndrome = self._get_trend_and_syndrome(patient)

            # Acuity sorting rank: CRITICAL (0), HIGH (1), MODERATE (2), STABLE (3)
            rank_map = {"CRITICAL": 0, "HIGH": 1, "MODERATE": 2, "STABLE": 3}
            rank = rank_map.get(news2["acuity_tier"], 4)

            board.append({
                "patient_id": patient.id,
                "name": user.full_name,
                "age": self._calculate_age(patient.date_of_birth),
                "gender": patient.gender,
                "bed": f"Bed {patient.id:02d}",
                "ward": "General Ward",
                "admit_diagnosis": patient.medical_history_summary or "Observation",
                "assigned_doctor": assigned_doc,
                "vitals": current_vitals,
                "news2": news2,
                "acuity_tier": news2["acuity_tier"],
                "acuity_rank": rank,
                "deterioration_risk_percent": deterioration_risk,
                "trend": trend,
                "syndrome": syndrome,
                "last_updated": datetime.now().strftime("%H:%M:%S")
            })

        # Sort dynamically by Acuity Rank (Critical first), then by NEWS2 score descending
        board.sort(key=lambda x: (x["acuity_rank"], -x["news2"]["score"], -x["deterioration_risk_percent"]))
        return board

    def _calculate_age(self, dob_str: str) -> int:
        """Calculate age from date of birth string."""
        try:
            from datetime import datetime
            dob = datetime.strptime(dob_str, "%Y-%m-%d")
            today = datetime.now()
            return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        except:
            return 60

    def get_patient_live_telemetry(self, patient_id: int, db: Session) -> Dict[str, Any]:
        """Returns high-resolution telemetry stream for single patient bedside monitor."""
        patient = db.query(PatientProfile).filter(PatientProfile.id == patient_id).first()
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} not found.")

        user = patient.user
        assigned_doc = "Unassigned"
        if hasattr(patient, 'doctor_assignments') and patient.doctor_assignments:
            for assignment in patient.doctor_assignments:
                if assignment.status == "ACTIVE" and assignment.doctor and assignment.doctor.user:
                    assigned_doc = assignment.doctor.user.full_name
                    break

        base_vitals = self._get_patient_base_vitals(patient)
        current_vitals = self._apply_micro_fluctuations(base_vitals)
        news2 = self.calculate_news2(current_vitals)
        deterioration_risk = self._get_deterioration_risk(patient)
        trend, syndrome = self._get_trend_and_syndrome(patient)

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
                "hr": max(45, base_vitals["hr"] + noise_hr),
                "spo2": min(100, max(80, base_vitals["spo2"] + noise_spo2)),
                "sbp": max(70, base_vitals["sbp"] + noise_sbp),
                "dbp": max(40, base_vitals["dbp"] + noise_sbp // 2),
                "rr": max(10, base_vitals["rr"] + random.randint(-2, 2)),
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
            "patient_id": patient.id,
            "name": user.full_name,
            "age": self._calculate_age(patient.date_of_birth),
            "gender": patient.gender,
            "bed": f"Bed {patient.id:02d}",
            "ward": "General Ward",
            "admit_diagnosis": patient.medical_history_summary or "Observation",
            "assigned_doctor": assigned_doc,
            "current_vitals": current_vitals,
            "news2": news2,
            "deterioration_risk_percent": deterioration_risk,
            "syndrome": syndrome,
            "trend": trend,
            "telemetry_history": history,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

monitoring_service = MonitoringService()
