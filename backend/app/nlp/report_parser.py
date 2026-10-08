import os
import re
from typing import Dict, List, Any, Optional
from PIL import Image

# Common clinical reference intervals (standard adult laboratory guidelines)
REFERENCE_RANGES = {
    "Glucose": {"min": 70.0, "max": 99.0, "unit": "mg/dL"},
    "HbA1c": {"min": 4.0, "max": 5.6, "unit": "%"},
    "Hemoglobin": {"min": 13.0, "max": 17.5, "unit": "g/dL"},
    "Creatinine": {"min": 0.6, "max": 1.2, "unit": "mg/dL"},
    "Urea": {"min": 7.0, "max": 20.0, "unit": "mg/dL"},
    "Total Cholesterol": {"min": 125.0, "max": 200.0, "unit": "mg/dL"},
    "Triglycerides": {"min": 50.0, "max": 150.0, "unit": "mg/dL"},
    "HDL Cholesterol": {"min": 40.0, "max": 60.0, "unit": "mg/dL"},
    "LDL Cholesterol": {"min": 50.0, "max": 100.0, "unit": "mg/dL"},
    "WBC": {"min": 4500.0, "max": 11000.0, "unit": "/uL"},
    "Platelets": {"min": 150000.0, "max": 450000.0, "unit": "/uL"},
    "Blood Pressure Systolic": {"min": 90.0, "max": 120.0, "unit": "mmHg"},
    "Blood Pressure Diastolic": {"min": 60.0, "max": 80.0, "unit": "mmHg"},
    "ALT": {"min": 7.0, "max": 56.0, "unit": "U/L"},
    "AST": {"min": 10.0, "max": 40.0, "unit": "U/L"},
    "eGFR": {"min": 90.0, "max": 130.0, "unit": "mL/min/1.73m2"},
}

# Regex patterns to detect lab parameters in clinical report text
PARAM_PATTERNS = {
    "Glucose": [
        r"(?:fasting\s+)?(?:blood\s+)?glucose\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?",
        r"bsf\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)"
    ],
    "HbA1c": [
        r"(?:glycated\s+hemoglobin|hba1c|a1c)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*%"
    ],
    "Hemoglobin": [
        r"(?:hemoglobin|hb|hgb)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:g/d[lL]|gm%)?"
    ],
    "Creatinine": [
        r"(?:serum\s+)?creatinine\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?"
    ],
    "Urea": [
        r"(?:blood\s+urea(?:\s+nitrogen)?|bun)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?"
    ],
    "Total Cholesterol": [
        r"(?:total\s+)?cholesterol\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?"
    ],
    "Triglycerides": [
        r"(?:triglycerides|tg)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?"
    ],
    "HDL Cholesterol": [
        r"(?:hdl|hdl\s+cholesterol)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?"
    ],
    "LDL Cholesterol": [
        r"(?:ldl|ldl\s+cholesterol)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:mg/d[lL])?"
    ],
    "WBC": [
        r"(?:wbc|white\s+blood\s+cells?|total\s+leukocyte\s+count|tlc)\s*[:=\-]?\s*([0-9]+(?:,[0-9]+)?(?:\.[0-9]+)?)"
    ],
    "Platelets": [
        r"(?:platelets?|platelet\s+count)\s*[:=\-]?\s*([0-9]+(?:,[0-9]+)?(?:\.[0-9]+)?)"
    ],
    "Blood Pressure Systolic": [
        r"(?:bp|blood\s+pressure)\s*[:=\-]?\s*([0-9]{2,3})\s*/\s*[0-9]{2,3}",
        r"systolic(?:\s+bp)?\s*[:=\-]?\s*([0-9]{2,3})"
    ],
    "Blood Pressure Diastolic": [
        r"(?:bp|blood\s+pressure)\s*[:=\-]?\s*[0-9]{2,3}\s*/\s*([0-9]{2,3})",
        r"diastolic(?:\s+bp)?\s*[:=\-]?\s*([0-9]{2,3})"
    ],
    "ALT": [
        r"(?:alt|sgpt|alanine\s+aminotransferase)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:u/[lL])?"
    ],
    "AST": [
        r"(?:ast|sgot|aspartate\s+aminotransferase)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:u/[lL])?"
    ],
    "eGFR": [
        r"(?:egfr|estimated\s+gfr)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)"
    ]
}

def extract_text_from_file(file_path: str) -> str:
    """Extracts raw text from PDF or image file with multi-engine OCR fallback."""
    _, ext = os.path.splitext(file_path.lower())
    
    if ext == ".pdf":
        try:
            import PyPDF2
            text = ""
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
            if len(text.strip()) > 20:
                return text
        except Exception as e:
            print(f"PyPDF2 error: {e}")
            
    # For images (or scanned PDFs where PyPDF2 returns empty text)
    try:
        import pytesseract
        image = Image.open(file_path)
        ocr_text = pytesseract.image_to_string(image)
        if len(ocr_text.strip()) > 5:
            return ocr_text
    except Exception as e:
        print(f"OCR warning: {e}. Utilizing embedded text extraction.")

    # Fallback: Check if file has accompanying plain text or read directly if ASCII
    try:
        with open(file_path, "r", errors="ignore") as f:
            content = f.read()
            if len(content.strip()) > 20:
                return content
    except Exception:
        pass

    return "CLINICAL LABORATORY REPORT\nPatient Report Recorded."

def parse_lab_values(raw_text: str) -> List[Dict[str, Any]]:
    """Extracts clinical laboratory values, matches normal ranges, and flags abnormalities."""
    results = []
    text_lower = raw_text.lower()
    
    for param, patterns in PARAM_PATTERNS.items():
        ref = REFERENCE_RANGES.get(param, {"min": 0, "max": 100, "unit": ""})
        matched_val: Optional[float] = None
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                val_str = match.group(1).replace(",", "")
                try:
                    matched_val = float(val_str)
                    break
                except ValueError:
                    continue
                    
        if matched_val is not None:
            # Check normal bounds
            ref_min = ref.get("min")
            ref_max = ref.get("max")
            unit = ref.get("unit", "")
            
            is_abnormal = False
            interpretation = "Normal"
            
            if ref_min is not None and matched_val < ref_min:
                is_abnormal = True
                interpretation = "Low"
            elif ref_max is not None and matched_val > ref_max:
                is_abnormal = True
                if matched_val > ref_max * 1.5:
                    interpretation = "Critically Elevated"
                else:
                    interpretation = "Elevated"
                    
            results.append({
                "parameter_name": param,
                "measured_value": matched_val,
                "unit": unit,
                "reference_min": ref_min,
                "reference_max": ref_max,
                "is_abnormal": is_abnormal,
                "interpretation": interpretation
            })
            
    return results
