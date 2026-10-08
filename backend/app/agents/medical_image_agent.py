import os
from typing import Dict, Any
from app.config import settings
from app.imaging.xray_model import analyze_xray_and_generate_gradcam

class MedicalImageAgent:
    """
    Agent 5: Medical Image Agent
    Conducts computer-aided diagnostic evaluation of Chest X-Rays for pneumonia
    and coordinates with the Explainability Agent to render visual activation maps.
    """
    def __init__(self):
        self.name = "MedicalImageAgent"
        self.version = "1.0.0"
        self.model_path = settings.PNEUMONIA_MODEL_PATH

    def process_xray(self, image_path: str, output_dir: str = None) -> Dict[str, Any]:
        """Runs CNN inference and creates Grad-CAM heatmap visualization."""
        if not output_dir:
            output_dir = os.path.dirname(image_path)

        base_name = os.path.splitext(os.path.basename(image_path))[0]
        heatmap_path = os.path.join(output_dir, f"{base_name}_gradcam.png")

        analysis = analyze_xray_and_generate_gradcam(
            image_path=image_path,
            output_heatmap_path=heatmap_path,
            model_path=self.model_path
        )

        return {
            "agent": self.name,
            "version": self.version,
            "modality": "Chest Radiograph (X-Ray)",
            "prediction_label": analysis["prediction_label"],
            "probability": analysis["probability"],
            "confidence": analysis["confidence"],
            "is_pneumonia": analysis["is_pneumonia"],
            "clinical_urgency": analysis["urgency"],
            "model_version": analysis["model_version"],
            "gradcam_heatmap_path": heatmap_path,
            "radiological_interpretation": analysis["explanation"],
            "disclaimer": "AI chest imaging decision support. Radiologist or attending physician review mandatory."
        }
