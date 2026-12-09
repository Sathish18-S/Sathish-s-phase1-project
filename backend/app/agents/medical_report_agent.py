import os
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.nlp.report_parser import parse_clinical_document
from app.models import LabResult, MedicalReport

class MedicalReportAgent:
    """
    Agent 3: Medical Report Agent
    Handles PDF/image report ingestion, OCR extraction, lab entity parsing,
    abnormal value identification, medication extraction, and summary generation.
    """
    def __init__(self):
        self.name = "MedicalReportAgent"
        self.version = "2.0.0"

    def process_report(self, file_path: str, report_id: int, patient_id: int, db: Session) -> Dict[str, Any]:
        """Runs OCR, parses parameters, saves LabResult records, extracts medications, returns structured summary."""
        result = parse_clinical_document(file_path)
        raw_text = result["raw_text"]
        extracted_labs = result["lab_results"]
        extracted_medications = result["extracted_medications"]
        diagnostic_info = result["diagnostic_info"]

        # Update MedicalReport raw text
        report = db.query(MedicalReport).filter(MedicalReport.id == report_id).first()
        if report:
            report.raw_text = raw_text
            report.status = "PROCESSED"
            # Store diagnostic info in raw_text or a new field
            if diagnostic_info.get("warnings"):
                report.raw_text = (report.raw_text or "") + f"\n\n[OCR Diagnostics: {'; '.join(diagnostic_info['warnings'])}]"
            db.commit()

        # Save individual lab result records
        saved_lab_objs = []
        abnormal_items = []
        
        for item in extracted_labs:
            lab_obj = LabResult(
                report_id=report_id,
                patient_id=patient_id,
                parameter_name=item["parameter_name"],
                measured_value=item["measured_value"],
                unit=item["unit"],
                reference_min=item["reference_min"],
                reference_max=item["reference_max"],
                is_abnormal=item["is_abnormal"],
                interpretation=item["interpretation"]
            )
            db.add(lab_obj)
            saved_lab_objs.append(lab_obj)
            
            if item["is_abnormal"]:
                abnormal_items.append(f"{item['parameter_name']}: {item['measured_value']} {item['unit']} ({item['interpretation']})")

        db.commit()

        summary_text = (
            f"Parsed {len(extracted_labs)} laboratory biomarkers. "
            f"Identified {len(abnormal_items)} abnormal parameter(s): {', '.join(abnormal_items) if abnormal_items else 'None'}."
        )
        
        if extracted_medications:
            med_names = [f"{m['medication_name']} {m['dosage']}" for m in extracted_medications]
            summary_text += f" Extracted {len(extracted_medications)} medication(s): {', '.join(med_names)}."

        return {
            "agent": self.name,
            "version": self.version,
            "report_id": report_id,
            "patient_id": patient_id,
            "total_parameters_extracted": len(extracted_labs),
            "abnormal_count": len(abnormal_items),
            "abnormal_findings": abnormal_items,
            "structured_labs": extracted_labs,
            "extracted_medications": extracted_medications,
            "clinical_summary": summary_text,
            "diagnostic_info": diagnostic_info,
            "disclaimer": "Automated laboratory value extraction for clinical decision support. Requires verification against primary laboratory records."
        }
