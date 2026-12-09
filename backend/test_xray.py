import torch
from app.imaging.xray_model import analyze_xray_and_generate_gradcam
import os

# Test with normal image
normal_path = 'uploads/sample_xray_normal.png'
pneumonia_path = 'uploads/sample_xray_pneumonia.png'
model_path = 'ml_artifacts/pneumonia_resnet18.pt'

print('Testing NORMAL image:')
result_normal = analyze_xray_and_generate_gradcam(normal_path, 'uploads/test_normal_gradcam.png', model_path)
print(f'  Prediction: {result_normal["prediction_label"]}')
print(f'  Pneumonia Prob: {result_normal["probability"]:.4f}')
print(f'  Confidence: {result_normal["confidence"]:.4f}')
print(f'  Is Pneumonia: {result_normal["is_pneumonia"]}')

print()
print('Testing PNEUMONIA image:')
result_pneu = analyze_xray_and_generate_gradcam(pneumonia_path, 'uploads/test_pneu_gradcam.png', model_path)
print(f'  Prediction: {result_pneu["prediction_label"]}')
print(f'  Pneumonia Prob: {result_pneu["probability"]:.4f}')
print(f'  Confidence: {result_pneu["confidence"]:.4f}')
print(f'  Is Pneumonia: {result_pneu["is_pneumonia"]}')