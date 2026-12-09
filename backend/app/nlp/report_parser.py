import os
import re
import cv2
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from PIL import Image
import io

try:
    import pypdfium2 as pdfium
    PDFium_AVAILABLE = True
except ImportError:
    PDFium_AVAILABLE = False

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False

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

# Prescription medication patterns
MEDICATION_PATTERNS = {
    # Common medications with dosage patterns
    "generic": [
        r"(?:tab|tablet|cap|capsule|inj|injection|syrup|susp)\.?\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|units?)",
        r"([A-Za-z]+(?:\s+[A-Za-z]+)?)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|units?)\s*(?:daily|bd|tid|qid|od|hs|prn|bid|tid|qid)",
        r"([A-Za-z]+(?:\s+[A-Za-z]+)?)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|units?)"
    ]
}

def preprocess_image_for_ocr(image: Image.Image) -> Image.Image:
    """Apply OpenCV preprocessing pipeline for better OCR accuracy."""
    # Convert PIL to OpenCV
    cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    # 1. Grayscale conversion
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    
    # 2. Noise reduction - bilateral filter preserves edges
    denoised = cv2.bilateralFilter(gray, 9, 75, 75)
    
    # 3. Deskewing via minAreaRect
    coords = np.column_stack(np.where(denoised < 255))
    if len(coords) > 0:
        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = 90 + angle
        if abs(angle) > 0.5:  # Only rotate if significant skew
            (h, w) = denoised.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            denoised = cv2.warpAffine(denoised, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    
    # 4. CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    
    # 5. Adaptive thresholding for binarization
    binary = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                    cv2.THRESH_BINARY, 31, 10)
    
    # Convert back to PIL
    return Image.fromarray(binary)

def extract_text_from_file(file_path: str) -> Tuple[str, Dict[str, Any]]:
    """Extracts raw text from PDF or image file with multi-engine OCR fallback.
    Returns tuple of (extracted_text, diagnostic_metadata).
    """
    _, ext = os.path.splitext(file_path.lower())
    diagnostic_info = {
        "ocr_engine": None,
        "preprocessing_applied": False,
        "pages_processed": 0,
        "warnings": []
    }
    
    if ext == ".pdf":
        # Try PyPDF2 first for text-based PDFs
        try:
            import PyPDF2
            text = ""
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                diagnostic_info["pages_processed"] = len(reader.pages)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
            if len(text.strip()) > 20:
                diagnostic_info["ocr_engine"] = "PyPDF2"
                return text, diagnostic_info
        except Exception as e:
            diagnostic_info["warnings"].append(f"PyPDF2 error: {str(e)}")
        
        # Try pypdfium2 for scanned PDFs
        if PDFium_AVAILABLE:
            try:
                pdf = pdfium.PdfDocument(file_path)
                diagnostic_info["pages_processed"] = len(pdf)
                text = ""
                for i in range(len(pdf)):
                    page = pdf[i]
                    pil_image = page.render(scale=2.0).to_pil()
                    # Preprocess for OCR
                    processed = preprocess_image_for_ocr(pil_image)
                    diagnostic_info["preprocessing_applied"] = True
                    
                    import pytesseract
                    ocr_text = pytesseract.image_to_string(processed)
                    text += ocr_text + "\n"
                
                if len(text.strip()) > 20:
                    diagnostic_info["ocr_engine"] = "pypdfium2 + Tesseract (preprocessed)"
                    return text, diagnostic_info
            except Exception as e:
                diagnostic_info["warnings"].append(f"pypdfium2 error: {str(e)}")
        
        # Try pdf2image as fallback
        if PDF2IMAGE_AVAILABLE:
            try:
                images = convert_from_path(file_path, dpi=200)
                diagnostic_info["pages_processed"] = len(images)
                text = ""
                for img in images:
                    processed = preprocess_image_for_ocr(img)
                    diagnostic_info["preprocessing_applied"] = True
                    
                    import pytesseract
                    ocr_text = pytesseract.image_to_string(processed)
                    text += ocr_text + "\n"
                
                if len(text.strip()) > 20:
                    diagnostic_info["ocr_engine"] = "pdf2image + Tesseract (preprocessed)"
                    return text, diagnostic_info
            except Exception as e:
                diagnostic_info["warnings"].append(f"pdf2image error: {str(e)}")
    
    # For images (or scanned PDFs where above methods failed)
    try:
        image = Image.open(file_path)
        processed = preprocess_image_for_ocr(image)
        diagnostic_info["preprocessing_applied"] = True
        
        import pytesseract
        ocr_text = pytesseract.image_to_string(processed)
        if len(ocr_text.strip()) > 5:
            diagnostic_info["ocr_engine"] = "Tesseract (preprocessed)"
            return ocr_text, diagnostic_info
    except Exception as e:
        diagnostic_info["warnings"].append(f"OCR error: {str(e)}")
        # Check if tesseract binary is missing
        if "tesseract" in str(e).lower() or "not found" in str(e).lower():
            diagnostic_info["warnings"].append("CRITICAL: Tesseract OCR binary not found in PATH. Install tesseract-ocr for image/PDF text extraction.")

    # Fallback: Check if file has accompanying plain text or read directly if ASCII
    try:
        with open(file_path, "r", errors="ignore") as f:
            content = f.read()
            if len(content.strip()) > 20:
                diagnostic_info["ocr_engine"] = "Raw text fallback"
                return content, diagnostic_info
    except Exception:
        pass

    diagnostic_info["warnings"].append("All extraction methods returned minimal text. File may be corrupted, password-protected, or contain only non-text elements.")
    return "CLINICAL LABORATORY REPORT\nPatient Report Recorded.", diagnostic_info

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

def extract_medications(raw_text: str) -> List[Dict[str, Any]]:
    """Extract medication names and dosages from prescription text."""
    medications = []
    text_lower = raw_text.lower()
    
    # Common medication name patterns with dosage
    med_patterns = [
        r"(?:tab|tablet|cap|capsule|inj|injection)\.?\s+([A-Za-z][A-Za-z\s]+?)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|units?)",
        r"([A-Za-z][A-Za-z\s]+?)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|units?)\s*(?:daily|bd|tid|qid|od|hs|prn|bid|tid|qid)",
        r"([A-Za-z][A-Za-z\s]+?)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|units?)(?:\s|$|\n)",
    ]
    
    for pattern in med_patterns:
        matches = re.finditer(pattern, text_lower, re.IGNORECASE)
        for match in matches:
            med_name = match.group(1).strip().title()
            dosage = match.group(2).strip()
            # Filter out false positives
            if len(med_name) > 2 and med_name.lower() not in ['the', 'and', 'for', 'with', 'patient', 'take', 'mg', 'ml']:
                medications.append({
                    "medication_name": med_name,
                    "dosage": dosage,
                    "raw_match": match.group(0)
                })
    
    # Deduplicate by medication name
    seen = set()
    unique_meds = []
    for med in medications:
        key = med["medication_name"].lower()
        if key not in seen:
            seen.add(key)
            unique_meds.append(med)
    
    return unique_meds

def parse_clinical_document(file_path: str) -> Dict[str, Any]:
    """Main entry point: extract text, parse labs, and extract medications."""
    text, diagnostic_info = extract_text_from_file(file_path)
    lab_results = parse_lab_values(text)
    medications = extract_medications(text)
    
    return {
        "raw_text": text,
        "lab_results": lab_results,
        "extracted_medications": medications,
        "diagnostic_info": diagnostic_info
    }
