import torch
from app.imaging.xray_model import analyze_xray_and_generate_gradcam
import os

# Test with real dataset images
normal_path = r'..\datasets\real\chest_xray\test\NORMAL\test_normal_00000.jpg'
pneumonia_path = r'..\datasets\real\chest_xray\test\PNEUMONIA\test_pneumonia_00234.jpg'
model_path = 'ml_artifacts/pneumonia_resnet18.pt'

print('Testing REAL NORMAL image:')
result_normal = analyze_xray_and_generate_gradcam(normal_path, 'uploads/test_real_normal_gradcam.png', model_path)
print(f'  Prediction: {result_normal["prediction_label"]}')
print(f'  Pneumonia Prob: {result_normal["probability"]:.4f}')
print(f'  Confidence: {result_normal["confidence"]:.4f}')
print(f'  Is Pneumonia: {result_normal["is_pneumonia"]}')

print()
print('Testing REAL PNEUMONIA image:')
result_pneu = analyze_xray_and_generate_gradcam(pneumonia_path, 'uploads/test_real_pneu_gradcam.png', model_path)
print(f'  Prediction: {result_pneu["prediction_label"]}')
print(f'  Pneumonia Prob: {result_pneu["probability"]:.4f}')
print(f'  Confidence: {result_pneu["confidence"]:.4f}')
print(f'  Is Pneumonia: {result_pneu["is_pneumonia"]}')