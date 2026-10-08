from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

class FollowUpAgent:
    """
    Agent 9: Follow-up Agent
    Tracks longitudinal patient biometric and laboratory trends, detects monitoring gaps,
    and proposes structured follow-up review cadences.
    """
    def __init__(self):
        self.name = "FollowUpAgent"
        self.version = "1.0.0"

    def evaluate_follow_up_need(
        self,
        overall_risk_level: str,
        abnormal_labs: List[Dict[str, Any]],
        recent_xray_findings: Optional[Dict[str, Any]] = None,
        last_visit_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Calculates recommended follow-up schedule and required re-test battery."""
        now = datetime.utcnow()
        days_offset = 90 # Default routine 3 months
        priority = "ROUTINE"
        retest_tests = []
        action_plan = []

        # Risk tier heuristics
        if overall_risk_level in ["CRITICAL", "HIGH"]:
            days_offset = 7 # 1 week
            priority = "URGENT"
            action_plan.append("Urgent clinical reassessment within 7 days.")
        elif overall_risk_level == "ELEVATED" or len(abnormal_labs) >= 2:
            days_offset = 21 # 3 weeks
            priority = "URGENT"
            action_plan.append("Close ambulatory follow-up within 2 to 3 weeks.")
        else:
            days_offset = 60
            priority = "ROUTINE"
            action_plan.append("Routine metabolic/clinical monitoring in 60-90 days.")

        # X-ray considerations
        if recent_xray_findings and recent_xray_findings.get("is_pneumonia"):
            days_offset = min(days_offset, 14)
            priority = "URGENT"
            action_plan.append("Repeat physical examination and consideration for interval chest radiograph in 2-4 weeks post-treatment.")

        # Re-test recommendations from abnormal labs
        for lab in abnormal_labs:
            param = lab.get("parameter_name")
            if param and param not in retest_tests:
                retest_tests.append(param)
                action_plan.append(f"Repeat {param} ({lab.get('measured_value')} {lab.get('unit')}) to assess response to therapy.")

        target_date = now + timedelta(days=days_offset)

        return {
            "agent": self.name,
            "version": self.version,
            "priority": priority,
            "recommended_interval_days": days_offset,
            "recommended_target_date": target_date.strftime("%Y-%m-%d"),
            "recommended_retest_parameters": retest_tests,
            "suggested_actions": action_plan,
            "clinical_guidance": (
                f"Proposed {priority} follow-up targeted for {target_date.strftime('%B %d, %Y')}. "
                f"Requires attending physician approval and schedule finalization."
            ),
            "disclaimer": "Automated schedule assistance only. Physician determines actual follow-up timeline."
        }
